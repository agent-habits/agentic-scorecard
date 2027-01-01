"""Per-criterion override normalization and rich Policy / Custom Policy detail payload builders.

Keeps `governance_store.py` and `api_v1.py` strictly <= 320 lines while providing:
  - Per-criterion override validation & merge (`weight`, `minRequiredScore`, `isGatekeeper`, `severity`, `notes`)
  - `build_policy_criterion_detail_v1` (definition, action space, org/group/repo config, usage & scoring, violations)
  - `build_custom_policy_detail_v1` (policy record, repo applicability, safe read-only `rulePattern` checks)
"""

from __future__ import annotations

import copy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .action_taxonomy import classify_action_space
from .criterion_params import explain_scoring_defaults, merge_override_dicts, normalize_param_overrides, resolve_effective_parameters
from .finding_state import load_finding_states
from .findings import normalize_repo_findings
from .rubric_store import RubricStore

_VALID_SEVERITIES = ("critical", "high", "medium", "low")
_SEV_RANK = {"critical": 4, "high": 3, "medium": 2, "low": 1}


def normalize_criterion_override(raw: Any) -> Dict[str, Any]:
    """Validates and normalizes a single criterion override dictionary."""
    if not isinstance(raw, dict):
        return {}
    out: Dict[str, Any] = {}
    if raw.get("weight") not in (None, ""):
        try:
            out["weight"] = round(max(0.1, min(5.0, float(raw["weight"]))), 2)
        except (TypeError, ValueError):
            pass
    if raw.get("minRequiredScore") not in (None, ""):
        try:
            out["minRequiredScore"] = round(max(1.0, min(10.0, float(raw["minRequiredScore"]))), 2)
        except (TypeError, ValueError):
            pass
    if raw.get("isGatekeeper") is not None and raw.get("isGatekeeper") != "":
        out["isGatekeeper"] = bool(raw["isGatekeeper"])
    if raw.get("severity") not in (None, ""):
        sev = str(raw["severity"]).strip().lower()
        if sev in _VALID_SEVERITIES:
            out["severity"] = sev
    if raw.get("notes") is not None:
        note = str(raw["notes"]).strip()[:300]
        if note:
            out["notes"] = note
    if isinstance(raw.get("parameters"), dict):
        p_norm = normalize_param_overrides(raw["parameters"], str(raw.get("_criterionId") or ""))
        if p_norm:
            out["parameters"] = p_norm
    return out


def merge_criterion_overrides(existing: Optional[Dict[str, Any]], patch: Any) -> Dict[str, Dict[str, Any]]:
    """Merges `patch` into `existing`; passing `None` or `{}` for a criterionId resets it."""
    merged = {str(k): copy.deepcopy(v) for k, v in (existing or {}).items() if isinstance(v, dict)}
    if not isinstance(patch, dict):
        return merged
    for raw_cid, raw_val in patch.items():
        cid = str(raw_cid or "").strip()
        if not cid:
            continue
        if raw_val is None or raw_val == {}:
            merged.pop(cid, None); continue
        norm = normalize_criterion_override({**raw_val, "_criterionId": cid} if isinstance(raw_val, dict) else raw_val)
        if not norm: merged.pop(cid, None)
        else: merged[cid] = merge_override_dicts(merged.get(cid) or {}, norm)
    return merged


def _find_criterion_definition(criterion_id: str) -> Optional[Dict[str, Any]]:
    store = RubricStore(Path(__file__).resolve().parents[3])
    for d_meta in store.registry().get("disciplines") or []:
        loaded = store.load_discipline(d_meta["id"], tier="full-catalog")
        disc_title = str(loaded.get("title") or d_meta.get("title") or d_meta["id"])
        for dom in loaded.get("domains") or []:
            for cat in dom.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    if cr.get("id") == criterion_id:
                        return {"disciplineId": d_meta["id"], "disciplineTitle": disc_title, "domainId": str(dom.get("id") or ""), "domainTitle": str(dom.get("title") or dom.get("id") or ""), "categoryId": str(cat.get("id") or ""), "definition": cr}
    return None


def _find_scored_criterion(dossier: Dict[str, Any], criterion_id: str) -> Optional[Dict[str, Any]]:
    for disc in (dossier.get("comprehensiveReport") or {}).get("disciplines") or []:
        for dom in disc.get("domains") or []:
            for cat in dom.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    if cr.get("id") == criterion_id:
                        return cr
    return None


def _repo_last_scanned(entry: Dict[str, Any]) -> Optional[str]:
    jf = Path(entry["reportsDir"]) / f"{entry['root'].name}-feedback-report.json"
    if not jf.is_file():
        return None
    try:
        return datetime.fromtimestamp(jf.stat().st_mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except OSError:
        return None


def _extract_top_detractor(cr: Optional[Dict[str, Any]]) -> str:
    if not cr:
        return ""
    dets = cr.get("detractors") or []
    if not dets:
        return ""
    first = dets[0]
    return str(first.get("issue") if isinstance(first, dict) else first).strip()


def _bucket_histogram(scores: List[float]) -> List[Dict[str, Any]]:
    bands = [("< 5.0", 0.0, 5.0), ("5.0–6.49", 5.0, 6.5), ("6.5–7.99", 6.5, 8.0), ("8.0–10.0", 8.0, 10.01)]
    return [{"band": label, "count": sum(1 for s in scores if lo <= s < hi)} for label, lo, hi in bands]


def _effective_cfg_for_repo(defaults: Dict[str, Any], ov: Dict[str, Any]) -> Tuple[float, float, bool, Optional[str]]:
    w = float(ov["weight"]) if "weight" in ov else float(defaults["weight"])
    mn = float(ov["minRequiredScore"]) if "minRequiredScore" in ov else float(defaults["minRequiredScore"])
    gk = bool(ov["isGatekeeper"]) if "isGatekeeper" in ov else bool(defaults["isGatekeeper"])
    sev = str(ov["severity"]) if "severity" in ov else None
    return w, mn, gk, sev


def build_policy_criterion_detail_v1(
    criterion_id: str, entries: List[Dict[str, Any]], gov_store: Any, registry: Any, *, repo_filter: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    """Builds rich `GET /api/v1/policy/criteria/:id` payload with configs, usage, scoring & violations."""
    found = _find_criterion_definition(criterion_id)
    if found is None:
        return None
    defn = found["definition"]
    disc_id = found["disciplineId"]
    action_space = classify_action_space({"type": "criterion_gap", "criterionId": criterion_id, "disciplineId": disc_id})
    defaults = {"weight": float(defn.get("weight") or 1.0), "minRequiredScore": float(defn.get("minRequiredScore") or 6.5), "isGatekeeper": bool(defn.get("isGatekeeper", False)), "evidenceSource": str(defn.get("evidenceSource") or "internal-repo"), "tiers": list(defn.get("tiers") or [])}
    snap = gov_store.snapshot() if gov_store else {"org": {}, "groups": {}, "repos": {}}
    org_s = snap.get("org") or {}
    org_disabled = disc_id in (org_s.get("disabledDisciplines") or []) or criterion_id in (org_s.get("disabledCriteria") or [])
    org_ov = dict((org_s.get("criterionOverrides") or {}).get(criterion_id) or {})
    groups_cfg = [
        {"id": gid, "name": grp.get("name") or gid, "repoCount": len(grp.get("repos") or []), "enabled": not (disc_id in (grp.get("disabledDisciplines") or []) or criterion_id in (grp.get("disabledCriteria") or [])), "override": dict((grp.get("criterionOverrides") or {}).get(criterion_id) or {})}
        for gid, grp in sorted((snap.get("groups") or {}).items())
    ]

    repos_cfg: Dict[str, Dict[str, Any]] = {}
    usage_rows: List[Dict[str, Any]] = []
    violations: List[Dict[str, Any]] = []
    scored_vals: List[float] = []
    repos_enabled = repos_disabled = repos_passing = repos_failing = open_viol_total = 0

    for entry in entries:
        slug = str(entry.get("slug") or entry["dossier"].get("repoName") or entry["root"].name)
        eff = gov_store.resolve_effective_policy(slug, entry["root"]) if gov_store else {"disciplineSources": {}, "criterionSources": {}, "repoEnabledDisciplines": [], "repoEnabledCriteria": [], "criterionOverrides": {}, "minimumPassScore": defaults["minRequiredScore"]}
        c_src = (eff.get("criterionSources") or {}).get(criterion_id)
        d_src = (eff.get("disciplineSources") or {}).get(disc_id)
        dis_src = c_src or d_src
        enabled = dis_src is None
        if enabled:
            repos_enabled += 1
        else:
            repos_disabled += 1
        raw_repo_ov = dict(((snap.get("repos") or {}).get(slug) or {}).get("criterionOverrides") or {}).get(criterion_id) or {}
        eff_ov = dict((eff.get("criterionOverrides") or {}).get(criterion_id) or {})
        eff_w, eff_min, eff_gk, eff_sev = _effective_cfg_for_repo(defaults, eff_ov)
        if enabled:
            source = "re-enabled (repo)" if (criterion_id in (eff.get("repoEnabledCriteria") or []) or disc_id in (eff.get("repoEnabledDisciplines") or [])) else ("override (repo)" if raw_repo_ov else ("override (inherited)" if eff_ov else "inherited"))
        else:
            source = f"disabled ({dis_src})"
        eff_params_map = {p["key"]: {"value": p["effectiveValue"], "source": p["source"]} for p in resolve_effective_parameters(defn, org_ov, [(g["id"], g["override"]) for g in groups_cfg if slug in ((snap.get("groups") or {}).get(g["id"], {}).get("repos") or [])], raw_repo_ov)}
        repos_cfg[slug] = {"enabled": enabled, "source": source, "override": raw_repo_ov, "effectiveWeight": eff_w, "effectiveMinRequiredScore": eff_min, "effectiveIsGatekeeper": eff_gk, "effectiveSeverity": eff_sev, "effectiveParameters": eff_params_map}

        fnds = normalize_repo_findings(slug, entry["dossier"], state_map=load_finding_states(entry["root"]), repo_root=entry["root"], include_resolved=True, persist_lifecycle=False)
        matched_fnds = [f for f in fnds if (f.get("criterionId") or str(f.get("ruleId") or "").split(" (", 1)[0].strip()) == criterion_id]
        open_cnt = sum(1 for f in matched_fnds if f.get("status") == "open")
        open_viol_total += open_cnt
        cr_hit = _find_scored_criterion(entry["dossier"], criterion_id)
        sc = round(float(cr_hit["score"]), 2) if (cr_hit and cr_hit.get("score") is not None) else None
        if sc is not None:
            scored_vals.append(sc)
        if not enabled:
            r_status = "disabled"
        elif sc is None:
            r_status = "not_in_scope"
        elif sc >= eff_min:
            r_status = "passing"
            repos_passing += 1
        else:
            r_status = "below_threshold"
            repos_failing += 1
        usage_rows.append({
            "repo": slug, "enabled": enabled, "source": source, "status": r_status,
            "score": sc, "effectiveWeight": eff_w, "effectiveMinRequiredScore": eff_min,
            "effectiveIsGatekeeper": eff_gk, "effectiveSeverity": eff_sev,
            "deltaToThreshold": round(sc - eff_min, 2) if sc is not None else None,
            "openViolations": open_cnt, "evidenceCount": len((cr_hit or {}).get("evidence") or []),
            "detractorsCount": len((cr_hit or {}).get("detractors") or []),
            "topDetractor": _extract_top_detractor(cr_hit), "lastScannedAt": _repo_last_scanned(entry),
        })
        if not repo_filter or repo_filter == slug:
            for f in matched_fnds:
                ps = f.get("plainSummary") or {}
                violations.append({
                    "id": f.get("id", ""), "repo": slug, "type": f.get("type", ""), "severity": f.get("severity", "medium"),
                    "status": f.get("status", "open"), "title": f.get("title", ""),
                    "whatWeFound": ps.get("whatWeFound") or f.get("title", ""),
                    "whatToDo": ps.get("whatToDo") or f.get("remediation", ""),
                    "score": f.get("score"), "targetScore": f.get("targetScore"), "scoreDelta": f.get("scoreDelta", 0.0),
                    "estimatedGain": f.get("estimatedGain", 0.0), "roiScore": f.get("roiScore", 0.0),
                    "effortTier": f.get("effortTier", "moderate"), "effortLabel": f.get("effortLabel", "Moderate fix"),
                    "valueBand": f.get("valueBand", "medium"), "valueLabel": f.get("valueLabel", "Medium value"),
                    "component": f.get("component", "(repo-wide)"), "path": f.get("file") or f.get("path") or "",
                    "labels": list(f.get("labels") or []),
                    "actionGroupTitle": f.get("actionGroupTitle", ""), "actionSubTitle": f.get("actionSubTitle", ""),
                })

    violations.sort(key=lambda v: (0 if v["status"] == "open" else 1, -_SEV_RANK.get(v["severity"], 0), -float(v.get("roiScore") or 0.0), v["id"]))
    usage_rows.sort(key=lambda r: (0 if r["status"] == "below_threshold" else 1 if r["status"] == "passing" else 2, r["score"] if r["score"] is not None else 99.0, r["repo"]))
    summary = {
        "reposTotal": len(entries), "reposEnabled": repos_enabled, "reposDisabled": repos_disabled,
        "reposEvaluated": len(scored_vals), "reposPassing": repos_passing, "reposFailing": repos_failing,
        "avgScore": round(sum(scored_vals) / len(scored_vals), 2) if scored_vals else None,
        "minScore": round(min(scored_vals), 2) if scored_vals else None,
        "maxScore": round(max(scored_vals), 2) if scored_vals else None,
        "openViolationsTotal": open_viol_total, "histogram": _bucket_histogram(scored_vals),
    }
    org_params = resolve_effective_parameters(defn, org_ov, [], {})
    sc_rat = defn.get("scoringRationale") or explain_scoring_defaults(defn)
    return {
        "criterionId": criterion_id, "disciplineId": disc_id, "disciplineTitle": found["disciplineTitle"],
        "domainId": found["domainId"], "domainTitle": found["domainTitle"], "categoryId": found["categoryId"],
        "definition": defn, "actionSpace": action_space,
        "policyConfig": {"defaults": defaults, "parameters": org_params, "scoringRationale": sc_rat, "org": {"enabled": not org_disabled, "override": org_ov}, "groups": groups_cfg, "repos": repos_cfg},
        "usageByRepo": usage_rows, "scoringSummary": summary, "violations": violations,
    }


def _check_pattern_in_repo(root: Path, pattern: str) -> Tuple[str, List[str]]:
    pat = str(pattern or "").strip().replace("\\", "/")
    if not pat:
        return "advisory", []
    if any(ch in pat for ch in "*?["):
        matches: List[str] = []
        for hit in root.glob(pat):
            if hit.exists():
                matches.append(str(hit.relative_to(root)).replace("\\", "/"))
            if len(matches) >= 25:
                break
        return ("pass", matches[:5]) if matches else ("violation", [])
    target = root / pat
    if target.exists():
        return "pass", [pat]
    return "violation", []


def _find_custom_policy(snap: Dict[str, Any], policy_id: str) -> Optional[Dict[str, Any]]:
    lists = [(snap.get("org") or {}).get("customPolicies") or []]
    lists.extend(g.get("customPolicies") or [] for g in (snap.get("groups") or {}).values())
    lists.extend(r.get("customPolicies") or [] for r in (snap.get("repos") or {}).values())
    return next((dict(p) for pl in lists for p in pl if p.get("id") == policy_id), None)


def build_custom_policy_detail_v1(
    policy_id: str, entries: List[Dict[str, Any]], gov_store: Any, registry: Any,
) -> Optional[Dict[str, Any]]:
    """Builds `GET /api/v1/policy/custom/:id` with repo applicability & safe `rulePattern` checks."""
    snap = gov_store.snapshot() if gov_store else {"org": {}, "groups": {}, "repos": {}}
    pol_hit = _find_custom_policy(snap, policy_id)
    if pol_hit is None: return None
    scope, target, pat = str(pol_hit.get("scope") or "org"), str(pol_hit.get("scopeTarget") or ""), str(pol_hit.get("rulePattern") or "").strip()
    groups = snap.get("groups") or {}
    grp_members = set((groups.get(target) or {}).get("repos") or []) if scope == "group" else set()
    rows: List[Dict[str, Any]] = []
    applicable_cnt = enabled_cnt = pass_cnt = viol_cnt = 0
    for entry in entries:
        slug = str(entry.get("slug") or entry["dossier"].get("repoName") or entry["root"].name)
        applies = True if scope == "org" else (slug in grp_members if scope == "group" else slug == target)
        dis_list = ((snap.get("repos") or {}).get(slug) or {}).get("disabledCustomPolicies") or []
        dis_by_repo = policy_id in dis_list
        eff_on = applies and bool(pol_hit.get("enabled", True)) and not dis_by_repo
        if applies:
            applicable_cnt += 1
        if eff_on:
            enabled_cnt += 1
            check_status, matched = _check_pattern_in_repo(entry["root"], pat)
            if check_status == "pass":
                pass_cnt += 1
            elif check_status == "violation":
                viol_cnt += 1
        else:
            check_status, matched = "not_applicable", []
        rows.append({"repo": slug, "applicable": applies, "disabledByRepo": dis_by_repo, "effectiveEnabled": eff_on, "checkStatus": check_status, "matchedFiles": matched})
    return {
        "policy": pol_hit,
        "summary": {"reposTotal": len(entries), "reposApplicable": applicable_cnt, "reposEnabled": enabled_cnt, "reposPassing": pass_cnt, "reposViolating": viol_cnt},
        "usageByRepo": rows,
    }


__all__ = [
    "build_custom_policy_detail_v1", "build_policy_criterion_detail_v1",
    "merge_criterion_overrides", "normalize_criterion_override",
]
