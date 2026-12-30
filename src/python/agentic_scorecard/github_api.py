"""HTTP API v1 route handlers for `/api/v1/github/*` and `/api/v1/repos/:repo/{branches,github}`."""

from __future__ import annotations

import json
from typing import Any, Callable, Dict, List, Optional, Tuple

from .branch_scanner import list_repo_branches, scan_all_changed_branches, scan_branch_delta
from .github_integration import GitHubAuthRuntime, fetch_repo_github_ops
from .governance_store import GovernancePolicyStore

ApiResponse = Tuple[int, str, bytes]


def _j(code: int, payload: Dict[str, Any], envelope_fn: Callable[..., Dict[str, Any]]) -> ApiResponse:
    return code, "application/json; charset=utf-8", json.dumps(envelope_fn(payload, source="live"), indent=2).encode("utf-8")


def handle_github_branch_get(
    parts: List[str],
    qs: Dict[str, List[str]],
    registry: Any,
    gov_store: GovernancePolicyStore,
    gh_auth: GitHubAuthRuntime,
    envelope_fn: Callable[..., Dict[str, Any]],
) -> Optional[ApiResponse]:
    """Handles `GET /api/v1/github/status`, `/repos/:repo/github`, and `/repos/:repo/branches`."""
    if parts == ["github", "status"]:
        return _j(200, gh_auth.inspect_status(), envelope_fn)
    if len(parts) == 3 and parts[0] == "repos" and parts[2] in ("github", "branches"):
        slug = parts[1]
        r_root = registry.get_path(slug)
        if r_root is None:
            return _j(404, {"error": f"Unknown repository: {slug}"}, envelope_fn)
        if parts[2] == "github":
            return _j(200, fetch_repo_github_ops(r_root, gh_auth), envelope_fn)
        eff_pol = gov_store.resolve_effective_policy(slug, r_root)
        base_override = str((qs.get("base") or [""])[0] or "").strip() or eff_pol.get("defaultBaseBranch") or "main"
        return _j(200, list_repo_branches(r_root, default_base=base_override), envelope_fn)
    return None


def handle_github_branch_post(
    parts: List[str],
    body: Dict[str, Any],
    registry: Any,
    gov_store: GovernancePolicyStore,
    gh_auth: GitHubAuthRuntime,
    gates_map: Dict[str, Dict[str, Any]],
    envelope_fn: Callable[..., Dict[str, Any]],
) -> Optional[ApiResponse]:
    """Handles `POST /api/v1/github/auth` and `POST /api/v1/repos/:repo/branches/scan`."""
    if parts == ["github", "auth"]:
        action = str(body.get("action") or "").strip().lower()
        try:
            if action == "set_token":
                return _j(200, gh_auth.set_token(str(body.get("token") or "")), envelope_fn)
            if action == "clear_token":
                return _j(200, gh_auth.clear_token(), envelope_fn)
            if action == "set_client_id":
                return _j(200, gh_auth.set_oauth_client_id(str(body.get("clientId") or "")), envelope_fn)
            if action == "device_start":
                return _j(200, gh_auth.start_device_flow(client_id=body.get("clientId"), scope=str(body.get("scope") or "repo read:org")), envelope_fn)
            if action == "device_poll":
                return _j(200, gh_auth.poll_device_flow(str(body.get("deviceCode") or ""), client_id=body.get("clientId")), envelope_fn)
            return _j(400, {"error": f"Unsupported action: {action or '(empty)'}"}, envelope_fn)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)

    if len(parts) == 4 and parts[0] == "repos" and parts[2] == "branches" and parts[3] == "scan":
        slug = parts[1]
        r_root = registry.get_path(slug)
        if r_root is None:
            return _j(404, {"error": f"Unknown repository: {slug}"}, envelope_fn)
        eff_pol = gov_store.resolve_effective_policy(slug, r_root)
        base_branch = str(body.get("baseBranch") or eff_pol.get("defaultBaseBranch") or "main").strip()
        min_score = float(body["minScore"]) if body.get("minScore") is not None else float(eff_pol.get("minimumPassScore") or 6.5)
        profile = str(body.get("profile") or "comprehensive").strip()
        try:
            if body.get("allChanged"):
                batch = scan_all_changed_branches(r_root, base_branch=base_branch, profile=profile, min_score=min_score, policy_overlay=eff_pol)
                for res in batch.get("results") or []:
                    gates_map[res["gateId"]] = {**res, "repoName": slug}
                return _j(200, batch, envelope_fn)
            branch = str(body.get("branch") or "").strip()
            res = scan_branch_delta(r_root, branch, base_branch=base_branch, profile=profile, min_score=min_score, policy_overlay=eff_pol)
            res["repoName"] = slug
            gates_map[res["gateId"]] = res
            return _j(200, res, envelope_fn)
        except ValueError as exc:
            return _j(400, {"error": str(exc)}, envelope_fn)
        except RuntimeError as exc:
            return _j(500, {"error": str(exc)}, envelope_fn)

    return None


__all__ = ["handle_github_branch_get", "handle_github_branch_post"]
