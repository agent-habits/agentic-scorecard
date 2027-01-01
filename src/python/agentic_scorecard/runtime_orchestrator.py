"""Dynamic Docker Compose generator, container lifecycle runner & async Ollama model puller.

Zero-dependency stdlib module enabling Settings -> Runtime & Docker to compose only enabled
services (`llm-runtime`, `scoring-db`, `scoring-service`), flag port collisions, write
`docker-compose.generated.yml`, execute allowlisted `docker compose` commands (`shell=False`),
and pull Ollama models asynchronously.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import threading
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .docker_stack import detect_host_hardware_profile

ALLOWED_SERVICES = ("llm-runtime", "scoring-db", "scoring-service")
_SVC_KEY_TO_NAME = {"llmRuntime": "llm-runtime", "scoringDb": "scoring-db", "scoringService": "scoring-service"}
_ALLOWED_ACTIONS = ("generate", "up", "down", "restart", "ps", "logs")
_ALLOWED_GPU, _ALLOWED_MODES = ("auto", "nvidia", "cpu"), ("host-ollama", "bundled-docker", "openai-compatible")
_SAFE_TAG_RE = re.compile(r"^[A-Za-z0-9_.:/@-]+$")
_SAFE_PROJECT_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,47}$")

DEFAULT_RUNTIME_CONFIG: Dict[str, Any] = {
    "runtimeMode": "host-ollama", "services": {"llmRuntime": False, "scoringDb": False, "scoringService": False},
    "gpuMode": "auto", "ollamaPort": 11434, "postgresPort": 5432, "portalPort": 8766, "apiPort": 8780,
    "mountWorkspaces": True, "extraModels": [], "projectName": "agentic-scorecard",
}


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _valid_port(val: Any, default: int) -> int:
    try:
        num = int(val)
        return num if 1024 <= num <= 65535 else default
    except (TypeError, ValueError):
        return default


def _validate_tag(tag: str) -> str:
    clean = str(tag or "").strip()
    if not clean or not _SAFE_TAG_RE.match(clean):
        raise ValueError(f"Invalid model tag '{tag}'. Allowed characters: A-Z a-z 0-9 _ . : / @ -")
    return clean


def _atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".rt-", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp): os.unlink(tmp)
        raise


def normalize_runtime_config(raw: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Normalizes and validates persisted runtime configuration with safe defaults."""
    src = raw if isinstance(raw, dict) else {}
    in_svc = src.get("services") if isinstance(src.get("services"), dict) else {}
    mode = str(src.get("runtimeMode") or "host-ollama").strip().lower()
    gpu = str(src.get("gpuMode") or "auto").strip().lower()
    proj = str(src.get("projectName") or "agentic-scorecard").strip().lower()
    if not _SAFE_PROJECT_RE.match(proj): proj = "agentic-scorecard"
    raw_extra = src.get("extraModels")
    extra_items = raw_extra.split(",") if isinstance(raw_extra, str) else (raw_extra or [])
    clean_extra: List[str] = []
    for m in extra_items:
        s = str(m).strip()
        if s and _SAFE_TAG_RE.match(s) and s not in clean_extra: clean_extra.append(s)
    return {
        "runtimeMode": mode if mode in _ALLOWED_MODES else "host-ollama",
        "services": {k: bool(in_svc.get(k, False)) for k in _SVC_KEY_TO_NAME},
        "gpuMode": gpu if gpu in _ALLOWED_GPU else "auto",
        "ollamaPort": _valid_port(src.get("ollamaPort"), 11434), "postgresPort": _valid_port(src.get("postgresPort"), 5432),
        "portalPort": _valid_port(src.get("portalPort"), 8766), "apiPort": _valid_port(src.get("apiPort"), 8780),
        "mountWorkspaces": bool(src.get("mountWorkspaces", True)), "extraModels": clean_extra, "projectName": proj,
    }


def _slug_dir(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-") or "repo"


def generate_dynamic_compose(
    repo_root: str | Path, runtime_cfg: Optional[Dict[str, Any]], providers: Optional[Dict[str, Any]] = None,
    workspaces: Optional[List[Path]] = None, *, state_dir: Optional[Path] = None,
    hw_profile: Optional[Dict[str, Any]] = None, host_ollama_reachable: bool = False,
    active_portal_port: int = 8765, write_files: bool = False,
) -> Dict[str, Any]:
    """Generates dynamic Compose YAML + `.env` strictly for enabled services."""
    root, cfg, prv = Path(repo_root).resolve(), normalize_runtime_config(runtime_cfg), providers or {}
    hw = hw_profile or detect_host_hardware_profile(probe_subprocesses=False)
    svcs = cfg["services"]
    enabled = [svc_name for key, svc_name in _SVC_KEY_TO_NAME.items() if svcs.get(key)]
    eff_gpu = "nvidia" if (svcs["llmRuntime"] and (cfg["gpuMode"] == "nvidia" or (cfg["gpuMode"] == "auto" and hw.get("gpuOverrideEnabled")))) else "cpu"
    primary = str(prv.get("primaryModel") or "qwen2.5-coder:7b").strip()
    adversarial = str(prv.get("adversarialModel") or "gemma4:latest").strip()
    arbiter = str(prv.get("arbiterModel") or "").strip()
    for tag in (t for t in (primary, adversarial, arbiter, *cfg["extraModels"]) if t):
        _validate_tag(tag)

    warnings: List[str] = []
    if not enabled: warnings.append("No Docker containers selected (running in host-native mode).")
    if svcs["llmRuntime"] and cfg["ollamaPort"] == 11434 and host_ollama_reachable:
        warnings.append("Host Ollama is already listening on port 11434. Use port 11435 to avoid a bind conflict.")
    if svcs["scoringService"] and cfg["portalPort"] == active_portal_port:
        warnings.append(f"The active Portal is already listening on port {active_portal_port}. Use port 8766 for the container.")

    root_posix = str(root).replace("\\", "/")
    lines: List[str] = ["# Auto-generated by Agentic Scorecard Runtime Orchestrator", "services:" if enabled else "services: {}"]
    vols: List[str] = []
    if svcs["llmRuntime"]:
        vols.append("llm_model_cache")
        lines.extend([
            "  llm-runtime:", "    build:", f"      context: {root_posix}", "      dockerfile: docker/Dockerfile.llm-runtime",
            "    environment:", f'      REPO_SCORE_PRIMARY_MODEL: "{primary}"', f'      REPO_SCORE_ADVERSARIAL_MODEL: "{adversarial}"',
            f'      REPO_SCORE_ARBITER_MODEL: "{arbiter}"', f'      REPO_SCORE_EXTRA_MODELS: "{",".join(cfg["extraModels"])}"',
            "    ports:", f'      - "{cfg["ollamaPort"]}:11434"', "    volumes:", "      - llm_model_cache:/root/.ollama",
            "    healthcheck:", '      test: ["CMD-SHELL", "test -f /tmp/llm-runtime.ready && ollama list >/dev/null 2>&1"]',
            "      interval: 15s", "      timeout: 5s", "      start_period: 30s", "      retries: 60", "    restart: unless-stopped",
        ])
        if eff_gpu == "nvidia":
            lines.extend(["    deploy:", "      resources:", "        reservations:", "          devices:", "            - driver: nvidia", "              count: all", "              capabilities: [gpu]"])
    if svcs["scoringDb"]:
        vols.append("scoring_db_pg")
        lines.extend([
            "  scoring-db:", "    image: postgres:16-alpine", "    environment:",
            "      POSTGRES_DB: ${REPO_SCORE_PG_DB:-agentic_scorecard}", "      POSTGRES_USER: ${REPO_SCORE_PG_USER:-scorer}",
            "      POSTGRES_PASSWORD: ${REPO_SCORE_PG_PASSWORD:-scorer-local-dev}", "    ports:", f'      - "{cfg["postgresPort"]}:5432"',
            "    volumes:", "      - scoring_db_pg:/var/lib/postgresql/data", "    restart: unless-stopped",
        ])
    if svcs["scoringService"]:
        vols.append("scoring_db_data")
        llm_url = "http://llm-runtime:11434/api/chat" if svcs["llmRuntime"] else str(prv.get("baseUrl") or "http://host.docker.internal:11434/api/chat").replace("127.0.0.1", "host.docker.internal").replace("localhost", "host.docker.internal")
        lines.extend([
            "  scoring-service:", "    build:", f"      context: {root_posix}", "      dockerfile: docker/Dockerfile.scoring-service",
            "    environment:", f'      REPO_SCORE_LLM_PROVIDER: "{str(prv.get("provider") or "ollama")}"',
            f'      REPO_SCORE_LLM_BASE_URL: "{llm_url}"', f'      REPO_SCORE_LLM_MODEL: "{primary}"',
            f'      REPO_SCORE_ADVERSARIAL_MODEL: "{adversarial}"', f'      REPO_SCORE_ARBITER_MODEL: "{arbiter}"',
            "      REPO_SCORE_DB_PATH: /data/scoring-db/scores.db", "      REPO_SCORE_TARGET_DIR: /workspace/target",
            '      PORTAL_PORT: "8765"', '      API_PORT: "8780"', "    ports:", f'      - "{cfg["portalPort"]}:8765"', f'      - "{cfg["apiPort"]}:8780"',
            "    volumes:", f"      - {root_posix}:/workspace/target:ro", "      - scoring_db_data:/data/scoring-db",
        ])
        if cfg["mountWorkspaces"] and workspaces:
            lines.extend(f"      - {str(Path(wp).resolve()).replace(chr(92), '/')}:/workspace/repos/{_slug_dir(Path(wp).name)}:ro" for wp in workspaces[:40])
        lines.extend(["    extra_hosts:", '      - "host.docker.internal:host-gateway"', "    restart: unless-stopped"])
        if svcs["llmRuntime"]: lines.extend(["    depends_on:", "      - llm-runtime"])
    if vols:
        lines.append("\nvolumes:")
        lines.extend(f"  {v}:" for v in vols)
    compose_yaml = "\n".join(lines) + "\n"
    env_content = "\n".join([
        f"COMPOSE_PROJECT_NAME={cfg['projectName']}", f"OLLAMA_PORT={cfg['ollamaPort']}", f"POSTGRES_PORT={cfg['postgresPort']}",
        f"PORTAL_PORT={cfg['portalPort']}", f"API_PORT={cfg['apiPort']}", f"REPO_SCORE_PRIMARY_MODEL={primary}",
        f"REPO_SCORE_ADVERSARIAL_MODEL={adversarial}", f"REPO_SCORE_ARBITER_MODEL={arbiter}", f"REPO_SCORE_EXTRA_MODELS={','.join(cfg['extraModels'])}",
    ]) + "\n"
    base_dir = Path(state_dir) if state_dir else (root / ".repo-scoring")
    compose_path, env_path = (base_dir / "docker-compose.generated.yml").resolve(), (base_dir / "docker-runtime.env").resolve()
    if write_files:
        _atomic_write(compose_path, compose_yaml)
        _atomic_write(env_path, env_content)
    cmd = ["docker", "compose", "-p", cfg["projectName"], "-f", str(compose_path).replace("\\", "/"), "up", "-d", "--build"]
    return {
        "config": cfg, "enabledServices": enabled, "effectiveGpuMode": eff_gpu,
        "composePath": str(compose_path).replace("\\", "/"), "envPath": str(env_path).replace("\\", "/"),
        "composeExists": compose_path.is_file(), "composeYaml": compose_yaml, "envFileContent": env_content,
        "command": cmd, "commandString": " ".join(cmd), "warnings": warnings,
    }


def parse_compose_ps_output(stdout: str) -> List[Dict[str, Any]]:
    """Parses Docker Compose v2 `ps -a --format json` (JSON array or NDJSON)."""
    text = str(stdout or "").strip()
    if not text: return []
    raw_items: List[Dict[str, Any]] = []
    try:
        parsed = json.loads(text)
        raw_items = parsed if isinstance(parsed, list) else ([parsed] if isinstance(parsed, dict) else [])
    except json.JSONDecodeError:
        for line in text.splitlines():
            if not line.strip(): continue
            try:
                obj = json.loads(line)
                if isinstance(obj, dict): raw_items.append(obj)
            except json.JSONDecodeError:
                pass
    return [{
        "service": str(it.get("Service") or it.get("service") or ""), "name": str(it.get("Name") or it.get("name") or ""),
        "state": str(it.get("State") or it.get("state") or "unknown"), "status": str(it.get("Status") or it.get("status") or ""),
        "health": str(it.get("Health") or it.get("health") or ""), "ports": str(it.get("Ports") or it.get("ports") or ""),
        "image": str(it.get("Image") or it.get("image") or ""),
    } for it in raw_items]


def inspect_compose_containers(compose_path: Optional[Path], project_name: str, *, can_control: bool) -> Dict[str, Any]:
    """Queries live container states for the generated Compose stack (non-mutating)."""
    if not can_control: return {"available": False, "containers": [], "note": "Docker daemon control is unavailable on this host."}
    if not compose_path or not Path(compose_path).is_file(): return {"available": True, "containers": [], "note": "No generated Compose file saved yet."}
    cmd = ["docker", "compose", "-p", project_name, "-f", str(compose_path), "ps", "-a", "--format", "json"]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=6, check=False)
        if p.returncode != 0: return {"available": True, "containers": [], "error": (p.stderr or p.stdout).strip()[:400]}
        return {"available": True, "containers": parse_compose_ps_output(p.stdout)}
    except (OSError, subprocess.SubprocessError) as exc:
        return {"available": False, "containers": [], "error": str(exc)}


def execute_compose_action(
    repo_root: str | Path, state_dir: Optional[Path], runtime_cfg: Optional[Dict[str, Any]],
    providers: Optional[Dict[str, Any]], workspaces: Optional[List[Path]], action: str,
    *, service: Optional[str] = None, confirm: bool = False, hw_profile: Optional[Dict[str, Any]] = None,
) -> Tuple[int, Dict[str, Any]]:
    """Safely generates Compose files or executes allowlisted `docker compose` actions."""
    act = str(action or "").strip().lower()
    if act not in _ALLOWED_ACTIONS: return 400, {"ok": False, "error": f"Unsupported runtime action '{act}'. Allowed: {', '.join(_ALLOWED_ACTIONS)}."}
    if service and service not in ALLOWED_SERVICES: return 400, {"ok": False, "error": f"Unknown service '{service}'. Allowed: {', '.join(ALLOWED_SERVICES)}."}
    hw = hw_profile or detect_host_hardware_profile(probe_subprocesses=True)
    gen = generate_dynamic_compose(repo_root, runtime_cfg, providers, workspaces, state_dir=state_dir, hw_profile=hw, write_files=act in ("generate", "up", "restart"))
    if act == "generate":
        return 200, {"ok": True, "action": "generate", "generated": gen, "stdout": f"Wrote {gen['composePath']} and {gen['envPath']}.", "stderr": ""}
    if act in ("up", "down", "restart") and not confirm:
        return 400, {"ok": False, "action": act, "error": f"Action '{act}' requires confirm=true.", "command": gen["commandString"]}
    if not hw.get("canControlDocker"):
        return 400, {"ok": False, "action": act, "error": "Docker CLI/daemon is not controllable from this runtime environment. Run the command manually.", "command": gen["commandString"]}
    if act == "up" and not gen["enabledServices"]: return 400, {"ok": False, "action": act, "error": "Enable at least one service before starting containers."}
    base = ["docker", "compose", "-p", gen["config"]["projectName"], "-f", gen["composePath"]]
    cmd = base + (["up", "-d", "--build"] + ([service] if service else []) if act == "up" else ["down"] if act == "down" else ["restart"] + ([service] if service else []) if act == "restart" else ["ps", "-a", "--format", "json"] if act == "ps" else ["logs", "--tail", "80", "--no-color"] + ([service] if service else []))
    try:
        proc = subprocess.run(cmd, cwd=str(Path(repo_root).resolve()), capture_output=True, text=True, timeout=180 if act == "up" else 25, check=False)
        out: Dict[str, Any] = {"ok": proc.returncode == 0, "action": act, "command": " ".join(cmd), "exitCode": proc.returncode, "stdout": proc.stdout[-6000:], "stderr": proc.stderr[-4000:], "generated": gen}
        if act == "ps" and proc.returncode == 0: out["containers"] = parse_compose_ps_output(proc.stdout)
        return (200 if proc.returncode == 0 else 500), out
    except (OSError, subprocess.SubprocessError) as exc:
        return 500, {"ok": False, "action": act, "command": " ".join(cmd), "error": str(exc)}


class ModelPullManager:
    """Thread-safe async Ollama model pull tracker."""

    def __init__(self) -> None:
        self._lock, self._jobs = threading.Lock(), {}

    def list_pulls(self) -> List[Dict[str, Any]]:
        with self._lock:
            return [dict(v) for v in reversed(list(self._jobs.values()))][:20]

    def start_pull(self, base_url: str, model: str) -> Dict[str, Any]:
        clean_model = _validate_tag(model)
        root_url = str(base_url or "http://127.0.0.1:11434").split("/api/")[0].split("/v1/")[0].rstrip("/")
        jid = f"pull-{uuid.uuid4().hex[:8]}"
        job = {"jobId": jid, "model": clean_model, "baseUrl": root_url, "status": "pulling", "progressPct": 0, "detail": "Starting pull…", "startedAt": _utc_now(), "finishedAt": None, "error": None}
        with self._lock: self._jobs[jid] = job
        threading.Thread(target=self._run, args=(jid, root_url, clean_model), daemon=True, name=f"ollama-pull-{jid}").start()
        return dict(job)

    def _run(self, jid: str, root_url: str, model: str) -> None:
        try:
            req = urllib.request.Request(f"{root_url}/api/pull", data=json.dumps({"name": model, "stream": True}).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=600) as resp:
                for raw in resp:
                    line = raw.decode("utf-8", errors="ignore").strip()
                    if not line: continue
                    evt = json.loads(line)
                    if evt.get("error"): raise RuntimeError(str(evt["error"]))
                    tot, comp = int(evt.get("total") or 0), int(evt.get("completed") or 0)
                    pct = int(min(100, (comp * 100) / tot)) if tot > 0 else 0
                    with self._lock: self._jobs[jid].update({"detail": str(evt.get("status") or "pulling"), "progressPct": max(self._jobs[jid]["progressPct"], pct)})
            with self._lock: self._jobs[jid].update({"status": "completed", "progressPct": 100, "detail": "Installed", "finishedAt": _utc_now()})
        except Exception as exc:
            with self._lock: self._jobs[jid].update({"status": "failed", "detail": str(exc), "error": str(exc), "finishedAt": _utc_now()})


__all__ = ["ALLOWED_SERVICES", "DEFAULT_RUNTIME_CONFIG", "ModelPullManager", "execute_compose_action", "generate_dynamic_compose", "inspect_compose_containers", "normalize_runtime_config", "parse_compose_ps_output"]
