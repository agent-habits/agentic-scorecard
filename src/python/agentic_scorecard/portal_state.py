"""Zero-dependency persistent Portal state, folder git-repo discovery & live-LLM helpers.

Persists tracked workspaces, provider settings, and bounded scan job history to a
single JSON file (atomic `.tmp` + `os.replace`) so restarts preserve Console state.
Also provides `discover_git_repos_in_dir` and `extract_live_llm_summary`.
"""

from __future__ import annotations

import json
import os
import queue
import threading
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set

from .repo_config import DEFAULT_IGNORE_DIRS

_REPO_ROOT = Path(__file__).resolve().parents[3]
_MAX_SAVED_JOBS = 50
_MAX_SAVED_LOGS = 40


def resolve_portal_state_path(state_path: str | Path | None = None) -> Path:
    """Resolves the JSON state file path from explicit arg, env var, or repo workspace."""
    if state_path and str(state_path) != "auto":
        return Path(state_path).expanduser().resolve()
    env_p = os.getenv("REPO_SCORE_PORTAL_STATE_PATH", "").strip()
    if env_p:
        return Path(env_p).expanduser().resolve()
    return (_REPO_ROOT / ".repo-scoring" / "portal-state.json").resolve()


class PortalStateStore:
    """Thread-safe atomic JSON persistence for Governance Console session state."""

    def __init__(self, state_path: str | Path | None = None) -> None:
        self._lock = threading.Lock()
        self.path: Optional[Path] = resolve_portal_state_path(state_path) if state_path else None
        self._state: Dict[str, Any] = {"version": 1, "workspaces": [], "providers": {}, "runtimeConfig": {}, "recentJobs": []}
        if self.path and self.path.is_file():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    self._state.update({
                        "workspaces": [str(p) for p in (loaded.get("workspaces") or []) if p],
                        "providers": dict(loaded.get("providers") or {}),
                        "runtimeConfig": dict(loaded.get("runtimeConfig") or {}),
                        "recentJobs": [j for j in (loaded.get("recentJobs") or []) if isinstance(j, dict)],
                    })
            except (OSError, json.JSONDecodeError):
                pass

    def _flush_unlocked(self) -> None:
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_text(json.dumps(self._state, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, self.path)

    def load_workspaces(self) -> List[str]:
        with self._lock:
            return list(self._state["workspaces"])

    def save_workspaces(self, paths: List[Path | str]) -> None:
        with self._lock:
            self._state["workspaces"] = [str(Path(p).resolve()).replace("\\", "/") for p in paths]
            self._flush_unlocked()

    def load_providers(self) -> Dict[str, str]:
        with self._lock:
            return dict(self._state["providers"])

    def save_providers(self, providers: Dict[str, Any]) -> None:
        with self._lock:
            self._state["providers"] = {k: str(v).strip() for k, v in providers.items() if v is not None}
            self._flush_unlocked()

    def load_runtime_config(self) -> Dict[str, Any]:
        with self._lock:
            return dict(self._state.get("runtimeConfig") or {})

    def save_runtime_config(self, cfg: Dict[str, Any]) -> None:
        with self._lock:
            self._state["runtimeConfig"] = dict(cfg or {})
            self._flush_unlocked()

    def load_jobs(self) -> List[Dict[str, Any]]:
        with self._lock:
            out: List[Dict[str, Any]] = []
            for raw in self._state["recentJobs"][:_MAX_SAVED_JOBS]:
                job = dict(raw)
                if job.get("status") in ("queued", "running"):
                    job["status"] = "cancelled"
                    job["stage"] = "Interrupted by server restart"
                    job["logs"] = list(job.get("logs") or []) + ["[restart] Previous process stopped before scan completed."]
                    job["queuePosition"] = 0
                out.append(job)
            return out

    def save_jobs(self, jobs: List[Dict[str, Any]]) -> None:
        with self._lock:
            trimmed: List[Dict[str, Any]] = []
            for raw in jobs[:_MAX_SAVED_JOBS]:
                snap = dict(raw)
                snap["logs"] = list(snap.get("logs") or [])[-_MAX_SAVED_LOGS:]
                trimmed.append(snap)
            self._state["recentJobs"] = trimmed
            self._flush_unlocked()


def discover_git_repos_in_dir(
    parent_dir: str | Path,
    tracked_paths: Optional[Set[Path]] = None,
) -> List[Dict[str, Any]]:
    """Lists immediate child git repos (including nested `<name>/<name>/.git`) inside `parent_dir`."""
    text = str(parent_dir or "").strip()
    if not text:
        raise ValueError("Directory path must not be empty.")
    root = Path(text).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise ValueError(f"Directory does not exist: {text}")
    tracked = {Path(p).resolve() for p in (tracked_paths or set())}
    found: List[Dict[str, Any]] = []
    for child in sorted(root.iterdir(), key=lambda p: p.name.lower()):
        if not child.is_dir() or child.name.startswith(".") or child.name in DEFAULT_IGNORE_DIRS:
            continue
        has_git = (child / ".git").exists() or (child / child.name / ".git").exists()
        if not has_git:
            continue
        resolved = child.resolve()
        rep_file = resolved / ".repo-scoring" / "reports" / f"{resolved.name}-feedback-report.json"
        found.append({
            "name": resolved.name,
            "path": str(resolved).replace("\\", "/"),
            "hasExistingReport": rep_file.is_file(),
            "alreadyTracked": resolved in tracked,
        })
    return found


def extract_live_llm_summary(dossier: Dict[str, Any]) -> Dict[str, Any]:
    """Returns a compact, JSON-safe summary of `dossier['liveLlmEvaluation']`."""
    live = dossier.get("liveLlmEvaluation") if isinstance(dossier, dict) else None
    if not isinstance(live, dict) or not live:
        return {
            "enabled": False, "scanMode": "static", "hybridScore": None, "staticBaselineScore": None,
            "liveModelScore": None, "primaryModel": None, "adversarialModel": None, "arbiterModel": None,
            "batchesExecuted": 0, "totalPromptTokens": 0, "totalOutputTokens": 0, "verdict": None, "batchReviews": [],
        }
    scores = live.get("scores") or {}
    tel = live.get("llmHealthTelemetry") or {}
    reviews = [
        {
            "batchId": b.get("batchId"), "group": b.get("group"),
            "score": b.get("calibratedBatchScore"),
            "verdict": (b.get("adversarialProsecutor") or {}).get("verdict") or (b.get("arbiter") or {}).get("verdict"),
            "proposedChange": (b.get("primaryChair") or {}).get("proposedChange"),
            "filesCount": len(b.get("filesEvaluated") or []),
            "inferenceMs": b.get("inferenceMs"),
        }
        for b in (live.get("batchReviews") or [])[:12]
        if isinstance(b, dict)
    ]
    return {
        "enabled": True, "scanMode": "live-ollama",
        "hybridScore": scores.get("hybridCompositeScore"),
        "staticBaselineScore": scores.get("staticBaselineScore"),
        "liveModelScore": scores.get("liveOllamaCalibratedScore"),
        "primaryModel": live.get("primaryModel"),
        "adversarialModel": live.get("adversarialModel"),
        "arbiterModel": live.get("arbiterModel"),
        "batchesExecuted": int(tel.get("batchesExecuted") or len(reviews)),
        "totalPromptTokens": int(tel.get("totalPromptTokens") or 0),
        "totalOutputTokens": int(tel.get("totalOutputTokens") or 0),
        "verdict": tel.get("limitsCheckVerdict"),
        "batchReviews": reviews,
    }


class SequentialLlmQueue:
    """Single-worker FIFO queue preventing concurrent local Ollama VRAM contention."""

    def __init__(self, runner: Callable[..., None]) -> None:
        self._runner = runner
        self._q: "queue.Queue[tuple[Any, ...]]" = queue.Queue()
        self._lock = threading.Lock()
        self._started = False
        self._pending: List[str] = []

    def _ensure_worker(self) -> None:
        if not self._started:
            self._started = True
            threading.Thread(target=self._loop, daemon=True, name="scorecard-llm-queue").start()

    def _loop(self) -> None:
        while True:
            item = self._q.get()
            job_id = item[0]
            try:
                with self._lock:
                    if job_id in self._pending:
                        self._pending.remove(job_id)
                self._runner(*item)
            finally:
                self._q.task_done()

    def enqueue(self, *args: Any) -> int:
        job_id = str(args[0])
        with self._lock:
            self._ensure_worker()
            self._pending.append(job_id)
            pos = len(self._pending)
            self._q.put(args)
            return pos

    def position_of(self, job_id: str) -> int:
        with self._lock:
            try:
                return self._pending.index(job_id) + 1
            except ValueError:
                return 0


def merge_llm_defaults(payload: Dict[str, Any], providers: Dict[str, Any]) -> Dict[str, Optional[str]]:
    """Merges request LLM overrides with persisted provider settings (ignoring empty strings)."""
    def _pick(req_key: str, prv_key: str) -> Optional[str]:
        val = str(payload.get(req_key) or "").strip() or str(providers.get(prv_key) or "").strip()
        return val or None
    return {
        "ollamaUrl": _pick("ollamaUrl", "baseUrl"),
        "primaryModel": _pick("primaryModel", "primaryModel"),
        "adversarialModel": _pick("adversarialModel", "adversarialModel"),
        "arbiterModel": _pick("arbiterModel", "arbiterModel"),
    }


def apply_scan_state_init(mgr: Any, state_store: Optional[PortalStateStore]) -> None:
    """Hydrates persisted jobs onto `PortalScanManager` without inflating its line count."""
    if state_store is None:
        return
    for job in state_store.load_jobs():
        jid = str(job.get("jobId") or "")
        if jid:
            mgr._jobs[jid] = job
            mgr._job_order.append(jid)


def persist_scan_state(mgr: Any, state_store: Optional[PortalStateStore]) -> None:
    """Persists bounded scan job history snapshot when a `PortalStateStore` is attached."""
    if state_store is None:
        return
    with mgr._lock:
        ordered = [dict(mgr._jobs[jid]) for jid in mgr._job_order[:_MAX_SAVED_JOBS] if jid in mgr._jobs]
    state_store.save_jobs(ordered)


__all__ = [
    "PortalStateStore",
    "SequentialLlmQueue",
    "apply_scan_state_init",
    "discover_git_repos_in_dir",
    "extract_live_llm_summary",
    "merge_llm_defaults",
    "persist_scan_state",
    "resolve_portal_state_path",
]
