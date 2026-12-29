"""Versioned HTTP router for Portal JSON API v1 (`/api/v1/*`).

Implements all endpoints defined in the Portal Master Design specification,
including Server-Sent Events (`GET /api/v1/scans/:id/events`) and live PR gates
that never overwrite saved runs.
"""

from __future__ import annotations

import json
import os
import tempfile
import urllib.parse
import uuid
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from .api_v1_views import (
    apply_config_v1,
    build_components_v1,
    build_criterion_detail_v1,
    build_habits_matrix_v1,
    build_history_v1,
    build_policy_catalog_v1,
    build_portfolio_v1,
    build_repo_summary_v1,
    build_run_diff_v1,
    build_scorecard_tree_v1,
    envelope,
    preview_config_diff_v1,
    utc_now_iso,
)
from .feedback_report import generate_target_repo_feedback_report
from .finding_state import apply_finding_triage, load_finding_states
from .findings import export_findings, normalize_repo_findings, query_findings
from .offline_bundle import build_offline_markdown_zip
from .repo_config import ensure_repo_scoring_workspace
from .rubric_compiler import compute_canonical_rubric_fingerprint
from .rubric_store import RubricStore
from .scan_manager import PortalScanManager, WorkspaceRegistry, inspect_ollama_status
from .service_api import evaluate_pr_non_regression_gate

ApiResponse = Tuple[int, str, bytes]


def _json_resp(code: int, payload: Any) -> ApiResponse:
    return code, "application/json; charset=utf-8", json.dumps(payload, indent=2).encode("utf-8")


def _all_entries(registry: WorkspaceRegistry, load_entries: Callable[[List[Path]], List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    raw = load_entries(registry.paths())
    ws_map = {Path(w["path"]).resolve(): w["name"] for w in registry.list_workspaces()}
    for e in raw:
        e["slug"] = ws_map.get(e["root"].resolve(), e["root"].name)
    return raw


def _collect_all_findings(entries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for e in entries:
        out.extend(normalize_repo_findings(e["slug"], e["dossier"], state_map=load_finding_states(e["root"])))
    return out


class ApiV1Router:
    """Stateful router for `/api/v1/*` requests inside `portal_server.py`."""

    def __init__(
        self,
        registry: WorkspaceRegistry,
        scan_mgr: PortalScanManager,
        load_entries: Callable[[List[Path]], List[Dict[str, Any]]],
        *,
        portal_mode: str = "next",
        dist_dir: Optional[Path] = None,
    ) -> None:
        self.registry = registry
        self.scan_mgr = scan_mgr
        self.load_entries = load_entries
        self.portal_mode = portal_mode
        self.dist_dir = dist_dir
        self._gates: Dict[str, Dict[str, Any]] = {}
        self._providers: Dict[str, Any] = {
            "provider": os.getenv("REPO_SCORE_LLM_PROVIDER", "ollama"),
            "baseUrl": os.getenv("REPO_SCORE_LLM_BASE_URL", "http://127.0.0.1:11434"),
            "primaryModel": os.getenv("REPO_SCORE_LLM_MODEL", "qwen2.5-coder:14b"),
            "adversarialModel": os.getenv("REPO_SCORE_ADVERSARIAL_MODEL", "gemma4:latest"),
        }
        try:
            pack = RubricStore(Path(__file__).resolve().parents[3]).load_tier_pack("comprehensive", use_disk_cache=True)
            self._rubric_fp = compute_canonical_rubric_fingerprint(pack)
        except Exception:
            self._rubric_fp = ""

    def _entry_for(self, slug: str) -> Optional[Dict[str, Any]]:
        for e in _all_entries(self.registry, self.load_entries):
            if e["slug"] == slug:
                return e
        return None

    def handle_get(self, path: str, qs: Dict[str, List[str]]) -> Optional[ApiResponse]:
        if not path.startswith("/api/v1/"):
            return None
        from . import __version__

        parts = [p for p in path[len("/api/v1/"):].split("/") if p]
        if parts == ["health"]:
            dist_ready = bool(self.dist_dir and (self.dist_dir / "index.html").is_file())
            return _json_resp(200, envelope({
                "status": "ok",
                "portalVersion": __version__,
                "portalMode": self.portal_mode,
                "rubricFingerprint": self._rubric_fp,
                "buildId": "dev" if not dist_ready else "dist",
                "workspaces": len(self.registry.paths()),
                "distReady": dist_ready,
            }, source="live"))
        if parts == ["portfolio"]:
            return _json_resp(200, build_portfolio_v1(_all_entries(self.registry, self.load_entries)))
        if parts == ["repos"]:
            return _json_resp(200, envelope({"repos": self.registry.list_workspaces()}, source="live"))
        if parts[0] == "repos" and len(parts) >= 2:
            slug = parts[1]
            entry = self._entry_for(slug)
            if entry is None:
                return _json_resp(404, envelope({"error": f"Unknown repository: {slug}"}, source="live"))
            if len(parts) == 2:
                return _json_resp(200, build_repo_summary_v1(entry))
            sub = parts[2]
            if sub == "scorecard":
                return _json_resp(200, build_scorecard_tree_v1(entry))
            if sub == "criteria" and len(parts) == 4:
                det = build_criterion_detail_v1(entry, parts[3], entry["root"])
                return _json_resp(200, det) if det else _json_resp(404, envelope({"error": f"Unknown criterion: {parts[3]}"}, source="saved-run"))
            if sub == "components":
                return _json_resp(200, build_components_v1(entry))
            if sub == "history":
                lim = int((qs.get("limit") or ["30"])[0])
                return _json_resp(200, build_history_v1(entry["root"], limit=lim))
            if sub == "runs" and len(parts) == 6 and parts[4] == "diff":
                return _json_resp(200, build_run_diff_v1(entry["root"], parts[3], parts[5]))
            if sub == "config":
                from .posture_workbench import get_repo_posture_config
                return _json_resp(200, envelope(get_repo_posture_config(entry["root"]), source="live"))
        if parts == ["findings"]:
            all_f = _collect_all_findings(_all_entries(self.registry, self.load_entries))
            res = query_findings(
                all_f,
                repo=(qs.get("repo") or [None])[0],
                severity=(qs.get("severity") or [None])[0],
                ftype=(qs.get("type") or [None])[0],
                status=(qs.get("status") or [None])[0],
                q=(qs.get("q") or [None])[0],
                sort=(qs.get("sort") or ["priority"])[0] or "priority",
                page=int((qs.get("page") or ["1"])[0]),
                page_size=int((qs.get("pageSize") or ["50"])[0]),
            )
            return _json_resp(200, envelope(res, source="saved-run"))
        if parts[0] == "findings" and len(parts) == 2:
            hit = next((f for f in _collect_all_findings(_all_entries(self.registry, self.load_entries)) if f["id"] == parts[1]), None)
            return _json_resp(200, envelope(hit, source="saved-run")) if hit else _json_resp(404, envelope({"error": f"Unknown finding: {parts[1]}"}, source="saved-run"))
        if parts == ["scans"]:
            return _json_resp(200, envelope({"jobs": self.scan_mgr.list_jobs()}, source="live"))
        if parts[0] == "scans" and len(parts) == 2:
            job = self.scan_mgr.get_job(parts[1])
            return _json_resp(200, envelope(job, source="live")) if job else _json_resp(404, envelope({"error": f"Unknown scan: {parts[1]}"}, source="live"))
        if parts[0] == "scans" and len(parts) == 3 and parts[2] == "events":
            events = self.scan_mgr.get_job_events(parts[1])
            if events is None:
                return _json_resp(404, envelope({"error": f"Unknown scan: {parts[1]}"}, source="live"))
            sse = "".join(f"event: {ev['event']}\ndata: {json.dumps(ev['data'])}\n\n" for ev in events)
            return 200, "text/event-stream; charset=utf-8", sse.encode("utf-8")
        if parts == ["gates"]:
            return _json_resp(200, envelope({"gates": list(self._gates.values())}, source="live"))
        if parts[0] == "gates" and len(parts) == 2:
            g = self._gates.get(parts[1])
            return _json_resp(200, envelope(g, source="live")) if g else _json_resp(404, envelope({"error": f"Unknown gate: {parts[1]}"}, source="live"))
        if parts == ["policy", "catalog"]:
            tier = (qs.get("tier") or ["full-catalog"])[0]
            paths = self.registry.paths()
            return _json_resp(200, build_policy_catalog_v1(tier=tier, repo_root=paths[0] if paths else None))
        if parts[0] == "policy" and len(parts) == 3 and parts[1] == "criteria":
            paths = self.registry.paths()
            if paths:
                entry = self._entry_for(self.registry.list_workspaces()[0]["name"])
                if entry:
                    det = build_criterion_detail_v1(entry, parts[2], entry["root"])
                    if det:
                        return _json_resp(200, det)
            return _json_resp(404, envelope({"error": f"Unknown criterion: {parts[2]}"}, source="cache"))
        if parts == ["habits"]:
            return _json_resp(200, build_habits_matrix_v1(_all_entries(self.registry, self.load_entries)))
        if parts == ["settings", "providers"]:
            return _json_resp(200, envelope(dict(self._providers), source="live"))
        if parts == ["settings", "integrations"]:
            from .posture_workbench import build_integrations_and_stubs_catalog
            paths = self.registry.paths()
            cat = build_integrations_and_stubs_catalog(paths[0]) if paths else {"integrations": [], "activeCount": 0, "configurableCount": 0, "comingSoonCount": 0}
            return _json_resp(200, envelope(cat, source="live"))
        if parts == ["exports", "offline-zip"]:
            tier = (qs.get("tier") or ["full-catalog"])[0]
            paths = self.registry.paths()
            with tempfile.TemporaryDirectory() as tmp:
                zp = Path(tmp) / "agentic-scorecard-offline-kit.zip"
                build_offline_markdown_zip(zp, target_repo=paths[0] if paths else None, tier=tier)
                return 200, "application/zip", zp.read_bytes()
        return _json_resp(404, envelope({"error": f"Unknown API v1 endpoint: {path}"}, source="live"))

    def handle_post(self, path: str, body: Dict[str, Any]) -> Optional[ApiResponse]:
        if not path.startswith("/api/v1/"):
            return None
        parts = [p for p in path[len("/api/v1/"):].split("/") if p]
        if parts == ["repos"]:
            try:
                ws = self.registry.add_workspace(body.get("path") or "")
                job = self.scan_mgr.start_scan({"repo": ws["name"], "asyncRun": bool(body.get("scanNow", True))}) if body.get("scanNow") else None
                return _json_resp(201, envelope({"workspace": ws, "job": job}, source="live"))
            except ValueError as exc:
                return _json_resp(400, envelope({"error": str(exc)}, source="live"))
        if parts[0] == "repos" and len(parts) == 3 and parts[2] == "discover":
            from .discovery import discover_repository_setup, write_discovered_config
            r_root = self.registry.get_path(parts[1])
            if r_root is None:
                return _json_resp(404, envelope({"error": f"Unknown repository: {parts[1]}"}, source="live"))
            plan = discover_repository_setup(r_root, profile=str(body.get("profile") or "comprehensive"))
            persisted = write_discovered_config(r_root, plan, target_scope="root" if body.get("writeRootConfig") else "workspace", overwrite=bool(body.get("overwrite", False))) if (body.get("writeRootConfig") or body.get("persistWorkspace", False)) else None
            return _json_resp(200, envelope({**plan, "persisted": persisted}, source="live"))
        if parts[0] == "repos" and len(parts) == 4 and parts[2] == "config" and parts[3] == "preview":
            r_root = self.registry.get_path(parts[1])
            if r_root is None:
                return _json_resp(404, envelope({"error": f"Unknown repository: {parts[1]}"}, source="live"))
            return _json_resp(200, preview_config_diff_v1(r_root, body.get("updates") or body))
        if parts[0] == "findings" and len(parts) == 3 and parts[2] == "actions":
            fid = parts[1]
            action = str(body.get("action") or "")
            reason = str(body.get("reason") or "")
            hit = next((f for f in _collect_all_findings(_all_entries(self.registry, self.load_entries)) if f["id"] == fid), None)
            if hit is None:
                return _json_resp(404, envelope({"error": f"Unknown finding: {fid}"}, source="live"))
            r_root = self.registry.get_path(hit["repo"])
            if r_root is None:
                return _json_resp(404, envelope({"error": f"Unknown repo for finding: {hit['repo']}"}, source="live"))
            try:
                rec = apply_finding_triage(r_root, fid, action, reason=reason)
                return _json_resp(200, envelope({"triage": rec}, source="live"))
            except ValueError as exc:
                return _json_resp(400, envelope({"error": str(exc)}, source="live"))
        if parts == ["findings", "export"]:
            all_f = _collect_all_findings(_all_entries(self.registry, self.load_entries))
            ids = set(body.get("ids") or [])
            chosen = [f for f in all_f if not ids or f["id"] in ids]
            fmt = str(body.get("format") or "markdown")
            return _json_resp(200, envelope({"format": fmt, "count": len(chosen), "payload": export_findings(chosen, fmt=fmt)}, source="saved-run"))
        if parts == ["scans"]:
            try:
                job = self.scan_mgr.start_scan(body)
                return _json_resp(202 if job["status"] in ("queued", "running") else 200, envelope(job, source="live"))
            except ValueError as exc:
                return _json_resp(400, envelope({"error": str(exc)}, source="live"))
        if parts == ["gates"]:
            repo = str(body.get("repo") or "")
            r_root = self.registry.get_path(repo)
            if r_root is None:
                return _json_resp(404, envelope({"error": f"Unknown repository: {repo}"}, source="live"))
            dossier = generate_target_repo_feedback_report(r_root, profile=str(body.get("profile") or "comprehensive"), include_live_llm=False, save_to_db=False, include_ops_live=False)
            gate = evaluate_pr_non_regression_gate(dossier, db_path=ensure_repo_scoring_workspace(r_root)["dbPath"], base_branch=str(body.get("baseBranch") or "main"), min_score=float(body.get("minScore") or 6.5))
            gid = f"gate-{uuid.uuid4().hex[:8]}"
            rec = {**gate, "gateId": gid, "createdAt": utc_now_iso()}
            self._gates[gid] = rec
            return _json_resp(200, envelope(rec, source="live"))
        if parts == ["settings", "providers", "test"]:
            return _json_resp(200, envelope(inspect_ollama_status(body.get("baseUrl") or self._providers.get("baseUrl")), source="live"))
        return _json_resp(404, envelope({"error": f"Unknown API v1 endpoint: {path}"}, source="live"))

    def handle_put(self, path: str, body: Dict[str, Any]) -> Optional[ApiResponse]:
        if not path.startswith("/api/v1/"):
            return None
        parts = [p for p in path[len("/api/v1/"):].split("/") if p]
        if parts[0] == "repos" and len(parts) == 3 and parts[2] == "config":
            r_root = self.registry.get_path(parts[1])
            if r_root is None:
                return _json_resp(404, envelope({"error": f"Unknown repository: {parts[1]}"}, source="live"))
            return _json_resp(200, apply_config_v1(r_root, body.get("updates") or body))
        if parts == ["settings", "providers"]:
            for k in ("provider", "baseUrl", "primaryModel", "adversarialModel"):
                if k in body and body[k] is not None:
                    self._providers[k] = str(body[k]).strip()
            return _json_resp(200, envelope(dict(self._providers), source="live"))
        return _json_resp(404, envelope({"error": f"Unknown API v1 endpoint: {path}"}, source="live"))

    def handle_delete(self, path: str) -> Optional[ApiResponse]:
        if not path.startswith("/api/v1/"):
            return None
        parts = [p for p in path[len("/api/v1/"):].split("/") if p]
        if parts[0] == "repos" and len(parts) == 2:
            ok = self.registry.remove_workspace(parts[1])
            return _json_resp(200 if ok else 404, envelope({"removed": parts[1], "ok": ok}, source="live"))
        if parts[0] == "scans" and len(parts) == 2:
            job = self.scan_mgr.cancel_job(parts[1])
            return _json_resp(200, envelope(job, source="live")) if job else _json_resp(404, envelope({"error": f"Unknown scan: {parts[1]}"}, source="live"))
        return _json_resp(404, envelope({"error": f"Unknown API v1 endpoint: {path}"}, source="live"))
