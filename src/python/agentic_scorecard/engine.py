"""
Native Pure-Python 4-Level Hierarchical Rollup, Gatekeeper, Adversarial Auditor,
SDLC Risk-Weighted Prioritizer & 5-Gear Adaptive Sliding Scale Engine.

Primary Language Implementation: 100% pure Python 3.9+ standard library.
"""

from __future__ import annotations

import copy
import re
from typing import Any, Dict, List, Optional, Tuple

VERIFIABLE_EVIDENCE_REGEX = re.compile(
    r"(\d+|\.py|\.mjs|\.js|\.ts|\.json|\.md|\.html|\.yml|\.toml|package\.json|pyproject\.toml|python/|src/|docs/|tests/|rubrics/|reports/|bin/|>=|<=|===)",
    re.IGNORECASE,
)

RISK_CATEGORY_WEIGHTS = {
    "security": 2.0,
    "reliability": 1.6,
    "architecture": 1.4,
    "testing": 1.4,
    "product": 1.2,
    "ux": 1.2,
    "efficiency": 1.1,
    "polish": 1.0,
}

SDLC_STAGE_MULTIPLIERS = {
    "inception": {"architecture": 1.5, "product": 1.4, "security": 1.3, "testing": 1.2, "reliability": 1.1, "ux": 1.1, "efficiency": 0.9, "polish": 0.8},
    "development": {"architecture": 1.4, "testing": 1.4, "product": 1.3, "ux": 1.25, "security": 1.3, "reliability": 1.2, "efficiency": 1.0, "polish": 1.0},
    "hardening": {"security": 1.8, "reliability": 1.6, "testing": 1.5, "efficiency": 1.3, "ux": 1.2, "architecture": 1.2, "product": 1.1, "polish": 1.1},
    "production": {"security": 2.0, "reliability": 1.8, "efficiency": 1.5, "testing": 1.4, "ux": 1.3, "product": 1.2, "architecture": 1.2, "polish": 1.1},
    "evolution": {"architecture": 1.4, "efficiency": 1.4, "product": 1.3, "security": 1.5, "reliability": 1.4, "testing": 1.3, "ux": 1.3, "polish": 1.2},
}

SLIDING_SCALE_GEARS = {
    "gear-1-instant-static-lite": {"gear": 1, "id": "gear-1-instant-static-lite", "label": "Gear 1: Fast & Lite Static-Only (Zero LLM)", "profile": "lite", "useStaticAnalyzers": True, "useLlmEndpoints": False},
    "gear-2-standard-static": {"gear": 2, "id": "gear-2-standard-static", "label": "Gear 2: Balanced Standard Static-Only (Zero LLM)", "profile": "standard", "useStaticAnalyzers": True, "useLlmEndpoints": False},
    "gear-3-comprehensive-static": {"gear": 3, "id": "gear-3-comprehensive-static", "label": "Gear 3: Comprehensive Static & Provenance Audit (Zero LLM)", "profile": "comprehensive", "useStaticAnalyzers": True, "useLlmEndpoints": False},
    "gear-4-hybrid-scripted-standard": {"gear": 4, "id": "gear-4-hybrid-scripted-standard", "label": "Gear 4: Hybrid Static Analyzers + Scoped Scripted LLM Endpoints", "profile": "standard", "useStaticAnalyzers": True, "useLlmEndpoints": True},
    "gear-5-heavy-comprehensive-governed": {"gear": 5, "id": "gear-5-heavy-comprehensive-governed", "label": "Gear 5: Full Comprehensive Static + Multi-Chair Scripted LLM + Adversarial Prosecutor", "profile": "comprehensive", "useStaticAnalyzers": True, "useLlmEndpoints": True},
}


def _round2(val: float) -> float:
    return round(float(val) + 1e-12, 2)


def _clamp_score(val: float) -> float:
    return _round2(min(10.0, max(1.0, float(val))))


def classify_tier(score: float) -> Tuple[str, str, str]:
    if score >= 9.0:
        return ("S", "S-Tier (Exemplar)", "PASS (Auto-Merge Eligible)")
    if score >= 8.0:
        return ("A", "A-Tier (Production Grade)", "PASS (Auto-Merge Eligible)")
    if score >= 7.0:
        return ("B", "B-Tier (Release Candidate)", "PASS WITH ADVISORY")
    if score >= 5.5:
        return ("C", "C-Tier (MSP / Technical Debt)", "HOLD (Requires Remediation Plan)")
    return ("D", "D-Tier (Deficient / Broken)", "BLOCKED (Escalated to Human)")


def resolve_sliding_scale_gear(profile: str = "comprehensive", no_llm: bool = False, has_llm_endpoints: bool = False) -> Dict[str, Any]:
    use_llm = bool(has_llm_endpoints) and not bool(no_llm)
    if profile == "lite":
        return SLIDING_SCALE_GEARS["gear-1-instant-static-lite"]
    if profile == "standard":
        return SLIDING_SCALE_GEARS["gear-4-hybrid-scripted-standard" if use_llm else "gear-2-standard-static"]
    return SLIDING_SCALE_GEARS["gear-5-heavy-comprehensive-governed" if use_llm else "gear-3-comprehensive-static"]


def filter_rubric_by_scope_and_depth(
    base_pack: Dict[str, Any],
    depth: str = "comprehensive",
    disciplines: Optional[List[str]] = None,
    domains: Optional[List[str]] = None,
) -> Dict[str, Any]:
    pack = copy.deepcopy(base_pack)
    sel_disc = set(disciplines) if disciplines else None
    sel_dom = set(domains) if domains else None

    filtered_discs: List[Dict[str, Any]] = []
    for disc in pack.get("disciplines", []):
        if sel_disc and disc["id"] not in sel_disc:
            continue
        has_tiers = isinstance(disc.get("tiers"), list)
        if has_tiers and depth in ("lite", "standard", "comprehensive") and depth not in disc["tiers"]:
            continue
        doms = [d for d in disc.get("domains", []) if (not sel_dom or d["id"] in sel_dom) and (not has_tiers or depth not in ("lite", "standard", "comprehensive") or depth in d.get("tiers", [depth]))]
        if has_tiers and depth in ("lite", "standard", "comprehensive"):
            new_doms = []
            for dom in doms:
                new_cats = [{**cat, "criteria": [c for c in cat.get("criteria", []) if depth in c.get("tiers", [depth])]} for cat in dom.get("categories", []) if depth in cat.get("tiers", [depth])]
                new_cats = [c for c in new_cats if c["criteria"]]
                if new_cats:
                    new_doms.append({**dom, "categories": new_cats})
            doms = new_doms
        elif depth == "lite":
            if not sel_dom and len(doms) > 1:
                doms = [doms[0]]
            doms = [{**dom, "categories": [{**dom["categories"][0], "criteria": [dom["categories"][0]["criteria"][0]]}]} for dom in doms if dom.get("categories")]
        elif depth == "standard":
            doms = [{**dom, "categories": [{**cat, "criteria": [cat["criteria"][0]]} for cat in dom.get("categories", []) if cat.get("criteria")]} for dom in doms]
        if doms:
            filtered_discs.append({**disc, "domains": doms})

    pack["id"] = f"agent-habits-{depth}"
    pack["profile"] = depth if depth in ("lite", "standard", "comprehensive") else "custom"
    pack["disciplines"] = filtered_discs
    return pack


def filter_rubric_by_evidence_track(rubric_pack: Dict[str, Any], track: str = "internal") -> Dict[str, Any]:
    if track == "combined":
        return copy.deepcopy(rubric_pack)
    required_source = "external-operational" if track in ("external", "external-operational") else "internal-repo"
    pack = copy.deepcopy(rubric_pack)
    new_discs: List[Dict[str, Any]] = []
    for disc in pack.get("disciplines", []):
        new_doms: List[Dict[str, Any]] = []
        for dom in disc.get("domains", []):
            new_cats: List[Dict[str, Any]] = []
            for cat in dom.get("categories", []):
                crits = [c for c in cat.get("criteria", []) if (c.get("evidenceSource") or "internal-repo") == required_source]
                if crits:
                    new_cats.append({**cat, "criteria": crits})
            if new_cats:
                new_doms.append({**dom, "categories": new_cats})
        if new_doms:
            new_discs.append({**disc, "domains": new_doms})
    pack["disciplines"] = new_discs
    return pack


def audit_criterion_evaluation(criterion: Dict[str, Any], evaluation: Dict[str, Any]) -> Dict[str, Any]:
    raw_score = float(evaluation.get("score", 5.0))
    evidence = evaluation.get("evidence") or []
    detractors = evaluation.get("detractors") or []
    next_steps = evaluation.get("nextSteps") or []
    challenges: List[Dict[str, Any]] = []
    recommended_cap = 10.0

    verifiable = [e for e in evidence if isinstance(e, str) and len(e.strip()) >= 15 and VERIFIABLE_EVIDENCE_REGEX.search(e)]
    if len(evidence) == 0:
        challenges.append({"code": "MISSING_EVIDENCE", "question": f"Criterion '{criterion['id']}' presented score {raw_score} with zero evidence."})
        recommended_cap = min(recommended_cap, 4.0)
    elif len(verifiable) == 0 and raw_score > 6.0:
        challenges.append({"code": "VAGUE_UNVERIFIABLE_EVIDENCE", "question": f"Criterion '{criterion['id']}' claimed {raw_score}/10 without verifiable file paths or metrics."})
        recommended_cap = min(recommended_cap, 6.0)

    major_detractors = [d for d in detractors if d.get("severity") in ("critical", "major")]
    if raw_score >= 9.0 and len(major_detractors) > 0:
        challenges.append({"code": "SCORE_DETRACTOR_CONTRADICTION", "question": f"Criterion '{criterion['id']}' claimed {raw_score}/10 despite major detractors."})
        recommended_cap = min(recommended_cap, 7.5)

    if raw_score < 9.0 and len(next_steps) == 0:
        challenges.append({"code": "MISSING_REMEDIATION_PATH", "question": f"Criterion '{criterion['id']}' scored {raw_score}/10 without nextSteps."})

    passed = len(challenges) == 0
    return {
        "passed": passed,
        "verdict": "VERIFIED_BY_ADVERSARIAL_AUDIT" if passed else "CHALLENGED_SCORE_INFLATION",
        "originalScore": raw_score,
        "recommendedMaxScore": recommended_cap,
        "adjustedScore": min(raw_score, recommended_cap),
        "verifiableEvidenceCount": len(verifiable),
        "challenges": challenges,
    }


def _infer_risk_category(criterion_id: str, discipline_id: str) -> str:
    key = f"{discipline_id}.{criterion_id}".lower()
    if any(k in key for k in ("sec", "boundary", "safety")):
        return "security"
    if any(k in key for k in ("rel", "obs", "trend", "drift")):
        return "reliability"
    if any(k in key for k in ("qual", "test", "math", "static")):
        return "testing"
    if any(k in key for k in ("eng", "solid", "schema")):
        return "architecture"
    if any(k in key for k in ("fin", "econ", "footprint")):
        return "efficiency"
    if any(k in key for k in ("ux", "vis", "dx")):
        return "ux"
    if any(k in key for k in ("prod", "habit", "cs")):
        return "product"
    return "polish"


def prioritize_next_steps(next_steps: List[Dict[str, Any]], criteria_map: Dict[str, Dict[str, Any]], sdlc_stage: str = "production") -> List[Dict[str, Any]]:
    stage_mults = SDLC_STAGE_MULTIPLIERS.get(sdlc_stage, SDLC_STAGE_MULTIPLIERS["development"])
    enriched: List[Dict[str, Any]] = []
    for step in next_steps:
        crit = criteria_map.get(step["criterionId"], {"score": 6.0, "disciplineWeight": 1.0, "isGatekeeper": False, "gatekeeperPassed": True})
        base_delta = max(0.1, float(step.get("expectedDelta", 0.5)))
        disc_weight = float(crit.get("disciplineWeight", 1.0))
        risk_cat = _infer_risk_category(step["criterionId"], step.get("disciplineId", ""))
        risk_mult = RISK_CATEGORY_WEIGHTS.get(risk_cat, 1.0)
        sdlc_mult = stage_mults.get(risk_cat, 1.0)
        gk_mult = 2.5 if (crit.get("isGatekeeper") and not crit.get("gatekeeperPassed")) else 1.35 if (crit.get("isGatekeeper") and crit["score"] < 9.5) else 1.0
        mat_mult = 1.75 if crit["score"] < 5.0 else 1.3 if crit["score"] < 7.0 else 1.0
        p_idx = _round2(base_delta * disc_weight * gk_mult * risk_mult * sdlc_mult * mat_mult)
        enriched.append({
            **step,
            "currentScore": crit["score"],
            "isGatekeeper": bool(crit.get("isGatekeeper")),
            "riskCategory": risk_cat,
            "sdlcStage": sdlc_stage,
            "horizon": "Horizon 3: Maturity & AAA Polish" if crit["score"] >= 8.0 else "Horizon 2: Current SDLC Sprint",
            "priorityIndex": p_idx,
        })
    return sorted(enriched, key=lambda x: x["priorityIndex"], reverse=True)


def evaluate_and_rollup(rubric_pack: Dict[str, Any], probe_results: Dict[str, Dict[str, Any]], options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Native Pure-Python 4-Level Hierarchical Mathematical Rollup Engine."""
    opts = options or {}
    failed_gatekeepers, all_detractors, all_next_steps, all_challenges = [], [], [], []
    criteria_map: Dict[str, Dict[str, Any]] = {}
    total_criteria, total_categories, total_domains = 0, 0, 0

    evaluated_disciplines: List[Dict[str, Any]] = []
    for disc in rubric_pack.get("disciplines", []):
        eval_domains: List[Dict[str, Any]] = []
        for dom in disc.get("domains", []):
            total_domains += 1
            eval_cats: List[Dict[str, Any]] = []
            for cat in dom.get("categories", []):
                total_categories += 1
                eval_crits: List[Dict[str, Any]] = []
                for crit in cat.get("criteria", []):
                    total_criteria += 1
                    raw_ev = probe_results.get(crit["id"]) or {
                        "score": 5.0,
                        "evidence": [f"Default 5.0/10 MSP baseline for '{crit['id']}' defined in {crit.get('sourceDoc', 'rubric')} (probe '{crit.get('probeId', 'unhooked')}')."],
                        "detractors": [{"severity": "minor", "issue": f"Custom or unhooked criterion '{crit['id']}' lacks a registered automated probe hook; baseline MSP 5.0 assigned.", "impactPoints": 5.0}],
                        "nextSteps": [{"action": f"Register custom probe hook '{crit.get('probeId', 'custom')}' for '{crit['id']}'.", "expectedDelta": 2.0, "targetScore": 7.0}],
                    }
                    adv = audit_criterion_evaluation(crit, raw_ev)
                    if not adv["passed"]:
                        all_challenges.extend(adv["challenges"])
                    score = _clamp_score(adv["adjustedScore"] if opts.get("enforceAdversarialCaps", True) else raw_ev.get("score", 5.0))
                    min_req = float(crit.get("minRequiredScore", 5.0))
                    gk_passed = (score >= min_req) if crit.get("isGatekeeper") else True
                    if not gk_passed:
                        failed_gatekeepers.append(f"{crit['id']} ({crit['title']}): scored {score:.2f} < required {min_req:.2f}")
                    for d in raw_ev.get("detractors", []):
                        all_detractors.append({"criterionId": crit["id"], "disciplineId": disc["id"], **d})
                    for ns in raw_ev.get("nextSteps", []):
                        all_next_steps.append({"criterionId": crit["id"], "criterionName": crit["title"], "disciplineId": disc["id"], "disciplineName": disc["title"], **ns})
                    crit_node = {
                        "id": crit["id"],
                        "title": crit["title"],
                        "weight": float(crit.get("weight", 1.0)),
                        "score": score,
                        "normalizedPercentage": _round2(score * 10.0),
                        "evidenceSource": crit.get("evidenceSource", "internal-repo"),
                        "isGatekeeper": bool(crit.get("isGatekeeper")),
                        "minRequiredScore": min_req,
                        "gatekeeperPassed": gk_passed,
                        "evidence": raw_ev.get("evidence", []),
                        "detractors": raw_ev.get("detractors", []),
                        "nextSteps": raw_ev.get("nextSteps", []),
                        "adversarialAudit": adv,
                    }
                    criteria_map[crit["id"]] = {**crit_node, "disciplineWeight": float(disc.get("weight", 1.0))}
                    eval_crits.append(crit_node)

                cat_w = sum(c["weight"] for c in eval_crits) or 1.0
                cat_score = _clamp_score(sum(c["score"] * c["weight"] for c in eval_crits) / cat_w)
                eval_cats.append({"id": cat["id"], "title": cat["title"], "weight": float(cat.get("weight", 1.0)), "score": cat_score, "normalizedPercentage": _round2(cat_score * 10.0), "criteria": eval_crits})

            dom_w = sum(c["weight"] for c in eval_cats) or 1.0
            dom_score = _clamp_score(sum(c["score"] * c["weight"] for c in eval_cats) / dom_w)
            eval_domains.append({"id": dom["id"], "title": dom["title"], "weight": float(dom.get("weight", 1.0)), "score": dom_score, "normalizedPercentage": _round2(dom_score * 10.0), "categories": eval_cats})

        disc_w = sum(d["weight"] for d in eval_domains) or 1.0
        disc_score = _clamp_score(sum(d["score"] * d["weight"] for d in eval_domains) / disc_w)
        dtier, dtier_label, _ = classify_tier(disc_score)
        evaluated_disciplines.append({
            "id": disc["id"],
            "title": disc["title"],
            "weight": float(disc.get("weight", 1.0)),
            "personaRole": (disc.get("persona") or {}).get("role", "Discipline Chair"),
            "score": disc_score,
            "normalizedPercentage": _round2(disc_score * 10.0),
            "tier": dtier,
            "tierLabel": dtier_label,
            "domains": eval_domains,
        })

    tot_w = sum(d["weight"] for d in evaluated_disciplines) or 1.0
    final_score = _clamp_score(sum(d["score"] * d["weight"] for d in evaluated_disciplines) / tot_w)
    tier, tier_label, gate_action = classify_tier(final_score)
    if failed_gatekeepers:
        gate_action = f"BLOCKED BY GATEKEEPER ({len(failed_gatekeepers)} failed)"

    prioritized = prioritize_next_steps(all_next_steps, criteria_map, sdlc_stage=opts.get("sdlcStage") or "evolution")

    return {
        "rubricId": rubric_pack.get("id", "agent-habits-comprehensive"), "rubricVersion": rubric_pack.get("version", "1.0.0"),
        "profile": rubric_pack.get("profile", "comprehensive"), "primaryEngineLanguage": "python",
        "generatedAt": opts.get("timestamp", "2026-11-22T15:55:00.000Z"),
        "targetRepo": opts.get("targetRepo", {"name": "repo-scoring", "path": "."}),
        "summary": {
            "finalScore": final_score, "rawWeightedScore": final_score, "normalizedPercentage": _round2(final_score * 10.0),
            "tier": tier, "tierLabel": tier_label, "gateAction": gate_action,
            "gatekeepersPassed": len(failed_gatekeepers) == 0, "failedGatekeepers": failed_gatekeepers,
            "adversarialAuditPassed": len(all_challenges) == 0, "adversarialChallengesCount": len(all_challenges),
            "totalDisciplines": len(evaluated_disciplines), "totalDomains": total_domains,
            "totalCategories": total_categories, "totalCriteria": total_criteria,
        },
        "disciplines": evaluated_disciplines, "topDetractors": all_detractors[:15], "prioritizedNextSteps": prioritized[:15],
    }
