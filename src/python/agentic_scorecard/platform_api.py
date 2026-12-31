"""HTTP API v1 route handlers for Integrations/SIEM, OpenAPI Docs, MCP Server & AI Assistant."""

from __future__ import annotations

import json
from typing import Any, Callable, Dict, List, Optional, Tuple

from .agent_report_exporter import export_repo_report
from .api_docs import build_openapi_spec
from .feedback_report import render_feedback_report_markdown
from .html_report import render_interactive_html_report
from .api_v1_views import _all_entries, _collect_all_findings
from .assistant_engine import assistant_status, build_assistant_context, chat_with_assistant, execute_assistant_action
from .coverage_gaps import compute_repo_coverage_gaps
from .finding_aggregator import CollectorStateStore, aggregate_findings_into_collectors
from .finding_lifecycle import update_finding_labels
from .finding_state import ACTION_TO_STATUS, apply_finding_triage
from .mcp_server import McpServerAdapter
from .scan_history import collect_scan_history, get_scan_run_detail

ApiResponse = Tuple[int, str, bytes]


def _col_store(router: Any) -> CollectorStateStore:
    sdir = router.state_store.path.parent if (router.state_store and router.state_store.path) else None
    return CollectorStateStore(sdir)


def _handle_label_update(fid: str, body: Dict[str, Any], router: Any, envelope_fn: Callable[..., Dict[str, Any]]) -> ApiResponse:
    hit = next((f for f in _collect_all_findings(_all_entries(router.registry, router.load_entries), include_resolved=True) if f["id"] == fid), None)
    r_root = router.registry.get_path(hit["repo"]) if hit else None
    if hit is None or r_root is None:
        return _j(404, {"error": f"Unknown finding: {fid}"}, envelope_fn)
    try:
        out = update_finding_labels(r_root, fid, labels=body.get("labels"), add=body.get("add"), remove=body.get("remove"), snapshot=hit)
        return _j(200, out, envelope_fn)
    except ValueError as exc:
        return _j(400, {"error": str(exc)}, envelope_fn)


def _j(code: int, payload: Dict[str, Any], envelope_fn: Callable[..., Dict[str, Any]]) -> ApiResponse:
    return code, "application/json; charset=utf-8", json.dumps(envelope_fn(payload, source="live"), indent=2).encode("utf-8")


def code_json_saved(payload: Dict[str, Any], envelope_fn: Callable[..., Dict[str, Any]]) -> ApiResponse:
    return 200, "application/json; charset=utf-8", json.dumps(envelope_fn(payload, source="saved-run"), indent=2).encode("utf-8")


def _j_raw(code: int, payload: Any) -> ApiResponse:
    return code, "application/json; charset=utf-8", json.dumps(payload, indent=2).encode("utf-8")


def handle_platform_get(parts: List[str], router: Any, envelope_fn: Callable[..., Dict[str, Any]], qs: Optional[Dict[str, List[str]]] = None) -> Optional[ApiResponse]:
    """Handles GET routes for `/scans/history`, `/settings/integrations`, `/docs/openapi`, `/mcp`, `/assistant/status`."""
    if parts == ["findings", "collectors"]:
        g = lambda k: ((qs or {}).get(k) or [None])[0] or None
        all_f = _collect_all_findings(_all_entries(router.registry, router.load_entries), include_resolved=True)
        res = aggregate_findings_into_collectors(
            all_f, mode=g("mode") or g("groupBy") or "by_rule", scope=g("scope") or ("repo" if g("repo") else "org"),
            collector_states=_col_store(router).get_all(), repo=g("repo"), severity=g("severity"), ftype=g("type"),
            status=g("status"), discipline=g("discipline"), domain=g("domain"), criterion=g("criterion"),
            component=g("component"), directory=g("directory"), file_path=g("file"), effort_tier=g("effortTier"),
            value_band=g("valueBand"), label=g("label"), action_group=g("actionGroup"), action_sub=g("actionSub"), q=g("q"),
            hide_trivial=str(g("hideTrivial") if g("hideTrivial") is not None else "1").lower() in ("1", "true", "yes"),
            include_resolved=str(g("includeResolved") or "0").lower() in ("1", "true", "yes"),
            sort=g("sort") or "roi", page=int(g("page") or "1"), page_size=int(g("pageSize") or "50"),
        )
        return code_json_saved(res, envelope_fn)
    if len(parts) == 3 and parts[0] == "repos" and parts[2] == "export":
        entry = router._entry_for(parts[1])
        if not entry: return _j(404, {"error": f"Unknown repository: {parts[1]}"}, envelope_fn)
        g = lambda k: ((qs or {}).get(k) or [None])[0] or None
        try:
            exp = export_repo_report(entry["dossier"], fmt=g("format") or "agent-md", repo_root=entry["root"], hide_trivial=str(g("hideTrivial") if g("hideTrivial") is not None else "1").lower() in ("1", "true", "yes"), max_actions=int(g("maxActions") or "15"), feedback_md_renderer=render_feedback_report_markdown, html_renderer=render_interactive_html_report)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)
        return (200, exp["mimeType"], exp["content"].encode("utf-8")) if str(g("download") or "").lower() in ("1", "true", "yes") else code_json_saved(exp, envelope_fn)
    if len(parts) == 5 and parts[0] == "scans" and parts[1] == "history" and parts[4] == "export":
        entry = router._entry_for(parts[2])
        det = get_scan_run_detail(entry, parts[3]) if entry else None
        if not entry or not det: return _j(404, {"error": f"Unknown scan run: {parts[2]}/{parts[3]}"}, envelope_fn)
        g = lambda k: ((qs or {}).get(k) or [None])[0] or None
        ov, ch = det.get("overview") or {}, det.get("changes") or {}
        rctx = {"runId": ov.get("runId"), "createdAt": ov.get("createdAt"), "branch": ov.get("branch"), "commitSha": ov.get("commitSha"), "mode": ov.get("mode"), "scoreDelta": ch.get("scoreDelta"), "prevRunId": ch.get("prevRunId")}
        try:
            exp = export_repo_report(entry["dossier"], fmt=g("format") or "agent-md", repo_root=entry["root"], run_context=rctx, hide_trivial=str(g("hideTrivial") if g("hideTrivial") is not None else "1").lower() in ("1", "true", "yes"), max_actions=int(g("maxActions") or "15"), feedback_md_renderer=render_feedback_report_markdown, html_renderer=render_interactive_html_report)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)
        return (200, exp["mimeType"], exp["content"].encode("utf-8")) if str(g("download") or "").lower() in ("1", "true", "yes") else code_json_saved(exp, envelope_fn)
    if len(parts) == 3 and parts[0] == "repos" and parts[2] == "coverage":
        entry = router._entry_for(parts[1])
        return code_json_saved(compute_repo_coverage_gaps(entry["root"], entry["dossier"]), envelope_fn) if entry else _j(404, {"error": f"Unknown repository: {parts[1]}"}, envelope_fn)
    if parts == ["scans", "history"]:
        g = lambda k: ((qs or {}).get(k) or [None])[0] or None
        hist = collect_scan_history(_all_entries(router.registry, router.load_entries), repo=g("repo"), mode=g("mode"), limit=int(g("limit") or "60"))
        return code_json_saved(hist, envelope_fn)
    if len(parts) == 4 and parts[0] == "scans" and parts[1] == "history":
        entry = router._entry_for(parts[2])
        det = get_scan_run_detail(entry, parts[3]) if entry else None
        return code_json_saved(det, envelope_fn) if det else _j(404, {"error": f"Unknown scan run: {parts[2]}/{parts[3]}"}, envelope_fn)
    if parts == ["settings", "integrations"]:
        paths = router.registry.paths()
        return _j(200, router.integrations_store.list_catalog(paths[0] if paths else None), envelope_fn)
    if parts == ["docs", "openapi"]:
        from . import __version__
        return _j_raw(200, build_openapi_spec(__version__))
    if parts == ["mcp"]:
        return _j(200, McpServerAdapter(router).info(), envelope_fn)
    if parts == ["assistant", "status"]:
        return _j(200, assistant_status(router), envelope_fn)
    return None


def handle_platform_post(parts: List[str], body: Dict[str, Any], router: Any, envelope_fn: Callable[..., Dict[str, Any]]) -> Optional[ApiResponse]:
    """Handles POST routes for `/settings/integrations/:id/test`, `/mcp`, `/assistant/*`."""
    if len(parts) == 3 and parts[0] == "findings" and parts[2] == "labels":
        return _handle_label_update(parts[1], body, router, envelope_fn)
    if len(parts) == 4 and parts[0] == "findings" and parts[1] == "collectors" and parts[3] == "actions":
        try:
            col = _col_store(router).update_collector(
                parts[2], action=body.get("action"), reason=str(body.get("reason") or ""),
                labels=body.get("labels"), add_labels=body.get("addLabels"), remove_labels=body.get("removeLabels"),
            )
            members_updated = 0
            if body.get("applyToMembers"):
                all_f = {f["id"]: f for f in _collect_all_findings(_all_entries(router.registry, router.load_entries), include_resolved=True)}
                m_ids = [str(x) for x in (body.get("memberIds") or []) if x]
                act = str(body.get("action") or "").strip().lower()
                reason = str(body.get("reason") or "").strip() or (f"Bulk collector {act}" if act else "")
                for mid in m_ids:
                    hit = all_f.get(mid)
                    r_root = router.registry.get_path(hit["repo"]) if hit else None
                    if not hit or not r_root:
                        continue
                    if act in ACTION_TO_STATUS:
                        apply_finding_triage(r_root, mid, act, reason=reason, snapshot=hit)
                    if body.get("addLabels") or body.get("removeLabels") or body.get("labels") is not None:
                        update_finding_labels(r_root, mid, labels=body.get("labels"), add=body.get("addLabels"), remove=body.get("removeLabels"), snapshot=hit)
                    members_updated += 1
            return _j(200, {"collector": col, "membersUpdated": members_updated}, envelope_fn)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)
    if len(parts) == 4 and parts[0] == "settings" and parts[1] == "integrations" and parts[3] == "test":
        paths = router.registry.paths()
        res = router.integrations_store.test_integration(parts[2], paths[0] if paths else None, ollama_url=router._providers.get("baseUrl"))
        return _j(200, res, envelope_fn)
    if parts == ["mcp"]:
        if not router.integrations_store.get_config("mcp-server").get("enabled", True):
            return _j_raw(503, {"jsonrpc": "2.0", "id": body.get("id"), "error": {"code": -32000, "message": "MCP server endpoint is disabled in Settings -> Integrations."}})
        resp = McpServerAdapter(router).handle_jsonrpc(body)
        return _j_raw(200, resp if resp is not None else {"ok": True})
    if parts == ["assistant", "context"]:
        ctx = build_assistant_context(router, body.get("scopes"), active_repo=body.get("activeRepo"))
        return _j(200, {k: v for k, v in ctx.items() if k != "contextText"}, envelope_fn)
    if parts == ["assistant", "chat"]:
        res = chat_with_assistant(
            router,
            message=str(body.get("message") or ""),
            history=body.get("history") if isinstance(body.get("history"), list) else [],
            scopes=body.get("scopes") if isinstance(body.get("scopes"), dict) else None,
            active_repo=str(body.get("activeRepo") or "").strip() or None,
            allow_actions=bool(body.get("allowActions", False)),
        )
        code = int(res.pop("statusCode", 200))
        return _j(code, res, envelope_fn)
    if parts == ["assistant", "execute"]:
        try:
            out = execute_assistant_action(
                router,
                action=str(body.get("action") or ""),
                params=body.get("params") if isinstance(body.get("params"), dict) else {},
                approved=bool(body.get("approved", False)),
            )
            return _j(200, out, envelope_fn)
        except PermissionError as exc:
            return _j(403, {"error": str(exc)}, envelope_fn)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)
    return None


def handle_platform_put(parts: List[str], body: Dict[str, Any], router: Any, envelope_fn: Callable[..., Dict[str, Any]]) -> Optional[ApiResponse]:
    """Handles PUT routes for `/settings/integrations/:id`."""
    if len(parts) == 3 and parts[0] == "findings" and parts[2] == "labels":
        return _handle_label_update(parts[1], body, router, envelope_fn)
    if len(parts) == 3 and parts[0] == "settings" and parts[1] == "integrations":
        try:
            res = router.integrations_store.update_integration(parts[2], body.get("config") if isinstance(body.get("config"), dict) else body)
            router.integrations_store.emit_siem_event("integration.updated", severity="info", actor="portal", detail={"integrationId": parts[2]})
            return _j(200, res, envelope_fn)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)
    return None


__all__ = ["handle_platform_get", "handle_platform_post", "handle_platform_put"]
