"""Canonical verdict and threshold-relative score-band normalization.

Single source of truth shared by `/api/v1/*`, reports, PR gates, and the CLI so
every view agrees on verdict semantics without drift.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

VERDICT_LABELS: Dict[str, str] = {
    "pass": "Pass",
    "pass_advisory": "Pass · advisory",
    "hold": "Hold",
    "block": "Block",
    "not_scanned": "Not scanned",
    "stale": "Stale",
}

CANONICAL_VERDICTS = tuple(VERDICT_LABELS.keys())


def _parse_iso_utc(raw: Optional[str]) -> Optional[datetime]:
    if not raw or not isinstance(raw, str):
        return None
    text = raw.strip()
    if not text:
        return None
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def is_scan_stale(
    last_scanned_at: Optional[str],
    *,
    stale_days: int = 14,
    now: Optional[datetime] = None,
) -> bool:
    """Returns True when `last_scanned_at` is older than `stale_days`."""
    dt = _parse_iso_utc(last_scanned_at)
    if dt is None:
        return False
    ref = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    return (ref - dt).total_seconds() > max(0, stale_days) * 86400.0


def score_band(score: Optional[float], threshold: float = 6.5) -> str:
    """Classifies `score` relative to the active pass `threshold`.

    - `None` -> `"not_scanned"`
    - `< threshold` -> `"block"`
    - `threshold .. threshold + 0.5` -> `"hold"`
    - `>= threshold + 0.5` -> `"pass"`
    """
    if score is None:
        return "not_scanned"
    val = float(score)
    thr = float(threshold)
    if val < thr:
        return "block"
    if val < thr + 0.5:
        return "hold"
    return "pass"


def _extract_advisory_reasons(summary: Dict[str, Any]) -> List[str]:
    reasons: List[str] = []
    gate_action = str(summary.get("gateAction") or "").upper()
    if "ADVISORY" in gate_action:
        reasons.append("Run passed with advisory items to review.")
    if summary.get("adversarialAuditPassed") is False:
        cnt = int(summary.get("adversarialChallengesCount") or 1)
        reasons.append(f"{cnt} adversarial evidence challenge(s) flagged.")
    return reasons


def normalize_verdict(
    summary: Optional[Dict[str, Any]],
    *,
    last_scanned_at: Optional[str] = None,
    min_score: float = 6.5,
    stale_days: int = 14,
    regression_blocked: bool = False,
    now: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Normalizes a run summary into one canonical verdict payload."""
    thr = round(float(min_score), 2)
    if not summary or summary.get("finalScore") is None:
        return {
            "verdict": "not_scanned",
            "label": VERDICT_LABELS["not_scanned"],
            "band": "not_scanned",
            "score": None,
            "threshold": thr,
            "reasons": ["No saved evaluation run found for this repository."],
            "isStale": False,
        }

    score = round(float(summary["finalScore"]), 2)
    band = score_band(score, threshold=thr)
    stale = is_scan_stale(last_scanned_at, stale_days=stale_days, now=now)
    reasons: List[str] = []

    failed_gks = list(summary.get("failedGatekeepers") or [])
    gk_passed = bool(summary.get("gatekeepersPassed", len(failed_gks) == 0))
    gate_action = str(summary.get("gateAction") or "").upper()

    is_block = False
    is_hold = False
    if not gk_passed or failed_gks:
        is_block = True
        reasons.append(f"Failed {max(1, len(failed_gks))} required gatekeeper check(s).")
    if regression_blocked or "BLOCK" in gate_action:
        is_block = True
        reasons.append("Blocking regression or gate policy violation detected.")
    if score < thr:
        is_block = True
        reasons.append(f"Score {score:.2f} is below minimum threshold {thr:.2f}.")
    elif band == "hold" or "HOLD" in gate_action:
        is_hold = True
        if band == "hold":
            reasons.append(f"Score {score:.2f} is within hold margin ({thr:.2f}–{thr + 0.5:.2f}).")
        else:
            reasons.append("Saved run gate action is HOLD (remediation plan required).")

    advisory_reasons = _extract_advisory_reasons(summary)
    if stale:
        reasons.append(f"Latest saved run is older than {stale_days} days.")

    if is_block:
        verdict = "block"
    elif stale:
        verdict = "stale"
    elif is_hold:
        verdict = "hold"
    elif advisory_reasons:
        verdict = "pass_advisory"
        reasons.extend(advisory_reasons)
    else:
        verdict = "pass"
        reasons.append(f"Score {score:.2f} meets threshold {thr:.2f} with all required checks passing.")

    return {
        "verdict": verdict,
        "label": VERDICT_LABELS[verdict],
        "band": band,
        "score": score,
        "threshold": thr,
        "reasons": reasons,
        "isStale": stale,
    }


__all__ = [
    "CANONICAL_VERDICTS",
    "VERDICT_LABELS",
    "is_scan_stale",
    "normalize_verdict",
    "score_band",
]
