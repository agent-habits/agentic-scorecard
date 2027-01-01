"""
Hardware Auto-Detection & Docker Compose Local Runtime Bootstrapper.

Generates cross-platform `docker compose` launch commands and environments deploying
`llm-runtime` (Ollama / Hugging Face GGUF auto-fetch + GPU detection), `scoring-service`
(`:ro` repository mount + Command Center Portal + Scoring API), and `scoring-db`.
"""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

VALID_MODES = ("auto", "bundled-llm", "byo-host")
VALID_GPUS = ("auto", "nvidia", "cpu")
VALID_ACTIONS = ("up", "down", "status", "config")
REQUIRED_DOCKER_FILES = (
    "docker/docker-compose.yml",
    "docker/docker-compose.gpu.yml",
    "docker/Dockerfile.scoring-service",
    "docker/Dockerfile.llm-runtime",
    "docker/llm-entrypoint.sh",
    "docker/README.md",
    "src/scripts/docker_service_entrypoint.py",
    "src/scripts/deploy_local_stack.py",
    "src/scripts/deploy_local_stack.ps1",
    "src/scripts/deploy_local_stack.sh",
)


def detect_host_hardware_profile(
    probe_subprocesses: bool = True,
    os_name: Optional[str] = None,
    arch: Optional[str] = None,
    has_nvidia: Optional[bool] = None,
    vram_gb: Optional[float] = None,
) -> Dict[str, Any]:
    """Detects OS, CPU arch, Docker CLI/daemon, container context, NVIDIA GPU/VRAM & Apple Metal."""
    sys_os = (os_name or platform.system()).strip()
    sys_arch = (arch or platform.machine()).strip().lower()
    is_apple_silicon = sys_os.lower() == "darwin" and sys_arch in ("arm64", "aarch64")

    docker_bin = shutil.which("docker")
    compose_ok = False
    daemon_ok = False
    docker_ver: Optional[str] = None
    nvidia_ok = bool(has_nvidia) if has_nvidia is not None else False
    nvidia_name: Optional[str] = "NVIDIA GPU" if nvidia_ok else None
    det_vram_gb: Optional[float] = round(float(vram_gb), 1) if vram_gb is not None else None
    inside_container = Path("/.dockerenv").exists()
    docker_sock = Path("/var/run/docker.sock").exists()

    if probe_subprocesses:
        if docker_bin:
            try:
                p = subprocess.run([docker_bin, "compose", "version"], capture_output=True, text=True, timeout=2, check=False)
                compose_ok = p.returncode == 0
            except (OSError, subprocess.SubprocessError):
                compose_ok = False
            try:
                pi = subprocess.run([docker_bin, "info", "--format", "{{.ServerVersion}}"], capture_output=True, text=True, timeout=3, check=False)
                if pi.returncode == 0 and pi.stdout.strip():
                    daemon_ok = True
                    docker_ver = pi.stdout.strip().splitlines()[0].strip()
            except (OSError, subprocess.SubprocessError):
                daemon_ok = False
        if has_nvidia is None and not is_apple_silicon:
            nv_bin = shutil.which("nvidia-smi")
            if nv_bin:
                try:
                    p = subprocess.run([nv_bin, "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=2, check=False)
                    if p.returncode == 0 and p.stdout.strip():
                        parts = [x.strip() for x in p.stdout.strip().splitlines()[0].split(",")]
                        if parts and parts[0]:
                            nvidia_ok = True
                            nvidia_name = parts[0]
                        if len(parts) >= 2 and det_vram_gb is None:
                            try:
                                det_vram_gb = round(float(parts[1]) / 1024.0, 1)
                            except ValueError:
                                pass
                except (OSError, subprocess.SubprocessError):
                    pass

    return {
        "os": sys_os,
        "arch": sys_arch,
        "cpuCount": os.cpu_count() or 1,
        "dockerInstalled": bool(docker_bin),
        "composeAvailable": compose_ok,
        "dockerDaemonRunning": daemon_ok,
        "dockerServerVersion": docker_ver,
        "insideContainer": inside_container,
        "dockerSocketAvailable": docker_sock,
        "canControlDocker": bool(docker_bin and compose_ok and daemon_ok and (not inside_container or docker_sock)),
        "isAppleSilicon": is_apple_silicon,
        "nvidiaGpuDetected": nvidia_ok,
        "gpuName": nvidia_name if nvidia_ok else ("Apple Metal GPU (host-native)" if is_apple_silicon else None),
        "vramGb": det_vram_gb,
        "recommendedMode": "byo-host" if is_apple_silicon else "bundled-llm",
        "gpuOverrideEnabled": nvidia_ok and not is_apple_silicon,
    }


def build_compose_command(
    repo_root: str | Path,
    target_repo: str | Path,
    mode: str = "auto",
    gpu: str = "auto",
    primary_model: Optional[str] = None,
    adversarial_model: Optional[str] = None,
    port: int = 8765,
    api_port: int = 8780,
    detach: bool = True,
    action: str = "up",
    hw_profile: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Builds exact `docker compose` CLI invocation and environment variables."""
    if mode not in VALID_MODES:
        raise ValueError(f"Invalid mode `{mode}`. Expected one of {VALID_MODES}.")
    if gpu not in VALID_GPUS:
        raise ValueError(f"Invalid gpu `{gpu}`. Expected one of {VALID_GPUS}.")
    if action not in VALID_ACTIONS:
        raise ValueError(f"Invalid action `{action}`. Expected one of {VALID_ACTIONS}.")

    root = Path(repo_root).resolve()
    target = Path(target_repo).expanduser().resolve()
    if not target.is_dir():
        raise ValueError(f"Target repository directory does not exist: {target_repo}")

    hw = hw_profile or detect_host_hardware_profile(probe_subprocesses=False)
    eff_mode = str(hw.get("recommendedMode") or "bundled-llm") if mode == "auto" else mode
    use_gpu = (eff_mode == "bundled-llm") and (gpu == "nvidia" or (gpu == "auto" and bool(hw.get("gpuOverrideEnabled"))))

    compose_files = [str((root / "docker" / "docker-compose.yml")).replace("\\", "/")]
    if use_gpu:
        compose_files.append(str((root / "docker" / "docker-compose.gpu.yml")).replace("\\", "/"))

    cmd: List[str] = ["docker", "compose"]
    for cf in compose_files:
        cmd.extend(["-f", cf])
    if eff_mode == "bundled-llm":
        cmd.extend(["--profile", "bundled-llm"])

    if action == "up":
        cmd.extend(["up", "--build"])
        if detach:
            cmd.append("-d")
    elif action == "down":
        cmd.append("down")
    elif action == "status":
        cmd.append("ps")
    else:
        cmd.append("config")

    llm_url = "http://llm-runtime:11434/api/chat" if eff_mode == "bundled-llm" else "http://host.docker.internal:11434/api/chat"
    env_vars = {
        "TARGET_REPO_PATH": str(target).replace("\\", "/"),
        "REPO_SCORE_LLM_BASE_URL": llm_url,
        "REPO_SCORE_PRIMARY_MODEL": (primary_model or "qwen2.5-coder:7b").strip(),
        "REPO_SCORE_ADVERSARIAL_MODEL": (adversarial_model or "gemma4:latest").strip(),
        "PORTAL_PORT": str(int(port)),
        "API_PORT": str(int(api_port)),
    }
    return {
        "mode": eff_mode,
        "gpuMode": "nvidia" if use_gpu else "cpu",
        "action": action,
        "composeFiles": compose_files,
        "command": cmd,
        "env": env_vars,
        "hardwareProfile": hw,
        "portalUrl": f"http://127.0.0.1:{int(port)}/",
        "apiHealthUrl": f"http://127.0.0.1:{int(api_port)}/v1/health",
    }


def validate_docker_stack_files(repo_root: str | Path) -> Dict[str, Any]:
    """Deterministically verifies `docker/` Compose & bootstrapper contracts without invoking Docker."""
    root = Path(repo_root).resolve()
    missing = [rel for rel in REQUIRED_DOCKER_FILES if not (root / rel).is_file()]
    errors: List[str] = []

    compose_path = root / "docker" / "docker-compose.yml"
    if compose_path.is_file():
        txt = compose_path.read_text(encoding="utf-8")
        for req_tok in ("llm-runtime:", "scoring-service:", "scoring-db:", ":/workspace/target:ro", "llm_model_cache:", "scoring_db_data:", "host.docker.internal:host-gateway"):
            if req_tok not in txt:
                errors.append(f"docker/docker-compose.yml missing `{req_tok}`")

    df_svc = root / "docker" / "Dockerfile.scoring-service"
    if df_svc.is_file():
        df_txt = df_svc.read_text(encoding="utf-8")
        for req_tok in ("USER scorer", "HEALTHCHECK", "docker_service_entrypoint.py"):
            if req_tok not in df_txt:
                errors.append(f"docker/Dockerfile.scoring-service missing `{req_tok}`")

    return {
        "passed": len(missing) == 0 and len(errors) == 0,
        "missingFiles": missing,
        "contractErrors": errors,
        "checkedCount": len(REQUIRED_DOCKER_FILES),
    }
