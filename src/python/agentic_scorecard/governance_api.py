"""HTTP API v1 route handlers for `/api/v1/governance*`."""

from __future__ import annotations

import json
from typing import Any, Callable, Dict, List, Optional, Tuple

from .governance_store import GovernancePolicyStore

ApiResponse = Tuple[int, str, bytes]


def _j(code: int, payload: Dict[str, Any], envelope_fn: Callable[..., Dict[str, Any]]) -> ApiResponse:
    return code, "application/json; charset=utf-8", json.dumps(envelope_fn(payload, source="live"), indent=2).encode("utf-8")


def handle_governance_get(
    parts: List[str],
    qs: Dict[str, List[str]],
    gov_store: GovernancePolicyStore,
    registry: Any,
    envelope_fn: Callable[..., Dict[str, Any]],
) -> Optional[ApiResponse]:
    """Handles `GET /api/v1/governance*`, `/policy/presets`, and `/repos/:repo/config/{explain|export-yaml}`."""
    from .config_presets import explain_effective_config, export_repo_config_yaml_with_diff, list_governance_presets

    if parts == ["policy", "presets"]:
        return _j(200, {"presets": list_governance_presets()}, envelope_fn)
    if len(parts) == 4 and parts[0] == "repos" and parts[2] == "config" and parts[3] in ("explain", "export-yaml"):
        slug = parts[1]
        r_root = registry.get_path(slug)
        if r_root is None:
            return _j(404, {"error": f"Unknown repository: {slug}"}, envelope_fn)
        data = explain_effective_config(r_root, gov_store=gov_store, repo_slug=slug) if parts[3] == "explain" else export_repo_config_yaml_with_diff(r_root, gov_store=gov_store, repo_slug=slug)
        return _j(200, data, envelope_fn)
    if not parts or parts[0] != "governance":
        return None
    if len(parts) == 1:
        return _j(200, gov_store.snapshot(), envelope_fn)
    if parts == ["governance", "effective"]:
        slug = str((qs.get("repo") or [""])[0] or "").strip()
        if not slug:
            return _j(400, {"error": "Query parameter `repo` is required."}, envelope_fn)
        return _j(200, gov_store.resolve_effective_policy(slug, registry.get_path(slug)), envelope_fn)
    return _j(404, {"error": f"Unknown governance GET route: /api/v1/{'/'.join(parts)}"}, envelope_fn)


def handle_governance_post(
    parts: List[str],
    body: Dict[str, Any],
    gov_store: GovernancePolicyStore,
    envelope_fn: Callable[..., Dict[str, Any]],
) -> Optional[ApiResponse]:
    """Handles `POST /api/v1/governance/groups` and `POST /api/v1/governance/policies`."""
    if not parts or parts[0] != "governance":
        return None
    try:
        if parts == ["governance", "groups"]:
            return _j(201, {"group": gov_store.upsert_group(body)}, envelope_fn)
        if parts == ["governance", "policies"]:
            return _j(201, {"policy": gov_store.add_custom_policy(body)}, envelope_fn)
    except ValueError as exc:
        return _j(400, {"error": str(exc)}, envelope_fn)
    return _j(404, {"error": f"Unknown governance POST route: /api/v1/{'/'.join(parts)}"}, envelope_fn)


def handle_governance_put(
    parts: List[str],
    body: Dict[str, Any],
    gov_store: GovernancePolicyStore,
    registry: Any,
    envelope_fn: Callable[..., Dict[str, Any]],
) -> Optional[ApiResponse]:
    """Handles `PUT /api/v1/governance/{org|repos/:repo|policies/:id}`."""
    if not parts or parts[0] != "governance":
        return None
    try:
        if parts == ["governance", "org"]:
            return _j(200, {"org": gov_store.update_org(body)}, envelope_fn)
        if len(parts) == 3 and parts[1] == "repos":
            slug = parts[2]
            policy = gov_store.update_repo_policy(slug, body)
            eff = gov_store.resolve_effective_policy(slug, registry.get_path(slug))
            return _j(200, {"repoPolicy": policy, "effective": eff}, envelope_fn)
        if len(parts) == 3 and parts[1] == "policies":
            updated = gov_store.update_custom_policy(parts[2], body)
            return _j(200, {"policy": updated}, envelope_fn) if updated else _j(404, {"error": f"Unknown policy: {parts[2]}"}, envelope_fn)
    except ValueError as exc:
        return _j(400, {"error": str(exc)}, envelope_fn)
    return _j(404, {"error": f"Unknown governance PUT route: /api/v1/{'/'.join(parts)}"}, envelope_fn)


def handle_governance_delete(
    parts: List[str],
    gov_store: GovernancePolicyStore,
    envelope_fn: Callable[..., Dict[str, Any]],
) -> Optional[ApiResponse]:
    """Handles `DELETE /api/v1/governance/{groups/:id|policies/:id}`."""
    if not parts or parts[0] != "governance":
        return None
    if len(parts) == 3 and parts[1] == "groups":
        ok = gov_store.delete_group(parts[2])
        return _j(200 if ok else 404, {"removed": parts[2], "ok": ok}, envelope_fn)
    if len(parts) == 3 and parts[1] == "policies":
        ok = gov_store.delete_custom_policy(parts[2])
        return _j(200 if ok else 404, {"removed": parts[2], "ok": ok}, envelope_fn)
    return _j(404, {"error": f"Unknown governance DELETE route: /api/v1/{'/'.join(parts)}"}, envelope_fn)


__all__ = ["handle_governance_delete", "handle_governance_get", "handle_governance_post", "handle_governance_put"]
