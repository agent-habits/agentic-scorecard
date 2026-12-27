"""
Web Command Center Target-Directory & Local Ollama Scan Manager.

Provides thread-safe dynamic workspace registration, non-blocking local/remote
Ollama model inspection, background or synchronous scan execution, and the
responsive HTML panel embedded into the Command Center Repositories view.
"""

from __future__ import annotations

import html
import json
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .feedback_report import (
    generate_target_repo_feedback_report,
    render_feedback_report_markdown,
    write_feedback_report_bundle,
)
from .html_report import render_interactive_html_report
from .model_advisor import advise_models_from_catalog, query_ollama_installed_models
from .repo_config import ensure_repo_scoring_workspace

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

    def __init__(self, initial_paths: List[str | Path]) -> None:
        self._lock = threading.Lock()
        self._order: List[str] = []
        self._by_name: Dict[str, Path] = {}
        self._by_resolved: Dict[Path, str] = {}
        for p in initial_paths:
            if p is not None and Path(p).expanduser().resolve().is_dir():
                self.add_workspace(p)

    def add_workspace(self, raw_path: str | Path) -> Dict[str, Any]:
        """Validates, deduplicates, and registers a directory path for src/portal scanning."""
        text = str(raw_path or "").strip()
        if not text:
            raise ValueError("Directory path must not be empty.")
        resolved = Path(text).expanduser().resolve()
        if not resolved.exists() or not resolved.is_dir():
            raise ValueError(f"Directory does not exist: {text}")
        with self._lock:
            if resolved in self._by_resolved:
                slug = self._by_resolved[resolved]
                return _describe_workspace(slug, resolved)
            base = resolved.name or "workspace"
            slug = base
            idx = 2
            while slug in self._by_name:
                slug = f"{base}-{idx}"
                idx += 1
            self._order.append(slug)
            self._by_name[slug] = resolved
            self._by_resolved[resolved] = slug
            return _describe_workspace(slug, resolved)

    def remove_workspace(self, name: str) -> bool:
        """Unregisters a workspace from the active src/portal session without deleting files."""
        with self._lock:
            root = self._by_name.pop(name, None)
            if root is None:
                return False
            self._by_resolved.pop(root, None)
            self._order = [s for s in self._order if s != name]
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
    roles = advice.get("recommendedRoles") or {}
    return {
        "reachable": bool(info["reachable"]),
        "baseUrl": chat_url.split("/api/")[0] if "/api/" in chat_url else chat_url,
        "tagsUrl": info["tagsUrl"],
        "installedCount": len(info["models"]),
        "models": info["models"],
        "recommendedPrimary": (roles.get("codeDisciplineChair") or {}).get("model") or "qwen2.5-coder:14b",
        "recommendedAdversarial": (roles.get("adversarialProsecutor") or {}).get("model") or "gemma4:latest",
        "pullRecommendations": advice.get("suggestedPullCommands") or [],
        "error": info.get("error"),
    }


class PortalScanManager:
    """Executes and tracks Static and Live Ollama repository scans inside the portal."""

    def __init__(self, registry: WorkspaceRegistry) -> None:
        self.registry = registry
        self._lock = threading.Lock()
        self._jobs: Dict[str, Dict[str, Any]] = {}
        self._job_order: List[str] = []

    def _run_job(self, job_id: str, root: Path, slug: str, llm_ovr: Dict[str, Any], skip_ops: bool) -> None:
        t0 = time.perf_counter()
        with self._lock:
            job = self._jobs[job_id]
            job["status"] = "running"
            job["stage"] = "Scanning repository & scoring rubric"
        try:
            dossier = generate_target_repo_feedback_report(
                root,
                profile=job["profile"],
                include_live_llm=(job["mode"] == "live-ollama"),
                max_batches=job["maxBatches"],
                scan_strategy=job["scanStrategy"],
                include_ops_live=not skip_ops,
                llm_overrides=llm_ovr,
            )
            md_text = render_feedback_report_markdown(dossier)
            html_text = render_interactive_html_report(dossier, markdown_text=md_text)
            write_feedback_report_bundle(dossier, md_text, html_text)
            cs = dossier["comprehensiveReport"]["summary"]
            live = dossier.get("liveLlmEvaluation") or {}
            result = {
                "finalScore": cs["finalScore"],
                "hybridScore": (live.get("scores") or {}).get("hybridCompositeScore"),
                "tier": cs["tier"],
                "gateAction": cs["gateAction"],
                "reportUrl": f"/repos/{slug}/{root.name}-feedback-report.html",
                "sqliteRunId": dossier.get("sqliteRunId"),
                "llmVerdict": (live.get("llmHealthTelemetry") or {}).get("limitsCheckVerdict"),
            }
            with self._lock:
                self._jobs[job_id].update({
                    "status": "completed",
                    "stage": "Completed",
                    "finishedAt": _utc_now_iso(),
                    "durationMs": round((time.perf_counter() - t0) * 1000.0, 1),
                    "result": result,
                })
        except Exception as exc:
            with self._lock:
                self._jobs[job_id].update({
                    "status": "failed",
                    "stage": "Failed",
                    "finishedAt": _utc_now_iso(),
                    "durationMs": round((time.perf_counter() - t0) * 1000.0, 1),
                    "error": str(exc),
                })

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

        raw_mb = payload.get("maxBatches", 4)
        max_batches: int | str = "all" if str(raw_mb).strip().lower() == "all" else max(1, int(raw_mb))
        llm_ovr = {
            "ollamaUrl": str(payload.get("ollamaUrl") or "").strip() or None,
            "primaryModel": str(payload.get("primaryModel") or "").strip() or None,
            "adversarialModel": str(payload.get("adversarialModel") or "").strip() or None,
        }
        job_id = f"scan-{uuid.uuid4().hex[:8]}"
        job: Dict[str, Any] = {
            "jobId": job_id, "repo": slug, "path": str(target_root).replace("\\", "/"),
            "profile": profile, "mode": mode, "maxBatches": max_batches, "scanStrategy": strategy,
            "primaryModel": llm_ovr["primaryModel"], "adversarialModel": llm_ovr["adversarialModel"],
            "ollamaUrl": llm_ovr["ollamaUrl"], "status": "queued", "stage": "Queued",
            "startedAt": _utc_now_iso(), "finishedAt": None, "durationMs": None, "result": None, "error": None,
        }
        with self._lock:
            self._jobs[job_id] = job
            self._job_order.insert(0, job_id)

        skip_ops = bool(payload.get("skipOpsLive", False))
        if bool(payload.get("asyncRun", True)):
            threading.Thread(target=self._run_job, args=(job_id, target_root, slug, llm_ovr, skip_ops), daemon=True).start()
        else:
            self._run_job(job_id, target_root, slug, llm_ovr, skip_ops)
        return self.get_job(job_id) or job

    def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            job = self._jobs.get(job_id)
            return dict(job) if job is not None else None

    def list_jobs(self, limit: int = 20) -> List[Dict[str, Any]]:
        with self._lock:
            return [dict(self._jobs[jid]) for jid in self._job_order[:limit] if jid in self._jobs]


def render_scan_manager_panel_html(dossiers: List[Dict[str, Any]]) -> str:
    """Renders the jargon-free Directory Registration & Local Ollama Scan Manager panel."""
    esc = lambda v: html.escape(str(v or ""), quote=True)
    repo_opts = "".join(f'<option value="{esc(d["repoName"])}">{esc(d["repoName"])}</option>' for d in dossiers)
    chips = "".join(
        f'<span class="ws-chip" data-ws="{esc(d["repoName"])}"><code>{esc(d["repoName"])}</code>'
        f'<button type="button" class="ws-rm" title="Remove from session" aria-label="Remove {esc(d["repoName"])}" '
        f'onclick="removeWorkspaceDir(\'{esc(d["repoName"])}\', this)">×</button></span>'
        for d in dossiers
    )
    return f"""
<div class="panel" id="scan-manager-panel" aria-label="Directory and Local Ollama Scan Manager">
  <div class="panel-hdr">
    <h3>Target Directory &amp; Local Ollama Scan Manager</h3>
    <span id="ollama-status-pill" class="pill mut">Ollama: Not Checked</span>
  </div>
  <div class="scan-bar">
    <input id="ws-path-input" type="text" aria-label="Target repository directory path" placeholder="Enter local directory path to add and scan..."/>
    <button id="btn-add-ws" type="button" class="btn xs" onclick="addWorkspaceDir(this)">+ Add Directory</button>
    <button id="btn-check-ollama" type="button" class="btn xs ghost" onclick="checkOllamaModels(this)">Check Ollama Models</button>
  </div>
  <div id="ws-chip-list" class="ws-chips">{chips}</div>
  <div class="scan-grid">
    <div class="scan-field"><label for="scan-repo-sel">Target Workspace</label><select id="scan-repo-sel">{repo_opts}</select></div>
    <div class="scan-field"><label for="scan-profile">Depth Profile</label><select id="scan-profile"><option value="comprehensive" selected>comprehensive</option><option value="standard">standard</option><option value="lite">lite</option><option value="full-catalog">full-catalog</option></select></div>
    <div class="scan-field"><label for="scan-mode">Execution Mode</label><select id="scan-mode"><option value="static" selected>Static Fast ($0)</option><option value="live-ollama">Live Local Ollama</option></select></div>
    <div class="scan-field"><label for="scan-batches">Batch Budget</label><select id="scan-batches"><option value="4" selected>4 batches</option><option value="2">2 batches</option><option value="8">8 batches</option><option value="all">Full Repo (all)</option></select></div>
    <div class="scan-field"><label for="scan-ollama-url">Ollama Endpoint</label><input id="scan-ollama-url" type="text" value="http://127.0.0.1:11434" aria-label="Ollama base URL"/></div>
    <div class="scan-field"><label for="scan-primary-model">Chair Model</label><select id="scan-primary-model"><option value="">Auto (.env / Recommended)</option><option value="qwen2.5-coder:14b">qwen2.5-coder:14b</option><option value="qwen2.5-coder:7b">qwen2.5-coder:7b</option></select></div>
    <div class="scan-field"><label for="scan-adv-model">Prosecutor Model</label><select id="scan-adv-model"><option value="">Auto (Cross-Family)</option><option value="gemma4:latest">gemma4:latest</option><option value="deepseek-r1:8b">deepseek-r1:8b</option></select></div>
    <div class="scan-field scan-go"><label>&nbsp;</label><button id="btn-launch-scan" type="button" class="btn" onclick="launchManagedScan(this)">▶ Launch Scan</button></div>
  </div>
  <div id="scan-job-status" class="scan-status muted mono" aria-live="polite">Ready to register any local directory and trigger a Static or Live Ollama scan.</div>
</div>"""
