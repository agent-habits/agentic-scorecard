"""
Web Command Center Target-Directory & Local Ollama Scan Manager.

Provides thread-safe dynamic workspace registration, non-blocking local/remote
Ollama model inspection, background or synchronous scan execution, and the
responsive HTML panel embedded into the Command Center Repositories view.
"""

from __future__ import annotations

import json
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .coverage_gaps import prepare_scoped_scan_overrides
from .feedback_report import generate_target_repo_feedback_report, render_feedback_report_markdown, write_feedback_report_bundle
from .html_report import render_interactive_html_report
from .model_advisor import advise_models_from_catalog, query_ollama_installed_models
from .portal_state import PortalStateStore, SequentialLlmQueue, apply_scan_state_init, merge_llm_defaults, persist_scan_state
from .repo_config import ensure_repo_scoring_workspace
from .scan_manager_panel import render_scan_manager_panel_html

VALID_PROFILES = ("lite", "standard", "comprehensive", "full-catalog")
VALID_MODES = ("static", "live-ollama")
VALID_STRATEGIES = ("dual-cross", "file-first", "discipline-first")


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _normalize_ollama_url(raw_url: Optional[str]) -> str:
    base = (raw_url or "http://127.0.0.1:11434").strip().rstrip("/")
    if not base:
        base = "http://127.0.0.1:11434"
    return base if ("/api/" in base or "/v1/" in base) else f"{base}/api/chat"


def _describe_workspace(slug: str, root: Path) -> Dict[str, Any]:
    rep_file = Path(ensure_repo_scoring_workspace(root)["reportsDir"]) / f"{root.name}-feedback-report.json"
    info: Dict[str, Any] = {
        "name": slug,
        "repoName": root.name,
        "path": str(root).replace("\\", "/"),
        "hasReports": rep_file.is_file(),
        "latestScore": None,
        "tier": None,
        "gateAction": None,
        "lastScannedAt": None,
    }
    if rep_file.is_file():
        try:
            data = json.loads(rep_file.read_text(encoding="utf-8"))
            cs = data.get("comprehensiveReport", {}).get("summary", {})
            info["latestScore"] = cs.get("finalScore")
            info["tier"] = cs.get("tier")
            info["gateAction"] = cs.get("gateAction")
            info["lastScannedAt"] = datetime.fromtimestamp(rep_file.stat().st_mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        except (OSError, json.JSONDecodeError, ValueError):
            pass
    return info


class WorkspaceRegistry:
    """Thread-safe dynamic registry of target repository directories."""

    def __init__(self, initial_paths: List[str | Path], state_store: Optional[PortalStateStore] = None) -> None:
        self._lock = threading.Lock()
        self._state_store = state_store
        self._order: List[str] = []
        self._by_name: Dict[str, Path] = {}
        self._by_resolved: Dict[Path, str] = {}
        seed = (state_store.load_workspaces() if state_store else []) + list(initial_paths)
        for p in seed:
            if p is not None and Path(p).expanduser().resolve().is_dir():
                self.add_workspace(p, _persist=False)
        if state_store:
            state_store.save_workspaces(self.paths())

    def add_workspace(self, raw_path: str | Path, *, _persist: bool = True) -> Dict[str, Any]:
        """Validates, deduplicates, and registers a directory path for src/portal scanning."""
        text = str(raw_path or "").strip()
        if not text:
            raise ValueError("Directory path must not be empty.")
        resolved = Path(text).expanduser().resolve()
        if not resolved.exists() or not resolved.is_dir():
            raise ValueError(f"Directory does not exist: {text}")
        with self._lock:
            if resolved in self._by_resolved:
                return _describe_workspace(self._by_resolved[resolved], resolved)
            base = resolved.name or "workspace"
            slug, idx = base, 2
            while slug in self._by_name:
                slug, idx = f"{base}-{idx}", idx + 1
            self._order.append(slug)
            self._by_name[slug] = resolved
            self._by_resolved[resolved] = slug
            ordered = [self._by_name[s] for s in self._order]
        if _persist and self._state_store:
            self._state_store.save_workspaces(ordered)
        return _describe_workspace(slug, resolved)

    def remove_workspace(self, name: str) -> bool:
        """Unregisters a workspace from the active src/portal session without deleting files."""
        with self._lock:
            root = self._by_name.pop(name, None)
            if root is None:
                return False
            self._by_resolved.pop(root, None)
            self._order = [s for s in self._order if s != name]
            ordered = [self._by_name[s] for s in self._order]
        if self._state_store:
            self._state_store.save_workspaces(ordered)
        return True

    def get_path(self, name: str) -> Optional[Path]:
        with self._lock:
            return self._by_name.get(name)

    def get_reports_dir(self, name: str) -> Optional[Path]:
        root = self.get_path(name)
        return Path(ensure_repo_scoring_workspace(root)["reportsDir"]).resolve() if root is not None else None

    def paths(self) -> List[Path]:
        with self._lock:
            return [self._by_name[s] for s in self._order]

    def list_workspaces(self) -> List[Dict[str, Any]]:
        with self._lock:
            return [_describe_workspace(s, self._by_name[s]) for s in self._order]


def inspect_ollama_status(ollama_url: Optional[str] = None) -> Dict[str, Any]:
    """Queries Ollama `/api/tags` safely and returns installed models + curated role picks."""
    chat_url = _normalize_ollama_url(ollama_url)
    info = query_ollama_installed_models(chat_url, timeout_sec=2)
    advice = advise_models_from_catalog(info["models"], reachable=info["reachable"])
    roles = advice.get("recommendedRoleAssignments") or {}
    return {
        "reachable": bool(info["reachable"]),
        "baseUrl": chat_url.split("/api/")[0] if "/api/" in chat_url else chat_url,
        "tagsUrl": info["tagsUrl"],
        "installedCount": len(info["models"]),
        "models": info["models"],
        "recommendedPrimary": roles.get("codeDisciplineChair") or "qwen2.5-coder:14b",
        "recommendedAdversarial": roles.get("adversarialProsecutor") or "gemma4:latest",
        "recommendedArbiter": roles.get("chiefArbiter") or roles.get("codeDisciplineChair") or "qwen2.5-coder:7b",
        "pullRecommendations": advice.get("pullRecommendations") or [],
        "error": info.get("error"),
    }


class PortalScanManager:
    """Executes and tracks Static and Live Ollama repository scans inside the portal."""

    def __init__(self, registry: WorkspaceRegistry, state_store: Optional[PortalStateStore] = None, governance_store: Any = None) -> None:
        self.registry, self._state_store, self._gov_store = registry, state_store, governance_store
        self._lock = threading.Lock()
        self._jobs: Dict[str, Dict[str, Any]] = {}
        self._job_order: List[str] = []
        self._llm_queue = SequentialLlmQueue(self._run_job)
        apply_scan_state_init(self, state_store)

    def _record_phase(self, job_id: str, name: str, pct: int, log_line: str) -> None:
        with self._lock:
            job = self._jobs[job_id]
            job["stage"] = name
            job["progressPct"] = int(pct)
            job["phases"].append({"name": name, "pct": int(pct), "at": _utc_now_iso()})
            job["logs"].append(f"[{_utc_now_iso()}] {log_line}")
            job["logs"] = job["logs"][-200:]

    def _run_job(self, job_id: str, root: Path, slug: str, llm_ovr: Dict[str, Any], skip_ops: bool) -> None:
        t0 = time.perf_counter()
        with self._lock:
            job = self._jobs[job_id]
            if job.get("cancelled"):
                return
            job["status"], job["queuePosition"] = "running", 0
        self._record_phase(job_id, "Preparing scan workspace", 15, f"Scanning {slug} ({job['profile']}, {job['mode']})")
        self._record_phase(job_id, "Discovery & setup", 25, f"Resolving repo type & disciplines (auto={job.get('autoDiscover', True)}, rediscover={job.get('rediscover', False)})")
        try:
            pol_ov = self._gov_store.resolve_effective_policy(slug, root) if self._gov_store is not None else None
            dossier = generate_target_repo_feedback_report(
                root, profile=job["profile"], include_live_llm=(job["mode"] == "live-ollama"),
                max_batches=job["maxBatches"], scan_strategy=job["scanStrategy"],
                include_ops_live=not skip_ops, llm_overrides=llm_ovr,
                auto_discover=bool(job.get("autoDiscover", True)), rediscover=bool(job.get("rediscover", False)),
                policy_overlay=pol_ov,
            )
            with self._lock:
                if self._jobs[job_id].get("cancelled"):
                    return
            self._record_phase(job_id, "Writing reports & SQLite snapshot", 80, "Rendering Markdown and HTML feedback reports")
            md_text = render_feedback_report_markdown(dossier)
            html_text = render_interactive_html_report(dossier, markdown_text=md_text)
            write_feedback_report_bundle(dossier, md_text, html_text)
            cs = dossier["comprehensiveReport"]["summary"]
            live = dossier.get("liveLlmEvaluation") or {}
            result = {
                "finalScore": cs["finalScore"], "hybridScore": (live.get("scores") or {}).get("hybridCompositeScore"),
                "tier": cs["tier"], "gateAction": cs["gateAction"], "reportUrl": f"/repos/{slug}/{root.name}-feedback-report.html",
                "sqliteRunId": dossier.get("sqliteRunId"), "llmVerdict": (live.get("llmHealthTelemetry") or {}).get("limitsCheckVerdict"),
            }
            self._record_phase(job_id, "Completed", 100, f"Completed with score {cs['finalScore']:.2f}/10")
            with self._lock:
                self._jobs[job_id].update({"status": "completed", "finishedAt": _utc_now_iso(), "queuePosition": 0, "durationMs": round((time.perf_counter() - t0) * 1000.0, 1), "result": result})
            persist_scan_state(self, self._state_store)
        except Exception as exc:
            self._record_phase(job_id, "Failed", 100, f"Scan failed: {exc}")
            with self._lock:
                self._jobs[job_id].update({"status": "failed", "finishedAt": _utc_now_iso(), "queuePosition": 0, "durationMs": round((time.perf_counter() - t0) * 1000.0, 1), "error": str(exc)})
            persist_scan_state(self, self._state_store)

    def start_scan(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Validates parameters, registers target path if supplied, and launches scan job."""
        raw_path = str(payload.get("path") or "").strip()
        repo_name = str(payload.get("repo") or "").strip()
        if raw_path:
            ws = self.registry.add_workspace(raw_path)
            slug, target_root = ws["name"], Path(ws["path"])
        elif repo_name:
            target_root = self.registry.get_path(repo_name)
            if target_root is None:
                raise ValueError(f"Unknown repository workspace: {repo_name}")
            slug = repo_name
        else:
            raise ValueError("Specify either `repo` or a valid target `path`.")

        profile = str(payload.get("profile") or "comprehensive").strip()
        if profile not in VALID_PROFILES:
            raise ValueError(f"Invalid profile `{profile}`. Choose one of {VALID_PROFILES}.")
        mode = str(payload.get("mode") or "static").strip()
        if mode not in VALID_MODES:
            raise ValueError(f"Invalid mode `{mode}`. Choose one of {VALID_MODES}.")
        strategy = str(payload.get("scanStrategy") or "dual-cross").strip()
        if strategy not in VALID_STRATEGIES:
            raise ValueError(f"Invalid scanStrategy `{strategy}`.")

        llm_ovr = merge_llm_defaults(payload, self._state_store.load_providers() if self._state_store else {})
        scan_scope, max_batches, llm_ovr = prepare_scoped_scan_overrides(target_root, payload, llm_ovr)
        job_id = f"scan-{uuid.uuid4().hex[:8]}"
        job: Dict[str, Any] = {
            "jobId": job_id, "repo": slug, "path": str(target_root).replace("\\", "/"),
            "profile": profile, "mode": mode, "scanScope": scan_scope, "includePaths": llm_ovr.get("includePaths") or [], "maxBatches": max_batches, "scanStrategy": strategy,
            "primaryModel": llm_ovr["primaryModel"], "adversarialModel": llm_ovr["adversarialModel"],
            "ollamaUrl": llm_ovr["ollamaUrl"], "autoDiscover": bool(payload.get("autoDiscover", True)), "rediscover": bool(payload.get("rediscover", False)), "status": "queued", "stage": "Queued",
            "progressPct": 0, "queuePosition": 0, "phases": [{"name": "Queued", "pct": 0, "at": _utc_now_iso()}],
            "logs": [f"[{_utc_now_iso()}] Queued scan {job_id} for {slug}"], "cancelled": False,
            "startedAt": _utc_now_iso(), "finishedAt": None, "durationMs": None, "result": None, "error": None,
        }
        with self._lock:
            self._jobs[job_id] = job
            self._job_order.insert(0, job_id)
        skip_ops = bool(payload.get("skipOpsLive", False))
        if bool(payload.get("asyncRun", True)):
            if mode == "live-ollama":
                pos = self._llm_queue.enqueue(job_id, target_root, slug, llm_ovr, skip_ops)
                with self._lock:
                    self._jobs[job_id]["queuePosition"] = pos
            else:
                threading.Thread(target=self._run_job, args=(job_id, target_root, slug, llm_ovr, skip_ops), daemon=True).start()
        else:
            self._run_job(job_id, target_root, slug, llm_ovr, skip_ops)
        persist_scan_state(self, self._state_store)
        return self.get_job(job_id) or job

    def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                return None
            out = dict(job)
            if out.get("status") == "queued" and out.get("mode") == "live-ollama":
                out["queuePosition"] = self._llm_queue.position_of(job_id)
            return out

    def cancel_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Marks a queued/running job as cancelled."""
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                return None
            if job["status"] in ("queued", "running"):
                job["cancelled"], job["status"], job["stage"] = True, "cancelled", "Cancelled"
                job["queuePosition"], job["finishedAt"] = 0, _utc_now_iso()
                job["logs"].append(f"[{_utc_now_iso()}] Scan cancelled by user.")
            snap = dict(job)
        persist_scan_state(self, self._state_store)
        return snap

    def get_job_events(self, job_id: str) -> Optional[List[Dict[str, Any]]]:
        """Returns structured SSE event dicts (`phase`, `log`, `done`) for `job_id`."""
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                return None
            events: List[Dict[str, Any]] = []
            for ph in job.get("phases") or []:
                events.append({"event": "phase", "data": {"jobId": job_id, **ph}})
            for line in job.get("logs") or []:
                events.append({"event": "log", "data": {"jobId": job_id, "line": line}})
            if job["status"] in ("completed", "failed", "cancelled"):
                events.append({"event": "done", "data": {"jobId": job_id, "status": job["status"], "result": job.get("result"), "error": job.get("error")}})
            return events

    def list_jobs(self, limit: int = 20) -> List[Dict[str, Any]]:
        with self._lock:
            return [dict(self._jobs[jid]) for jid in self._job_order[:limit] if jid in self._jobs]


__all__ = ["PortalScanManager", "WorkspaceRegistry", "inspect_ollama_status", "render_scan_manager_panel_html"]
