"""HTTP API v1 route handlers for Integrations/SIEM, OpenAPI Docs, MCP Server & AI Assistant."""

from __future__ import annotations

import json
from typing import Any, Callable, Dict, List, Optional, Tuple

from .agent_report_exporter import export_repo_report
from .api_docs import build_openapi_spec
from .feedback_report import render_feedback_report_markdown
from .html_report import render_interactive_html_report
from .api_v1_views import _all_entries, _collect_all_findings
from .assistant_api import handle_assistant_delete, handle_assistant_get, handle_assistant_post, handle_assistant_put
from .coverage_gaps import compute_repo_coverage_gaps
from .docker_stack import detect_host_hardware_profile
from .finding_aggregator import CollectorStateStore, aggregate_findings_into_collectors
from .finding_lifecycle import update_finding_labels
from .finding_state import ACTION_TO_STATUS, apply_finding_triage
from .mcp_server import McpServerAdapter
from .model_advisor import query_provider_models
from .runtime_orchestrator import ModelPullManager, execute_compose_action, generate_dynamic_compose, inspect_compose_containers, normalize_runtime_config
from .scan_history import collect_scan_history, get_scan_run_detail

ApiResponse = Tuple[int, str, bytes]


def _pull_mgr(router: Any) -> ModelPullManager:
    mgr = getattr(router, "_pull_mgr", None)
    if mgr is None:
        mgr = ModelPullManager()
        router._pull_mgr = mgr
    return mgr


def _sanitized_providers(router: Any) -> Dict[str, Any]:
    out = {k: v for k, v in router._providers.items() if k != "apiKey"}
    out["apiKeySet"] = bool(str(router._providers.get("apiKey") or "").strip())
    return out


def _runtime_snapshot(router: Any, *, write_files: bool = False) -> Dict[str, Any]:
    from pathlib import Path
    repo_root = Path(__file__).resolve().parents[3]
    sdir = router.state_store.path.parent if (router.state_store and router.state_store.path) else None
    rt_cfg = normalize_runtime_config(router.state_store.load_runtime_config() if router.state_store else {})
    hw = detect_host_hardware_profile(probe_subprocesses=True)
    host_probe = query_provider_models("ollama", router._providers.get("baseUrl") or "http://127.0.0.1:11434", host_vram_gb=hw.get("vramGb"), timeout_sec=1)
    gen = generate_dynamic_compose(repo_root, rt_cfg, router._providers, router.registry.paths(), state_dir=sdir, hw_profile=hw, host_ollama_reachable=bool(host_probe.get("reachable")), write_files=write_files)
    ctrs = inspect_compose_containers(Path(gen["composePath"]), gen["config"]["projectName"], can_control=bool(hw.get("canControlDocker")))
    return {"hardware": hw, "config": gen["config"], "generated": gen, "containers": ctrs, "hostOllamaReachable": bool(host_probe.get("reachable")), "workspaceCount": len(router.registry.paths())}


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
        gm = lambda k: ",".join(v for v in ((qs or {}).get(k) or []) if v) or None
        all_f = _collect_all_findings(_all_entries(router.registry, router.load_entries), include_resolved=True)
        res = aggregate_findings_into_collectors(
            all_f, mode=g("mode") or g("groupBy") or "by_rule", scope=g("scope") or ("repo" if (g("repo") and "," not in str(g("repo"))) else "org"),
            collector_states=_col_store(router).get_all(), repo=gm("repo"), severity=gm("severity"), ftype=gm("type"),
            status=gm("status"), discipline=gm("discipline"), domain=gm("domain"), criterion=gm("criterion"),
            component=gm("component"), directory=gm("directory"), file_path=gm("file"), effort_tier=gm("effortTier"),
            value_band=gm("valueBand"), label=gm("label"), action_group=gm("actionGroup"), action_sub=gm("actionSub"), q=g("q"), fql=g("fql"),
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
    if parts == ["settings", "providers", "discover"]:
        g = lambda k: ((qs or {}).get(k) or [None])[0] or None
        hw = detect_host_hardware_profile(probe_subprocesses=True)
        prv = g("provider") or router._providers.get("provider") or "ollama"
        burl = g("baseUrl") or router._providers.get("baseUrl") or "http://127.0.0.1:11434"
        disc = query_provider_models(prv, burl, api_key=router._providers.get("apiKey"), host_vram_gb=hw.get("vramGb"), timeout_sec=3)
        return _j(200, {"hardware": hw, "discovery": disc, "providers": _sanitized_providers(router), "pulls": _pull_mgr(router).list_pulls()}, envelope_fn)
    if parts == ["settings", "providers", "pulls"]:
        return _j(200, {"pulls": _pull_mgr(router).list_pulls()}, envelope_fn)
    if len(parts) == 3 and parts[0] == "policy" and parts[1] == "disciplines":
        from .policy_knowledge import build_discipline_knowledge_v1
        det = build_discipline_knowledge_v1(parts[2], _all_entries(router.registry, router.load_entries), router.gov_store)
        return _j(200, det, envelope_fn) if det else _j(404, {"error": f"Unknown discipline: {parts[2]}"}, envelope_fn)
    if len(parts) == 3 and parts[0] == "policy" and parts[1] == "domains":
        from .policy_knowledge import build_domain_knowledge_v1
        det = build_domain_knowledge_v1(parts[2], _all_entries(router.registry, router.load_entries), router.gov_store)
        return _j(200, det, envelope_fn) if det else _j(404, {"error": f"Unknown domain: {parts[2]}"}, envelope_fn)
    if parts == ["settings", "runtime"]:
        return _j(200, _runtime_snapshot(router, write_files=False), envelope_fn)
    if parts == ["settings", "integrations"]:
        paths = router.registry.paths()
        return _j(200, router.integrations_store.list_catalog(paths[0] if paths else None), envelope_fn)
    if parts == ["docs", "openapi"]:
        from . import __version__
        return _j_raw(200, build_openapi_spec(__version__))
    if parts == ["mcp"]:
        return _j(200, McpServerAdapter(router).info(), envelope_fn)
    if parts and parts[0] == "assistant":
        return handle_assistant_get(parts, router, envelope_fn, qs)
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
    if parts == ["policy", "simulate"]:
        from .policy_knowledge import simulate_policy_change_v1
        return _j(200, simulate_policy_change_v1(body, _all_entries(router.registry, router.load_entries), router.gov_store, router.registry), envelope_fn)
    if parts == ["settings", "providers", "pull"]:
        try:
            job = _pull_mgr(router).start_pull(str(body.get("baseUrl") or router._providers.get("baseUrl") or "http://127.0.0.1:11434"), str(body.get("model") or ""))
            return _j(202, {"job": job, "pulls": _pull_mgr(router).list_pulls()}, envelope_fn)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)
    if parts == ["settings", "runtime", "action"]:
        from pathlib import Path
        repo_root = Path(__file__).resolve().parents[3]
        sdir = router.state_store.path.parent if (router.state_store and router.state_store.path) else None
        rt_cfg = normalize_runtime_config(body.get("config") if isinstance(body.get("config"), dict) else (router.state_store.load_runtime_config() if router.state_store else {}))
        code, res = execute_compose_action(repo_root, sdir, rt_cfg, router._providers, router.registry.paths(), str(body.get("action") or ""), service=body.get("service") or None, confirm=bool(body.get("confirm", False)))
        return _j(code, res, envelope_fn)
    if len(parts) == 4 and parts[0] == "settings" and parts[1] == "integrations" and parts[3] == "test":
        paths = router.registry.paths()
        res = router.integrations_store.test_integration(parts[2], paths[0] if paths else None, ollama_url=router._providers.get("baseUrl"))
        return _j(200, res, envelope_fn)
    if parts == ["mcp"]:
        if not router.integrations_store.get_config("mcp-server").get("enabled", True):
            return _j_raw(503, {"jsonrpc": "2.0", "id": body.get("id"), "error": {"code": -32000, "message": "MCP server endpoint is disabled in Settings -> Integrations."}})
        resp = McpServerAdapter(router).handle_jsonrpc(body)
        return _j_raw(200, resp if resp is not None else {"ok": True})
    if parts and parts[0] == "assistant":
        return handle_assistant_post(parts, body, router, envelope_fn)
    return None


def handle_platform_put(parts: List[str], body: Dict[str, Any], router: Any, envelope_fn: Callable[..., Dict[str, Any]]) -> Optional[ApiResponse]:
    """Handles PUT routes for `/settings/integrations/:id`."""
    if len(parts) == 3 and parts[0] == "findings" and parts[2] == "labels":
        return _handle_label_update(parts[1], body, router, envelope_fn)
    if len(parts) == 3 and parts[0] == "policy" and parts[1] == "disciplines":
        from .policy_knowledge import build_discipline_knowledge_v1
        det = build_discipline_knowledge_v1(parts[2], _all_entries(router.registry, router.load_entries), router.gov_store)
        return _j(200, det, envelope_fn) if det else _j(404, {"error": f"Unknown discipline: {parts[2]}"}, envelope_fn)
    if len(parts) == 3 and parts[0] == "policy" and parts[1] == "domains":
        from .policy_knowledge import build_domain_knowledge_v1
        det = build_domain_knowledge_v1(parts[2], _all_entries(router.registry, router.load_entries), router.gov_store)
        return _j(200, det, envelope_fn) if det else _j(404, {"error": f"Unknown domain: {parts[2]}"}, envelope_fn)
    if parts == ["settings", "runtime"]:
        raw = body.get("config") if isinstance(body.get("config"), dict) else body
        cfg = normalize_runtime_config(raw)
        if router.state_store:
            router.state_store.save_runtime_config(cfg)
        return _j(200, _runtime_snapshot(router, write_files=True), envelope_fn)
    if len(parts) == 3 and parts[0] == "settings" and parts[1] == "integrations":
        try:
            res = router.integrations_store.update_integration(parts[2], body.get("config") if isinstance(body.get("config"), dict) else body)
            router.integrations_store.emit_siem_event("integration.updated", severity="info", actor="portal", detail={"integrationId": parts[2]})
            return _j(200, res, envelope_fn)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)
    if parts and parts[0] == "assistant":
        return handle_assistant_put(parts, body, router, envelope_fn)
    return None


def handle_platform_delete(parts: List[str], router: Any, envelope_fn: Callable[..., Dict[str, Any]]) -> Optional[ApiResponse]:
    """Handles DELETE routes for `/assistant/*`."""
    return handle_assistant_delete(parts, router, envelope_fn)


__all__ = ["handle_platform_delete", "handle_platform_get", "handle_platform_post", "handle_platform_put"]
