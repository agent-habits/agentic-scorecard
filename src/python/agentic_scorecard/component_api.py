"""API v1 Sub-Router for Hierarchical Component Config, Policy & Scoped Views."""
from __future__ import annotations

import json
import urllib.parse
from typing import Any, Callable, Dict, List, Optional, Tuple

from .component_policy import (
    explain_component_config,
    export_component_config_yaml_with_diff,
    resolve_component_effective_policy,
)
from .component_tree import build_component_tree

ApiResponse = Tuple[int, str, bytes]


def _jresp(code: int, payload: Any) -> ApiResponse:
    return code, "application/json; charset=utf-8", json.dumps(payload, indent=2).encode("utf-8")


def _parse_comp_parts(parts: List[str]) -> Optional[Tuple[str, str, str]]:
    if len(parts) < 4 or parts[0] != "repos" or parts[2] != "components":
        return None
    slug = urllib.parse.unquote(parts[1])
    comp_id = urllib.parse.unquote(parts[3])
    action = parts[4] if len(parts) >= 5 else ""
    return slug, comp_id, action


def handle_component_get(parts: List[str], qs: Dict[str, List[str]], router: Any, envelope_fn: Callable[..., Dict[str, Any]]) -> Optional[ApiResponse]:
    parsed = _parse_comp_parts(parts)
    if parsed is None:
        return None
    slug, comp_id, action = parsed
    entry = router._entry_for(slug)
    if entry is None:
        return _jresp(404, envelope_fn({"error": f"Unknown repository: {slug}"}, source="live"))
    root = entry["root"]
    try:
        if action == "config":
            exp = explain_component_config(root, comp_id, gov_store=router.gov_store, repo_slug=slug)
            yd = export_component_config_yaml_with_diff(root, comp_id, gov_store=router.gov_store, repo_slug=slug)
            return _jresp(200, envelope_fn({**exp, "yamlExport": yd}, source="live"))
        if action == "policy":
            pol = resolve_component_effective_policy(root, comp_id, gov_store=router.gov_store, repo_slug=slug)
            return _jresp(200, envelope_fn(pol, source="live"))
        if action == "export":
            from .agent_report_exporter import export_repo_report
            canon_id = explain_component_config(root, comp_id, gov_store=router.gov_store, repo_slug=slug)["componentId"]
            fmt = (qs.get("format") or ["agent-md"])[0]
            dl = (qs.get("download") or ["0"])[0].lower() in ("1", "true", "yes")
            try:
                exp = export_repo_report(entry["dossier"], fmt=fmt, repo_root=root, component_id=canon_id)
            except ValueError as exc:
                return _jresp(400, envelope_fn({"error": str(exc)}, source="live"))
            if dl:
                return 200, exp["mimeType"], exp["content"].encode("utf-8")
            return _jresp(200, envelope_fn(exp, source="saved-run"))
        if action == "history":
            from .score_store import SQLiteScoreStore
            lim = int((qs.get("limit") or ["30"])[0])
            hist = SQLiteScoreStore(target_dir=root).get_component_history(comp_id, limit=lim)
            return _jresp(200, envelope_fn({"repo": slug, "componentId": comp_id, "history": hist}, source="saved-run"))
        if action in ("", "scorecard"):
            pol = resolve_component_effective_policy(root, comp_id, gov_store=router.gov_store, repo_slug=slug)
            tree_data = build_component_tree(root)
            node = tree_data["byId"].get(pol["componentId"]) or {}
            comp_audit = (entry.get("dossier") or {}).get("componentAudit") or {}
            comp_list = comp_audit.get("components") or []
            comp_rec = next((c for c in comp_list if c.get("id") == pol["componentId"] or c.get("path") == pol["componentPath"]), {})
            children = [c for c in comp_list if c.get("parentId") == pol["componentId"]]
            from .api_v1_views import _collect_all_findings
            all_f = _collect_all_findings([entry], include_resolved=False)
            cid, cpath = pol["componentId"], pol["componentPath"]
            direct_cnt = sum(1 for f in all_f if f.get("componentId") == cid or f.get("componentPath") == cpath)
            sub_cnt = sum(
                1 for f in all_f
                if f.get("componentId") == cid or f.get("componentPath") == cpath
                or cid in (f.get("componentAncestors") or [])
                or (cpath and str(f.get("componentPath") or "").startswith(f"{cpath}/"))
            )
            if action == "scorecard":
                return _jresp(200, envelope_fn({
                    "repo": slug, "componentId": cid, "componentPath": cpath,
                    "disciplines": comp_rec.get("disciplines") or [],
                    "ownScore": comp_rec.get("ownScore", comp_rec.get("score")),
                    "childrenRollupScore": comp_rec.get("childrenRollupScore"),
                    "effectiveScore": comp_rec.get("effectiveScore", comp_rec.get("score")),
                }, source="saved-run"))
            return _jresp(200, envelope_fn({
                "repo": slug, "node": node, "policy": pol,
                "score": comp_rec.get("score"), "ownScore": comp_rec.get("ownScore", comp_rec.get("score")),
                "childrenRollupScore": comp_rec.get("childrenRollupScore"),
                "effectiveScore": comp_rec.get("effectiveScore", comp_rec.get("score")),
                "rollupContribution": comp_rec.get("rollupContribution"),
                "status": comp_rec.get("status", "UNKNOWN"),
                "fileCount": comp_rec.get("fileCount", 0), "codeFileCount": comp_rec.get("codeFileCount", 0),
                "totalLines": comp_rec.get("totalLines", 0), "matchingTestsCount": comp_rec.get("matchingTestsCount", 0),
                "disciplines": comp_rec.get("disciplines") or [],
                "children": children, "ancestors": pol["ancestors"],
                "directFindingsCount": direct_cnt, "subtreeFindingsCount": sub_cnt,
            }, source="live"))
    except KeyError as exc:
        return _jresp(404, envelope_fn({"error": str(exc)}, source="live"))
    return None


def handle_component_put(parts: List[str], body: Dict[str, Any], router: Any, envelope_fn: Callable[..., Dict[str, Any]]) -> Optional[ApiResponse]:
    parsed = _parse_comp_parts(parts)
    if parsed is None or parsed[2] != "policy":
        return None
    slug, comp_id, _ = parsed
    entry = router._entry_for(slug)
    if entry is None:
        return _jresp(404, envelope_fn({"error": f"Unknown repository: {slug}"}, source="live"))
    try:
        # Resolve canonical component ID via tree lookup before persisting override
        exp = explain_component_config(entry["root"], comp_id, gov_store=router.gov_store, repo_slug=slug)
        router.gov_store.update_component_policy(slug, exp["componentId"], body or {})
        pol = resolve_component_effective_policy(entry["root"], exp["componentId"], gov_store=router.gov_store, repo_slug=slug)
        return _jresp(200, envelope_fn(pol, source="live"))
    except KeyError as exc:
        return _jresp(404, envelope_fn({"error": str(exc)}, source="live"))
    except ValueError as exc:
        return _jresp(400, envelope_fn({"error": str(exc)}, source="live"))


def handle_component_delete(parts: List[str], router: Any, envelope_fn: Callable[..., Dict[str, Any]]) -> Optional[ApiResponse]:
    parsed = _parse_comp_parts(parts)
    if parsed is None or parsed[2] != "policy":
        return None
    slug, comp_id, _ = parsed
    entry = router._entry_for(slug)
    if entry is None:
        return _jresp(404, envelope_fn({"error": f"Unknown repository: {slug}"}, source="live"))
    try:
        exp = explain_component_config(entry["root"], comp_id, gov_store=router.gov_store, repo_slug=slug)
        removed = router.gov_store.reset_component_policy(slug, exp["componentId"])
        pol = resolve_component_effective_policy(entry["root"], exp["componentId"], gov_store=router.gov_store, repo_slug=slug)
        return _jresp(200, envelope_fn({"reset": removed, "policy": pol}, source="live"))
    except KeyError as exc:
        return _jresp(404, envelope_fn({"error": str(exc)}, source="live"))
