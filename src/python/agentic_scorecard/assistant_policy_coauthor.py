"""AI Copilot Policy Co-Author: Validated Diff Proposals & Human-Approved Execution."""
from __future__ import annotations

from typing import Any, Dict, List

from .component_policy import resolve_component_effective_policy
from .component_tree import VALID_MATURITIES, VALID_ROLLUP_MODES
from .config_presets import GOVERNANCE_PRESETS
from .criterion_policy_view import merge_criterion_overrides
from .policy_knowledge import simulate_policy_change_v1

_VALID_SCOPES = ("org", "repo", "component")
_VALID_ENF = ("observe-only", "advisory", "enforced")
_VALID_STRICT = ("enterprise-strict", "balanced", "lenient")
_ALLOWED_KEYS = {
    "scope", "scopeTarget", "componentId", "preset", "enforcement", "minimumPassScore", "strictness",
    "weight", "rollupMode", "allowScoreDip", "maturity", "standards",
    "disabledDisciplines", "enabledDisciplines", "disabledCriteria", "enabledCriteria",
    "criterionOverrides", "reasoning", "diffRows", "impactPreview",
}
_DIFF_FIELDS = (
    "preset", "enforcement", "minimumPassScore", "strictness", "weight", "rollupMode",
    "allowScoreDip", "maturity", "standards", "disabledDisciplines", "enabledDisciplines",
    "disabledCriteria", "enabledCriteria", "criterionOverrides",
)
_FIELD_LABELS = {
    "preset": "Posture preset",
    "enforcement": "Enforcement mode",
    "minimumPassScore": "Reference score",
    "strictness": "Scoring strictness",
    "weight": "Rollup weight",
    "rollupMode": "Rollup mode",
    "allowScoreDip": "Allow score dip",
    "maturity": "Maturity stage",
    "standards": "File size standards",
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
    comp_id = str(raw.get("componentId") or "").strip()
    if scope == "component" and "::" in target and not comp_id:
        target, comp_id = [p.strip() for p in target.split("::", 1)]
    if scope == "repo" and not target:
        raise ValueError("`scopeTarget` is required when scope is `repo`.")
    if scope == "component" and (not target or not comp_id):
        raise ValueError("Both repo `scopeTarget` and `componentId` (or `<repo>::<compId>`) are required when scope is `component`.")

    out: Dict[str, Any] = {"scope": scope, "scopeTarget": target if scope in ("repo", "component") else ""}
    if scope == "component":
        out["componentId"] = comp_id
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

    if "weight" in raw and raw["weight"] not in (None, ""):
        if isinstance(raw["weight"], bool):
            raise ValueError("`weight` must be a number between 0.0 and 100.0.")
        try:
            w = round(float(raw["weight"]), 2)
        except (TypeError, ValueError) as exc:
            raise ValueError("`weight` must be a number between 0.0 and 100.0.") from exc
        if w < 0.0 or w > 100.0:
            raise ValueError("`weight` must be between 0.0 and 100.0.")
        out["weight"] = w

    if "rollupMode" in raw and raw["rollupMode"] not in (None, ""):
        rm = str(raw["rollupMode"]).strip().lower()
        if rm not in VALID_ROLLUP_MODES:
            raise ValueError(f"Invalid rollupMode `{rm}`. Choose one of {VALID_ROLLUP_MODES}.")
        out["rollupMode"] = rm

    if "allowScoreDip" in raw and raw["allowScoreDip"] is not None:
        if not isinstance(raw["allowScoreDip"], bool):
            raise ValueError("`allowScoreDip` must be a boolean.")
        out["allowScoreDip"] = raw["allowScoreDip"]

    if "maturity" in raw and raw["maturity"] not in (None, ""):
        mat = str(raw["maturity"]).strip().lower()
        if mat not in VALID_MATURITIES:
            raise ValueError(f"Invalid maturity `{mat}`. Choose one of {VALID_MATURITIES}.")
        out["maturity"] = mat

    if "standards" in raw and raw["standards"] is not None:
        if not isinstance(raw["standards"], dict):
            raise ValueError("`standards` must be a mapping.")
        std_out: Dict[str, Any] = {}
        for sk in ("idealFileLines", "hardCeilingLines"):
            if sk in raw["standards"] and raw["standards"][sk] not in (None, ""):
                if isinstance(raw["standards"][sk], bool):
                    raise ValueError(f"`standards.{sk}` must be a positive integer.")
                try:
                    sv = int(raw["standards"][sk])
                except (TypeError, ValueError) as exc:
                    raise ValueError(f"`standards.{sk}` must be a positive integer.") from exc
                if sv <= 0:
                    raise ValueError(f"`standards.{sk}` must be > 0.")
                std_out[sk] = sv
        if "idealFileLines" in std_out and "hardCeilingLines" in std_out and std_out["hardCeilingLines"] < std_out["idealFileLines"]:
            raise ValueError("`standards.hardCeilingLines` must be >= `standards.idealFileLines`.")
        out["standards"] = std_out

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


def _current_state_map(router: Any, scope: str, target: str, component_id: str = "") -> Dict[str, Any]:
    snap = router.gov_store.snapshot()
    org = snap.get("org") or {}
    dp = org.get("decisionPolicy") or {}
    if scope == "component":
        entry = getattr(router, "_entry_for", lambda _s: None)(target)
        pol: Dict[str, Any] = {}
        if entry is not None:
            try:
                pol = resolve_component_effective_policy(entry["root"], component_id, gov_store=router.gov_store, repo_slug=target)
            except KeyError:
                pol = {}
        if not pol:
            pol = dict(router.gov_store.get_component_policy(target, component_id) or {})
        return {
            "preset": pol.get("preset") or org.get("preset"),
            "enforcement": dp.get("mode") or "observe-only",
            "minimumPassScore": pol.get("minimumPassScore") if pol.get("minimumPassScore") is not None else org.get("minimumPassScore", 6.5),
            "strictness": pol.get("strictness") or org.get("strictness", "enterprise-strict"),
            "weight": pol.get("weight", 1.0),
            "rollupMode": pol.get("rollupMode") or "weighted",
            "allowScoreDip": bool(pol.get("allowScoreDip", False)),
            "maturity": pol.get("maturity") or "unclassified",
            "standards": dict(pol.get("standards") or {}),
            "disabledDisciplines": list(pol.get("disabledDisciplines") or []),
            "enabledDisciplines": list(pol.get("enabledDisciplines") or []),
            "disabledCriteria": list(pol.get("disabledCriteria") or []),
            "enabledCriteria": list(pol.get("enabledCriteria") or []),
            "criterionOverrides": dict(pol.get("criterionOverrides") or {}),
        }
    if scope == "repo":
        r = dict((snap.get("repos") or {}).get(target) or {})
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
    cur = _current_state_map(router, valid["scope"], valid["scopeTarget"], valid.get("componentId", ""))
    diff_rows: List[Dict[str, Any]] = []
    for k in _DIFF_FIELDS:
        if k in valid and cur.get(k) != valid[k]:
            diff_rows.append({"field": k, "label": _FIELD_LABELS.get(k, k), "before": cur.get(k), "after": valid[k]})
    entries = router.load_entries(router.registry.paths())
    ws_map = {w["path"]: w["name"] for w in router.registry.list_workspaces()}
    for e in entries:
        e["slug"] = ws_map.get(str(e["root"]).replace("\\", "/"), e["root"].name)
    sim_input = {**valid, "scope": "repo"} if valid["scope"] == "component" else valid
    sim = simulate_policy_change_v1(sim_input, entries, router.gov_store, router.registry)
    return {**valid, "diffRows": diff_rows, "impactPreview": sim["summary"]}


def apply_approved_policy_diff(router: Any, raw_params: Dict[str, Any], *, approved: bool = False) -> Dict[str, Any]:
    """Applies a validated policy diff ONLY when `approved is True` (Habit 4)."""
    if approved is not True:
        raise PermissionError("Explicit user approval is required before applying a proposed policy diff.")
    valid = validate_policy_diff_params(raw_params)
    patch = {k: v for k, v in valid.items() if k not in ("scope", "scopeTarget", "componentId", "reasoning", "enforcement")}
    if valid["scope"] == "org":
        if "enforcement" in valid:
            enf = valid["enforcement"]
            patch["decisionPolicy"] = {"enabled": enf != "observe-only", "mode": enf, "blockBelowScore": float(valid.get("minimumPassScore") or router.gov_store.snapshot()["org"].get("minimumPassScore") or 6.5)}
        applied = router.gov_store.update_org(patch)
        summary = f"Applied approved policy diff to org ({applied.get('name')})."
    elif valid["scope"] == "component":
        applied = router.gov_store.update_component_policy(valid["scopeTarget"], valid["componentId"], patch)
        summary = f"Applied approved policy diff to component {valid['scopeTarget']}::{valid['componentId']}."
    else:
        applied = router.gov_store.update_repo_policy(valid["scopeTarget"], patch)
        summary = f"Applied approved policy diff to repo {valid['scopeTarget']}."
    return {"ok": True, "action": "propose_policy_diff", "summary": summary, "applied": applied}


__all__ = ["apply_approved_policy_diff", "enrich_policy_diff_proposal", "validate_policy_diff_params"]
