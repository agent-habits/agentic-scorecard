"""AI Copilot Policy Co-Author: Validated Diff Proposals & Human-Approved Execution."""
from __future__ import annotations

from typing import Any, Dict, List

from .config_presets import GOVERNANCE_PRESETS
from .criterion_policy_view import merge_criterion_overrides
from .policy_knowledge import simulate_policy_change_v1

_VALID_SCOPES = ("org", "repo")
_VALID_ENF = ("observe-only", "advisory", "enforced")
_VALID_STRICT = ("enterprise-strict", "balanced", "lenient")
_ALLOWED_KEYS = {
    "scope", "scopeTarget", "preset", "enforcement", "minimumPassScore", "strictness",
    "disabledDisciplines", "enabledDisciplines", "disabledCriteria", "enabledCriteria",
    "criterionOverrides", "reasoning", "diffRows", "impactPreview",
}
_FIELD_LABELS = {
    "preset": "Posture preset",
    "enforcement": "Enforcement mode",
    "minimumPassScore": "Reference score",
    "strictness": "Scoring strictness",
    "disabledDisciplines": "Disabled disciplines",
    "enabledDisciplines": "Enabled disciplines",
    "disabledCriteria": "Disabled criteria",
    "enabledCriteria": "Enabled criteria",
    "criterionOverrides": "Criterion overrides",
}


def _str_list(val: Any, key: str) -> List[str]:
    if not isinstance(val, list):
        raise ValueError(f"`{key}` must be a list of IDs.")
    return sorted({str(x).strip() for x in val if str(x).strip()})


def validate_policy_diff_params(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Validates and normalizes a proposed `propose_policy_diff` payload strictly."""
    if not isinstance(raw, dict):
        raise ValueError("Policy diff params must be a JSON object.")
    unknown = set(raw.keys()) - _ALLOWED_KEYS
    if unknown:
        raise ValueError(f"Unsupported policy diff keys: {sorted(unknown)}")

    scope = str(raw.get("scope") or "org").strip().lower()
    if scope not in _VALID_SCOPES:
        raise ValueError(f"Invalid scope `{scope}`. Expected one of {_VALID_SCOPES}.")
    target = str(raw.get("scopeTarget") or "").strip()
    if scope == "repo" and not target:
        raise ValueError("`scopeTarget` is required when scope is `repo`.")

    out: Dict[str, Any] = {"scope": scope, "scopeTarget": target if scope == "repo" else ""}
    if "preset" in raw and raw["preset"] not in (None, ""):
        p_id = str(raw["preset"]).strip()
        if p_id not in GOVERNANCE_PRESETS:
            raise ValueError(f"Unknown preset `{p_id}`. Choose one of {sorted(GOVERNANCE_PRESETS.keys())}.")
        out["preset"] = p_id
    elif "preset" in raw:
        out["preset"] = None

    if "enforcement" in raw and raw["enforcement"] not in (None, ""):
        enf = str(raw["enforcement"]).strip().lower()
        if enf not in _VALID_ENF:
            raise ValueError(f"Invalid enforcement `{enf}`. Choose one of {_VALID_ENF}.")
        out["enforcement"] = enf

    if "minimumPassScore" in raw and raw["minimumPassScore"] not in (None, ""):
        try:
            score = round(float(raw["minimumPassScore"]), 2)
        except (TypeError, ValueError) as exc:
            raise ValueError("`minimumPassScore` must be a number.") from exc
        if score < 1.0 or score > 10.0:
            raise ValueError("`minimumPassScore` must be between 1.0 and 10.0.")
        out["minimumPassScore"] = score

    if "strictness" in raw and raw["strictness"] not in (None, ""):
        st = str(raw["strictness"]).strip()
        if st not in _VALID_STRICT:
            raise ValueError(f"Invalid strictness `{st}`. Choose one of {_VALID_STRICT}.")
        out["strictness"] = st

    for lk in ("disabledDisciplines", "enabledDisciplines", "disabledCriteria", "enabledCriteria"):
        if lk in raw and raw[lk] is not None:
            out[lk] = _str_list(raw[lk], lk)

    if "criterionOverrides" in raw and raw["criterionOverrides"] is not None:
        if not isinstance(raw["criterionOverrides"], dict):
            raise ValueError("`criterionOverrides` must be a mapping.")
        out["criterionOverrides"] = merge_criterion_overrides({}, raw["criterionOverrides"])

    if "reasoning" in raw and raw["reasoning"] is not None:
        out["reasoning"] = str(raw["reasoning"]).strip()[:400]
    return out


def _current_state_map(router: Any, scope: str, target: str) -> Dict[str, Any]:
    snap = router.gov_store.snapshot()
    if scope == "repo":
        r = dict((snap.get("repos") or {}).get(target) or {})
        org = snap.get("org") or {}
        dp = org.get("decisionPolicy") or {}
        return {
            "preset": r.get("preset") or org.get("preset"),
            "enforcement": dp.get("mode") or "observe-only",
            "minimumPassScore": r.get("minimumPassScore") if r.get("minimumPassScore") is not None else org.get("minimumPassScore", 6.5),
            "strictness": r.get("strictness") or org.get("strictness", "enterprise-strict"),
            "disabledDisciplines": list(r.get("disabledDisciplines") or []),
            "enabledDisciplines": list(r.get("enabledDisciplines") or []),
            "disabledCriteria": list(r.get("disabledCriteria") or []),
            "enabledCriteria": list(r.get("enabledCriteria") or []),
            "criterionOverrides": dict(r.get("criterionOverrides") or {}),
        }
    org = snap.get("org") or {}
    dp = org.get("decisionPolicy") or {}
    return {
        "preset": org.get("preset"),
        "enforcement": dp.get("mode") or "observe-only",
        "minimumPassScore": org.get("minimumPassScore", 6.5),
        "strictness": org.get("strictness", "enterprise-strict"),
        "disabledDisciplines": list(org.get("disabledDisciplines") or []),
        "disabledCriteria": list(org.get("disabledCriteria") or []),
        "criterionOverrides": dict(org.get("criterionOverrides") or {}),
    }


def enrich_policy_diff_proposal(router: Any, raw_params: Dict[str, Any]) -> Dict[str, Any]:
    """Attaches structured `diffRows` and read-only `impactPreview` to a policy diff proposal."""
    valid = validate_policy_diff_params(raw_params)
    cur = _current_state_map(router, valid["scope"], valid["scopeTarget"])
    diff_rows: List[Dict[str, Any]] = []
    for k in ("preset", "enforcement", "minimumPassScore", "strictness", "disabledDisciplines", "enabledDisciplines", "disabledCriteria", "enabledCriteria", "criterionOverrides"):
        if k in valid and cur.get(k) != valid[k]:
            diff_rows.append({"field": k, "label": _FIELD_LABELS.get(k, k), "before": cur.get(k), "after": valid[k]})
    entries = router.load_entries(router.registry.paths())
    ws_map = {w["path"]: w["name"] for w in router.registry.list_workspaces()}
    for e in entries:
        e["slug"] = ws_map.get(str(e["root"]).replace("\\", "/"), e["root"].name)
    sim = simulate_policy_change_v1(valid, entries, router.gov_store, router.registry)
    return {**valid, "diffRows": diff_rows, "impactPreview": sim["summary"]}


def apply_approved_policy_diff(router: Any, raw_params: Dict[str, Any], *, approved: bool = False) -> Dict[str, Any]:
    """Applies a validated policy diff ONLY when `approved is True` (Habit 4)."""
    if approved is not True:
        raise PermissionError("Explicit user approval is required before applying a proposed policy diff.")
    valid = validate_policy_diff_params(raw_params)
    patch = {k: v for k, v in valid.items() if k not in ("scope", "scopeTarget", "reasoning", "enforcement")}
    if valid["scope"] == "org":
        if "enforcement" in valid:
            enf = valid["enforcement"]
            patch["decisionPolicy"] = {"enabled": enf != "observe-only", "mode": enf, "blockBelowScore": float(valid.get("minimumPassScore") or router.gov_store.snapshot()["org"].get("minimumPassScore") or 6.5)}
        applied = router.gov_store.update_org(patch)
        summary = f"Applied approved policy diff to org ({applied.get('name')})."
    else:
        applied = router.gov_store.update_repo_policy(valid["scopeTarget"], patch)
        summary = f"Applied approved policy diff to repo {valid['scopeTarget']}."
    return {"ok": True, "action": "propose_policy_diff", "summary": summary, "applied": applied}


__all__ = ["apply_approved_policy_diff", "enrich_policy_diff_proposal", "validate_policy_diff_params"]
