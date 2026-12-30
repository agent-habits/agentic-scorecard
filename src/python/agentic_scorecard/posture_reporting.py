"""Observational Posture, Merged AI/Non-AI Score Breakdown & Tooling Posture.

Separates factual repository observations from optional, org-configured companion
decision policies (`observe-only` by default). Never executes third-party linters,
test suites, or SAST tools — detects them as posture criteria and surfaces free
open-source recommendations under a Prescribe & Govern model.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from .finding_explainer import CLEAN_CRITERION_TITLES
from .portal_state import extract_live_llm_summary
from .repo_config import detect_repo_profile
from .verdicts import is_scan_stale

_GK_ID_RE = re.compile(r"^([a-z0-9._-]+)\s*\([^)]+\)(.*)$", re.IGNORECASE)


def _sanitize_gk_text(raw: str) -> str:
    m = _GK_ID_RE.match(raw.strip())
    if m and m.group(1) in CLEAN_CRITERION_TITLES:
        return f"{m.group(1)} ({CLEAN_CRITERION_TITLES[m.group(1)]}){m.group(2)}"
    return raw

DEFAULT_DECISION_POLICY: Dict[str, Any] = {
    "enabled": False,
    "mode": "observe-only",  # "observe-only" | "advisory" | "enforced"
    "blockBelowScore": 6.5,
    "holdBelowScore": 7.0,
    "blockOnGatekeeperGap": True,
}
_VALID_MODES = ("observe-only", "advisory", "enforced")


def normalize_decision_policy(raw: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Normalizes an org decision policy dict with safe Observe-only defaults."""
    src = raw if isinstance(raw, dict) else {}
    mode = str(src.get("mode") or DEFAULT_DECISION_POLICY["mode"]).strip().lower()
    if mode not in _VALID_MODES:
        mode = "observe-only"
    enabled = bool(src.get("enabled", False)) and mode != "observe-only"
    blk = round(max(1.0, min(10.0, float(src.get("blockBelowScore", DEFAULT_DECISION_POLICY["blockBelowScore"])))), 2)
    hld = round(max(blk, min(10.0, float(src.get("holdBelowScore", DEFAULT_DECISION_POLICY["holdBelowScore"])))), 2)
    return {
        "enabled": enabled,
        "mode": mode if enabled else "observe-only",
        "blockBelowScore": blk,
        "holdBelowScore": hld,
        "blockOnGatekeeperGap": bool(src.get("blockOnGatekeeperGap", True)),
    }


def build_scoring_breakdown(dossier: Dict[str, Any]) -> Dict[str, Any]:
    """Surfaces Non-AI deterministic baseline, AI/LLM review, and merged composite scores."""
    csum = ((dossier.get("comprehensiveReport") or {}).get("summary") or {}) if isinstance(dossier, dict) else {}
    final_sc = float(csum["finalScore"]) if csum.get("finalScore") is not None else None
    live = extract_live_llm_summary(dossier)
    has_ai = bool(live.get("enabled")) and live.get("liveModelScore") is not None
    det_sc = float(live["staticBaselineScore"]) if (has_ai and live.get("staticBaselineScore") is not None) else final_sc
    ai_sc = float(live["liveModelScore"]) if has_ai else None
    merged_sc = float(live["hybridScore"]) if (has_ai and live.get("hybridScore") is not None) else det_sc
    last_ai = None
    if not has_ai and isinstance(dossier, dict):
        for h in reversed(dossier.get("historyRuns") or []):
            if isinstance(h, dict) and h.get("liveScore") is not None:
                last_ai = {
                    "runId": h.get("runId"), "createdAt": str(h.get("createdAt") or ""),
                    "liveScore": round(float(h["liveScore"]), 2),
                    "hybridScore": round(float(h.get("hybridScore") if h.get("hybridScore") is not None else h["liveScore"]), 2),
                    "staticScore": round(float(h.get("staticScore") if h.get("staticScore") is not None else 0.0), 2),
                }
                break
    return {
        "hasAiReview": has_ai,
        "modeLabel": "Merged (Rules + AI)" if has_ai else "Deterministic only",
        "deterministicScore": round(det_sc, 2) if det_sc is not None else None,
        "aiReviewScore": round(ai_sc, 2) if ai_sc is not None else None,
        "mergedScore": round(merged_sc, 2) if merged_sc is not None else None,
        "weights": {"deterministic": 0.65, "aiReview": 0.35} if has_ai else {"deterministic": 1.0, "aiReview": 0.0},
        "primaryModel": live.get("primaryModel"),
        "adversarialModel": live.get("adversarialModel"),
        "arbiterModel": live.get("arbiterModel"),
        "batchesExecuted": int(live.get("batchesExecuted") or 0),
        "lastAiRun": last_ai,
    }


def build_observational_posture(
    dossier: Dict[str, Any],
    *,
    reference_score: float = 6.5,
    last_scanned_at: Optional[str] = None,
    open_findings: int = 0,
    high_or_critical: int = 0,
    stale_days: int = 14,
) -> Dict[str, Any]:
    """Builds purely descriptive, non-punitive repository posture (never emits 'Block')."""
    csum = ((dossier.get("comprehensiveReport") or {}).get("summary") or {}) if isinstance(dossier, dict) else {}
    bd = build_scoring_breakdown(dossier)
    ref = round(float(reference_score), 2)
    sc = bd["mergedScore"]
    failed_gks = [_sanitize_gk_text(str(g)) for g in (csum.get("failedGatekeepers") or [])]
    gk_cnt = len(failed_gks)
    stale = is_scan_stale(last_scanned_at, stale_days=stale_days)

    if sc is None:
        status, label, tone = "not_scanned", "Not scanned", "neutral"
        obs = ["No saved evaluation run found for this repository."]
    else:
        if stale:
            status, label, tone = "stale", "Stale scan", "neutral"
        elif gk_cnt > 0:
            status, label, tone = "gatekeeper_gaps", f"{gk_cnt} gatekeeper gap" + ("s" if gk_cnt != 1 else ""), "hold"
        elif sc >= ref + 1.0:
            status, label, tone = "strong", "Strong", "pass"
        elif sc >= ref:
            status, label, tone = "on_target", "On target", "pass"
        elif sc >= ref - 0.5:
            status, label, tone = "near_target", "Near target", "advisory"
        else:
            status, label, tone = "below_target", "Below reference", "hold"

        if bd["hasAiReview"]:
            obs = [f"Merged score {sc:.2f} / 10 (Deterministic {bd['deterministicScore']:.2f} · AI review {bd['aiReviewScore']:.2f}) vs {ref:.2f} reference."]
        elif bd.get("lastAiRun"):
            ai = bd["lastAiRun"]
            obs = [f"Deterministic score {sc:.2f} / 10 (Latest scan was rules-only; prior AI review scored {ai['liveScore']:.2f} / merged {ai['hybridScore']:.2f} on {ai['createdAt'][:10]}) vs {ref:.2f} reference."]
        else:
            obs = [f"Deterministic score {sc:.2f} / 10 (Rules only; no AI review attached) vs {ref:.2f} reference."]
        if gk_cnt > 0:
            sample = ", ".join(failed_gks[:3]) + (f" (+{gk_cnt - 3} more)" if gk_cnt > 3 else "")
            obs.append(f"{gk_cnt} gatekeeper criteria scored below floor: {sample}.")
        if open_findings > 0:
            obs.append(f"{high_or_critical} high/critical open findings across {open_findings} total open findings.")
        if stale:
            obs.append(f"Latest saved scan is older than {stale_days} days.")

    summary = f"{label} · {sc:.2f} / {ref:.2f}" if sc is not None else label
    return {
        "status": status, "label": label, "tone": tone, "score": sc, "referenceScore": ref,
        "failedGatekeepersCount": gk_cnt, "failedGatekeepers": failed_gks,
        "openFindings": int(open_findings), "highOrCriticalFindings": int(high_or_critical),
        "summary": summary, "observations": obs,
    }


def evaluate_companion_decision_policy(posture: Dict[str, Any], decision_policy: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Applies an optional org decision policy on top of observed posture."""
    pol = normalize_decision_policy(decision_policy)
    if not pol["enabled"] or pol["mode"] == "observe-only":
        return {
            "enabled": False, "mode": "observe-only", "decision": None,
            "label": "Observe-only", "tone": "neutral", "triggeredRules": [],
            "summary": "No org decision policy enabled — scorecard reports observed posture only.",
        }
    sc = posture.get("score")
    if sc is None:
        return {
            "enabled": True, "mode": pol["mode"], "decision": "none",
            "label": "Policy pending", "tone": "neutral", "triggeredRules": [],
            "summary": "Repository has not been scanned yet.",
        }
    triggered: List[str] = []
    severity = "pass"
    if pol["blockOnGatekeeperGap"] and int(posture.get("failedGatekeepersCount") or 0) > 0:
        triggered.append(f"{posture['failedGatekeepersCount']} gatekeeper gap(s) flagged by policy.")
        severity = "block"
    if float(sc) < pol["blockBelowScore"]:
        triggered.append(f"Score {float(sc):.2f} is below policy threshold {pol['blockBelowScore']:.2f}.")
        severity = "block"
    elif float(sc) < pol["holdBelowScore"]:
        triggered.append(f"Score {float(sc):.2f} is below policy hold margin {pol['holdBelowScore']:.2f}.")
        if severity != "block":
            severity = "hold"

    if pol["mode"] == "advisory":
        if triggered:
            return {"enabled": True, "mode": "advisory", "decision": "advisory", "label": "Policy advisory", "tone": "advisory", "triggeredRules": triggered, "summary": f"Advisory policy triggered ({len(triggered)} rule(s))."}
        return {"enabled": True, "mode": "advisory", "decision": "pass", "label": "Policy clear", "tone": "pass", "triggeredRules": [], "summary": "All advisory policy thresholds met."}

    labels = {"block": "Policy: Block", "hold": "Policy: Hold", "pass": "Policy: Pass"}
    return {
        "enabled": True, "mode": "enforced", "decision": severity,
        "label": labels[severity], "tone": severity, "triggeredRules": triggered,
        "summary": triggered[0] if triggered else "All enforced policy thresholds met.",
    }


def _match_items(pool: List[str], tokens: tuple[str, ...]) -> List[str]:
    return [item for item in pool if any(tok in item.lower() for tok in tokens)]


def build_tooling_posture(dossier: Dict[str, Any], repo_root: Optional[Path] = None) -> Dict[str, Any]:
    """Classifies traditional repo tooling under a Prescribe & Govern posture (no third-party execution)."""
    static_a = dossier.get("staticAnalysis") or {}
    analyzers = [a for a in (static_a.get("analyzers") or []) if isinstance(a, dict)]
    cfg_files = [str(a.get("configFile") or a.get("toolName") or "") for a in analyzers if a.get("configFile")]
    native_items = [str(a.get("toolName") or a.get("analyzerId") or "") for a in analyzers if any(k in str(a.get("analyzerId", "")).lower() for k in ("srp", "drift", "schema", "pep621"))]
    disc = dossier.get("discoverySetup") or {}
    target_dir = Path(repo_root).resolve() if repo_root else (Path(str(dossier.get("targetRepo"))).resolve() if dossier.get("targetRepo") else None)
    prof: Dict[str, Any] = {}
    extra_checks: List[str] = []
    if target_dir and target_dir.is_dir():
        try:
            prof = detect_repo_profile(target_dir)
        except OSError:
            prof = {}
        for rel in ("tsconfig.json", "src/portal/app/tsconfig.json", "tests/validate-drift.mjs", "rubrics/schema", ".pre-commit-config.yaml", "Makefile"):
            if (target_dir / rel).exists():
                extra_checks.append(rel)
    raw_pool = list(dict.fromkeys(cfg_files + [str(x) for x in (disc.get("staticAnalyzers") or disc.get("configFiles") or [])] + [str(x) for x in (prof.get("staticAnalyzers") or [])] + extra_checks))
    test_count = max(int(disc.get("testFilesCount") or 0), int(prof.get("testFilesCount") or 0))
    ops = dossier.get("liveOperationalEvidence") or dossier.get("operationalEvidence") or {}
    ci_ops = ops.get("ciActions") or {}
    ci_note = (
        f"Live CI evidence: {ci_ops['passRatePct']}% pass rate across {ci_ops.get('runsSampled', 0)} run(s) (latest: {ci_ops.get('latestConclusion')})."
        if ci_ops.get("passRatePct") is not None
        else "No live CI run telemetry attached yet; connect GitHub in Settings → Integrations."
    )

    linters = _match_items(raw_pool, ("ruff", "flake8", "pylint", "eslint", "biome", "prettier", "pyproject.toml", "setup.cfg"))
    sast = _match_items(raw_pool, ("mypy", "pyright", "tsconfig", "bandit", "semgrep", "codeql", "schema", "validate-drift"))
    ci_items = _match_items(raw_pool, (".github/workflows", "pre-commit", "makefile", "dockerfile", "docker-compose"))
    test_items = [f"{test_count} test file(s) discovered"] if test_count > 0 else _match_items(raw_pool, ("pytest", "vitest", "jest", "playwright"))

    categories = [
        {
            "id": "linters", "title": "Linters & Formatters", "role": "prescribe-and-govern",
            "status": "detected" if linters else "recommended",
            "detectedItems": linters[:6],
            "operationalNote": "Checked via config presence; run directly in repo CI/local dev.",
            "recommendedFreeTools": ["Ruff (Python)", "ESLint / Biome (JS/TS)", "Prettier"],
        },
        {
            "id": "testing", "title": "Automated Test Suites", "role": "prescribe-and-govern",
            "status": "detected" if test_items else "recommended",
            "detectedItems": test_items[:6],
            "operationalNote": "Scorecard tracks test presence & CI outcomes; does not execute your suite.",
            "recommendedFreeTools": ["Pytest / unittest", "Vitest / Jest", "Playwright"],
        },
        {
            "id": "sast", "title": "Static Analysis & Type Safety", "role": "prescribe-and-govern",
            "status": "detected" if sast else "recommended",
            "detectedItems": sast[:6],
            "operationalNote": "Recommended as repository posture criteria and CI gates.",
            "recommendedFreeTools": ["Mypy / Pyright", "TypeScript strict", "Bandit / Semgrep OSS"],
        },
        {
            "id": "ci_automation", "title": "CI & Automation Workflows", "role": "prescribe-and-govern",
            "status": "detected" if ci_items else ("partial" if ci_ops.get("passRatePct") is not None else "recommended"),
            "detectedItems": ci_items[:6],
            "operationalNote": ci_note,
            "recommendedFreeTools": ["GitHub Actions", "pre-commit hooks", "Dependabot"],
        },
        {
            "id": "scorecard_native", "title": "Agentic Scorecard Native Checks", "role": "executed-by-scorecard",
            "status": "detected",
            "detectedItems": native_items[:6] or ["SRP file-bound check", "AST complexity & cycle linter", "Rubric probe engine"],
            "operationalNote": "Executed directly by Agentic Scorecard during every scan (zero external deps).",
            "recommendedFreeTools": ["Built-in (Python stdlib)"],
        },
    ]
    return {
        "executionModel": "prescribe-and-govern",
        "executionNote": "Agentic Scorecard runs only its own deterministic & AI scoring. Traditional linters, tests, SAST, and CI pipelines are tracked as repo posture criteria and operational evidence — never executed on your behalf.",
        "detectedCategoriesCount": sum(1 for c in categories if c["status"] == "detected"),
        "totalCategories": len(categories),
        "categories": categories,
    }


def build_portfolio_posture_summary(repo_rows: List[Dict[str, Any]], decision_policy: Optional[Dict[str, Any]], reference_score: float = 6.5) -> Dict[str, Any]:
    """Aggregates factual portfolio posture and optional policy-trigger counts."""
    pol = normalize_decision_policy(decision_policy)
    merged = [float(r["mergedScore"]) for r in repo_rows if r.get("mergedScore") is not None]
    det = [float(r["deterministicScore"]) for r in repo_rows if r.get("deterministicScore") is not None]
    ai = [float(r["aiReviewScore"]) for r in repo_rows if r.get("aiReviewScore") is not None]
    on_target = sum(1 for r in repo_rows if (r.get("posture") or {}).get("status") in ("strong", "on_target"))
    below_ref = sum(1 for r in repo_rows if (r.get("posture") or {}).get("status") in ("near_target", "below_target", "gatekeeper_gaps"))
    gk_repos = sum(1 for r in repo_rows if int((r.get("posture") or {}).get("failedGatekeepersCount") or 0) > 0)
    triggered = sum(1 for r in repo_rows if (r.get("policyDecision") or {}).get("decision") in ("block", "hold", "advisory"))
    enforced_blocks = sum(1 for r in repo_rows if (r.get("policyDecision") or {}).get("decision") == "block")
    return {
        "referenceScore": round(float(reference_score), 2),
        "repoCount": len(repo_rows),
        "avgMergedScore": round(sum(merged) / len(merged), 2) if merged else None,
        "avgDeterministicScore": round(sum(det) / len(det), 2) if det else None,
        "avgAiReviewScore": round(sum(ai) / len(ai), 2) if ai else None,
        "aiReviewedCount": len(ai),
        "onTargetCount": on_target,
        "belowReferenceCount": below_ref,
        "gatekeeperGapReposCount": gk_repos,
        "highFindingsTotal": sum(int(r.get("highOrCriticalFindings") or 0) for r in repo_rows),
        "decisionPolicy": {**pol, "triggeredCount": triggered, "enforcedBlockCount": enforced_blocks},
    }


__all__ = [
    "DEFAULT_DECISION_POLICY",
    "build_observational_posture",
    "build_portfolio_posture_summary",
    "build_scoring_breakdown",
    "build_tooling_posture",
    "evaluate_companion_decision_policy",
    "normalize_decision_policy",
]
