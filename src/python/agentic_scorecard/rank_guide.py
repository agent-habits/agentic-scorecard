"""Orthogonal 1-10 Maturity Rank Guide, Assessment Mode & Depth Lens hydrator.

Strictly separates three independent axes:
  1. Ranks 1-10      : Maturity progression ONLY (never mapped vertically to depth tiers).
  2. Depth Tiers     : `lite` | `standard` | `comprehensive` | `full-catalog` — horizontal
                       inspection effort & rigor spanning ALL 10 ranks (a repo can score
                       10/10 on `lite` and 7/10 on `comprehensive` when deeper checks find gaps).
  3. Assessment Mode : Criterion-intrinsic verification tracks (`static` | `adversarial` |
                       `operational`) and whether an LLM is needed (`requiresLlm`), applying
                       consistently across all 10 ranks unless explicitly overridden per rank.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

VALID_RANK_KEYS: Tuple[str, ...] = tuple(str(i) for i in range(1, 11))
VALID_TIERS: Tuple[str, ...] = ("lite", "standard", "comprehensive", "full-catalog")
VALID_TRACKS: Tuple[str, ...] = ("static", "adversarial", "operational")
VALID_ASSESSMENT_MODES: Tuple[str, ...] = (
    "deterministic-no-llm",
    "static-plus-llm",
    "operational-only",
    "hybrid-static-operational",
)
_VALID_ENTRY_KEYS = frozenset({"summary", "tier", "tierNotes", "tracks", "evidence", "howTo", "nextStep", "stage", "examples"})

_DETERMINISTIC_PREFIXES = (
    "eng.solid.srp", "eng.schemas.", "eng.perf.", "qual.drift.", "qual.static.",
    "qual.testing.rollup-math", "qual.testing.suite-completeness",
    "fin.bundle.", "fin.cost.", "fin.econ.", "rel.sec.",
)
_HYBRID_OPS_PREFIXES = ("rel.obs.", "rel.persist.")

_MODE_LABELS: Dict[str, str] = {
    "deterministic-no-llm": "Deterministic static check (No LLM required)",
    "operational-only": "Operational telemetry only (No LLM required)",
    "hybrid-static-operational": "Static + Operational (No LLM required for baseline)",
    "static-plus-llm": "Static baseline + Adversarial LLM audit",
}

# Pure maturity stages — NO depth tiers and NO rank-bucketed verification tracks.
RANK_STAGES: Dict[int, Dict[str, Any]] = {
    1: {"stage": "Starting Point", "anchorKey": None},
    2: {"stage": "Initial Signal", "anchorKey": "low"},
    3: {"stage": "Early Practice", "anchorKey": None},
    4: {"stage": "Emerging Structure", "anchorKey": None},
    5: {"stage": "Functional Baseline", "label": "Minimum Shippable Product (MSP)", "anchorKey": "msp"},
    6: {"stage": "Consistent Practice", "anchorKey": None},
    7: {"stage": "Verified Benchmark", "anchorKey": "benchmark"},
    8: {"stage": "Mature Governance", "anchorKey": "high"},
    9: {"stage": "Systemic Excellence", "anchorKey": None},
    10: {"stage": "Reference Mastery", "label": "AAA / Reference Standard", "anchorKey": "aaa"},
}


def infer_assessment_profile(criterion: Dict[str, Any]) -> Dict[str, Any]:
    """Derives criterion-intrinsic assessment mode, tracks, LLM need & horizontal depth lenses."""
    cid = str(criterion.get("id") or "").strip().lower()
    ev_src = str(criterion.get("evidenceSource") or "internal-repo").strip().lower()
    explicit_mode = str(criterion.get("assessmentMode") or "").strip()

    if explicit_mode in VALID_ASSESSMENT_MODES:
        mode = explicit_mode
    elif ev_src == "external-operational":
        mode = "operational-only"
    elif any(cid.startswith(p) for p in _DETERMINISTIC_PREFIXES):
        mode = "deterministic-no-llm"
    elif any(cid.startswith(p) for p in _HYBRID_OPS_PREFIXES):
        mode = "hybrid-static-operational"
    else:
        mode = "static-plus-llm"

    if isinstance(criterion.get("requiresLlm"), bool):
        requires_llm = bool(criterion["requiresLlm"])
    else:
        requires_llm = mode == "static-plus-llm"

    raw_tracks = criterion.get("verificationTracks")
    if isinstance(raw_tracks, list) and raw_tracks:
        tracks = [str(t).strip() for t in raw_tracks if str(t).strip() in VALID_TRACKS]
    else:
        tracks = []
    if not tracks:
        if mode == "operational-only":
            tracks = ["operational"]
        elif mode == "deterministic-no-llm":
            tracks = ["static"]
        elif mode == "hybrid-static-operational":
            tracks = ["static", "operational"]
        else:
            tracks = ["static", "adversarial"]

    tier_ev = criterion.get("tierEvaluation") if isinstance(criterion.get("tierEvaluation"), dict) else {}
    depth_lenses = {
        t: str(tier_ev[t]).strip()
        for t in ("lite", "standard", "comprehensive")
        if tier_ev.get(t) and str(tier_ev[t]).strip()
    }
    eligible_tiers = [str(t) for t in (criterion.get("tiers") or []) if str(t) in VALID_TIERS]

    return {
        "assessmentMode": mode,
        "modeLabel": _MODE_LABELS[mode],
        "requiresLlm": requires_llm,
        "verificationTracks": tracks,
        "eligibleTiers": eligible_tiers,
        "depthLenses": depth_lenses,
    }


def validate_assessment_fields(data: Dict[str, Any], rel_path: str = "") -> List[Dict[str, Any]]:
    """Validates optional criterion-level `assessmentMode`, `requiresLlm`, and `verificationTracks`."""
    issues: List[Dict[str, Any]] = []
    mode = data.get("assessmentMode")
    if mode not in (None, "") and str(mode).strip() not in VALID_ASSESSMENT_MODES:
        issues.append({"file": rel_path, "rule": "invalid-assessment-mode", "detail": f"Invalid assessmentMode `{mode}`; allowed: {VALID_ASSESSMENT_MODES}."})
    if "requiresLlm" in data and data["requiresLlm"] is not None and not isinstance(data["requiresLlm"], bool):
        issues.append({"file": rel_path, "rule": "invalid-requires-llm", "detail": "`requiresLlm` must be a boolean."})
    tracks = data.get("verificationTracks")
    if tracks is not None:
        if not isinstance(tracks, list) or not tracks or any(str(t).strip() not in VALID_TRACKS for t in tracks):
            issues.append({"file": rel_path, "rule": "invalid-verification-tracks", "detail": f"Invalid verificationTracks `{tracks}`; allowed: {VALID_TRACKS}."})
    return issues


def validate_rank_guide(rank_guide: Any, rel_path: str = "") -> List[Dict[str, Any]]:
    """Validates an optional criterion `rankGuide` mapping (`1`..`10`, blanks allowed)."""
    issues: List[Dict[str, Any]] = []
    if not isinstance(rank_guide, dict):
        return [{"file": rel_path, "rule": "rankguide-not-mapping", "detail": "`rankGuide` must be a mapping keyed by '1'..'10'."}]
    for raw_key, val in rank_guide.items():
        key = str(raw_key).strip()
        if key not in VALID_RANK_KEYS:
            issues.append({"file": rel_path, "rule": "rankguide-invalid-rank", "detail": f"Invalid rankGuide key `{raw_key}`; expected '1'..'10'."})
            continue
        if val is None or (isinstance(val, str) and not val.strip()) or isinstance(val, str):
            continue
        if not isinstance(val, dict):
            issues.append({"file": rel_path, "rule": "rankguide-invalid-entry", "detail": f"rankGuide[{key}] must be blank, string, or mapping."})
            continue
        for ek in val.keys():
            if ek not in _VALID_ENTRY_KEYS:
                issues.append({"file": rel_path, "rule": "rankguide-unknown-field", "detail": f"Unknown field `{ek}` in rankGuide[{key}]."})
        tier = val.get("tier")
        if tier not in (None, "") and str(tier).strip() not in VALID_TIERS:
            issues.append({"file": rel_path, "rule": "rankguide-invalid-tier", "detail": f"Invalid tier `{tier}` in rankGuide[{key}]."})
        tnotes = val.get("tierNotes")
        if tnotes is not None and (not isinstance(tnotes, dict) or any(str(k) not in VALID_TIERS for k in tnotes.keys())):
            issues.append({"file": rel_path, "rule": "rankguide-invalid-tier-notes", "detail": f"Invalid tierNotes in rankGuide[{key}]."})
        tracks = val.get("tracks")
        if tracks is not None:
            if not isinstance(tracks, list) or any(str(t).strip() not in VALID_TRACKS for t in tracks):
                issues.append({"file": rel_path, "rule": "rankguide-invalid-tracks", "detail": f"Invalid tracks `{tracks}` in rankGuide[{key}]; allowed: {VALID_TRACKS}."})
    return issues


def _default_evidence(cr: Dict[str, Any], profile: Dict[str, Any]) -> str:
    if profile["assessmentMode"] == "operational-only" and cr.get("operationalNote"):
        return str(cr["operationalNote"]).strip()
    methods = [str(m).strip() for m in (cr.get("evaluationMethods") or []) if str(m).strip()]
    return methods[0] if methods else ""


def _default_howto_for_rank(rank: int, cr: Dict[str, Any]) -> str:
    playbook = [str(s).strip() for s in (cr.get("improvementPlaybook") or []) if str(s).strip()]
    if not playbook:
        return ""
    if rank <= 4:
        return playbook[0]
    if rank <= 7:
        return playbook[min(1, len(playbook) - 1)]
    return playbook[-1]


def _lookup_raw_rank(rank_guide: Dict[Any, Any], rank: int) -> Tuple[bool, Any]:
    skey = str(rank)
    if skey in rank_guide:
        return True, rank_guide[skey]
    if rank in rank_guide:
        return True, rank_guide[rank]
    return False, None


def build_enablement_slots(criterion: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Builds canonical 10-row maturity progression (`1..10`) orthogonal to depth tiers."""
    profile = infer_assessment_profile(criterion)
    default_tracks = list(profile["verificationTracks"])
    default_ev = _default_evidence(criterion, profile)
    raw_guide = criterion.get("rankGuide") if isinstance(criterion.get("rankGuide"), dict) else {}
    anchors = criterion.get("slotAnchors") if isinstance(criterion.get("slotAnchors"), dict) else {}
    slots: List[Dict[str, Any]] = []

    for rank in range(1, 11):
        meta = RANK_STAGES[rank]
        stage = str(meta["stage"])
        tracks = list(default_tracks)
        tier_notes: Dict[str, str] = {}
        has_explicit_key, entry = _lookup_raw_rank(raw_guide, rank)

        summary = evidence = how_to = ""
        examples: List[str] = []
        explicit = False

        if has_explicit_key:
            if entry is None or (isinstance(entry, str) and not entry.strip()):
                summary = ""
                explicit = False
            elif isinstance(entry, str):
                summary, evidence, how_to, explicit = entry.strip(), default_ev, _default_howto_for_rank(rank, criterion), True
            elif isinstance(entry, dict):
                stage = str(entry.get("stage") or stage).strip()
                if isinstance(entry.get("tracks"), list) and entry["tracks"]:
                    tracks = [str(t).strip() for t in entry["tracks"] if str(t).strip() in VALID_TRACKS] or default_tracks
                if isinstance(entry.get("tierNotes"), dict):
                    tier_notes = {str(k): str(v).strip() for k, v in entry["tierNotes"].items() if str(k) in VALID_TIERS and str(v).strip()}
                summary = str(entry.get("summary") or "").strip()
                evidence = str(entry.get("evidence") or "").strip()
                how_to = str(entry.get("howTo") or entry.get("nextStep") or "").strip()
                if isinstance(entry.get("examples"), list):
                    examples = [str(x).strip() for x in entry["examples"] if str(x).strip()]
                explicit = bool(summary or evidence or how_to)
                if explicit and not evidence:
                    evidence = default_ev
                if explicit and not how_to:
                    how_to = _default_howto_for_rank(rank, criterion)
        else:
            akey = meta.get("anchorKey")
            anchor_text = str(anchors.get(akey) or "").strip() if akey else ""
            if anchor_text:
                summary, evidence, how_to = anchor_text, default_ev, _default_howto_for_rank(rank, criterion)

        is_blank = not bool(summary or evidence or how_to)
        if summary and not examples:
            examples = [summary]

        slot: Dict[str, Any] = {
            "score": rank, "rank": rank, "label": str(meta.get("label") or stage),
            "stage": stage, "tracks": tracks, "summary": summary, "expectation": summary,
            "evidence": evidence, "howTo": how_to, "examples": examples,
            "explicit": explicit, "isBlank": is_blank,
        }
        if tier_notes:
            slot["tierNotes"] = tier_notes
        slots.append(slot)
    return slots


__all__ = [
    "RANK_STAGES", "VALID_ASSESSMENT_MODES", "VALID_RANK_KEYS", "VALID_TIERS", "VALID_TRACKS",
    "build_enablement_slots", "infer_assessment_profile", "validate_assessment_fields", "validate_rank_guide",
]
