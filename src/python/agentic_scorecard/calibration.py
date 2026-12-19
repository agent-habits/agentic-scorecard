"""Realistic Strictness Calibration Curves & Achievable Planning Horizons."""
from __future__ import annotations

import copy
from typing import Any, Dict, List, Set, Tuple

STRICTNESS_PRESETS: Dict[str, Dict[str, Any]] = {
    "enterprise-strict": {"exponent": 2.0, "label": "Enterprise Strict (Gartner AAA Scale)", "description": "8.5-10.0 reserved for verified Gartner-grade AAA enterprise products; solid indie/MVP repos score 5.5-7.4."},
    "balanced": {"exponent": 1.35, "label": "Balanced Team Standard", "description": "Moderate engineering bar for active internal engineering teams."},
    "lenient": {"exponent": 1.0, "label": "Lenient / Raw Linear", "description": "Linear 1:1 raw probe scores for early prototypes or structural math verification."},
}

HORIZON_PRESETS: Dict[str, Dict[str, Any]] = {
    "conservative": {"label": "Conservative (Lowest-First, 5 items)", "maxStep": 0.50, "maxCap": 8.0, "maxItems": 5, "strategy": "lowest-first"},
    "next-step": {"label": "Next-Step Sprint (Balanced Leverage + Quick Wins, 8 items)", "maxStep": 0.85, "maxCap": 8.5, "maxItems": 8, "strategy": "balanced-leverage"},
    "quarterly": {"label": "Quarterly Roadmap (15 items)", "maxStep": 1.35, "maxCap": 9.0, "maxItems": 15, "strategy": "balanced-leverage"},
    "aaa-north-star": {"label": "AAA Enterprise North Star (Full Vision)", "maxStep": 3.50, "maxCap": 10.0, "maxItems": 40, "strategy": "full-roadmap"},
}


def apply_strictness_calibration(score: float, strictness: str = "enterprise-strict") -> float:
    """Maps linear 1-10 raw probe score onto calibrated strictness curve preserving [1.0, 10.0]."""
    s = min(10.0, max(1.0, float(score)))
    exp = float(STRICTNESS_PRESETS.get(strictness, STRICTNESS_PRESETS["enterprise-strict"])["exponent"])
    if exp == 1.0:
        return round(s, 2)
    norm = (s - 1.0) / 9.0
    return round(1.0 + 9.0 * (norm ** exp), 2)


def prepare_calibrated_evaluation(
    rubric_pack: Dict[str, Any],
    probe_results: Dict[str, Dict[str, Any]],
    strictness: str = "enterprise-strict",
) -> Tuple[Dict[str, Any], Dict[str, Dict[str, Any]]]:
    """Calibrates criterion gatekeepers (`minRequiredScore`) and probe scores consistently."""
    pack = copy.deepcopy(rubric_pack)
    for d in pack.get("disciplines") or []:
        for dom in d.get("domains") or []:
            for cat in dom.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    raw_min = float(cr.get("minRequiredScore", 5.0))
                    cr["minRequiredScore"] = apply_strictness_calibration(raw_min, strictness)

    probes = copy.deepcopy(probe_results)
    for _cid, res in probes.items():
        if not isinstance(res, dict) or "score" not in res:
            continue
        raw_sc = float(res["score"])
        cal_sc = apply_strictness_calibration(raw_sc, strictness)
        res["rawScore"] = round(raw_sc, 2)
        res["score"] = cal_sc
        rem = round(max(0.0, 10.0 - cal_sc), 2)
        for d in res.get("detractors") or []:
            if isinstance(d, dict):
                d["impactPoints"] = rem
        step = round(min(0.85, max(0.20, 8.5 - cal_sc)), 2) if cal_sc < 8.5 else rem
        tgt = round(min(10.0, cal_sc + step), 2)
        for ns in res.get("nextSteps") or []:
            if isinstance(ns, dict):
                ns["expectedDelta"] = round(max(0.0, tgt - cal_sc), 2)
                ns["targetScore"] = tgt
    return pack, probes


def compute_realistic_criterion_target(present: float, horizon: str = "next-step") -> Tuple[float, float]:
    """Computes achievable target score and gain for a single planning iteration."""
    pres = round(min(10.0, max(1.0, float(present))), 2)
    cfg = HORIZON_PRESETS.get(horizon, HORIZON_PRESETS["next-step"])
    cap = float(cfg["maxCap"])
    if pres >= cap:
        return pres, 0.0
    step = float(cfg["maxStep"])
    if horizon in ("conservative", "next-step") and pres >= 7.8:
        step = round(step * 0.5, 2)
    target = round(min(cap, pres + step), 2)
    return target, round(max(0.0, target - pres), 2)


def select_sprint_criteria_ids(flat_criteria: List[Dict[str, Any]], horizon: str = "next-step") -> Set[str]:
    """Selects focused sprint criteria using balanced leverage (default) or lowest-first strategy."""
    cfg = HORIZON_PRESETS.get(horizon, HORIZON_PRESETS["next-step"])
    cap = float(cfg["maxCap"])
    strat = str(cfg["strategy"])
    max_items = int(cfg["maxItems"])
    cands = [c for c in flat_criteria if float(c.get("presentScore", c.get("score", 5.0))) < cap]

    if strat == "lowest-first":
        ranked = sorted(
            cands,
            key=lambda c: (0 if (c.get("isGatekeeper") and not c.get("gatekeeperPassed", True)) else 1, float(c.get("presentScore", c.get("score", 5.0))), -float(c.get("weight", 1.0)), str(c.get("id", ""))),
        )
    elif strat == "balanced-leverage":
        def _lev(c: Dict[str, Any]) -> Tuple[float, float, str]:
            pres = float(c.get("presentScore", c.get("score", 5.0)))
            wt = max(1.0, float(c.get("weight", 1.0)))
            fail_b = 3.5 if (c.get("isGatekeeper") and not c.get("gatekeeperPassed", True)) else 0.0
            quick_b = 1.2 if 5.0 <= pres <= 7.4 else 0.0
            return (-(fail_b + (10.0 - pres) * wt + quick_b), pres, str(c.get("id", "")))
        ranked = sorted(cands, key=_lev)
    else:
        ranked = sorted(cands, key=lambda c: (0 if (c.get("isGatekeeper") and not c.get("gatekeeperPassed", True)) else 1, float(c.get("presentScore", c.get("score", 5.0))), str(c.get("id", ""))))

    return {str(c["id"]) for c in ranked[:max_items] if c.get("id")}
