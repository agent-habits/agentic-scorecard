"""Plain-language finding translator & legacy self-referential title sanitizer.

Translates technical rubric IDs, gatekeeper messages, and legacy scoring jargon
stored in older report JSONs into simple, repo-focused explanations answering:
  - What we found (factual observation in the target repository)
  - Why it matters (practical implication for developers/users)
  - What to do (concrete next step)
"""

from __future__ import annotations

import re
from typing import Any, Dict, Tuple

CLEAN_CRITERION_TITLES: Dict[str, str] = {
    "rel.obs.actionable-diagnostics": "Actionable Error Diagnostics & Structured Logging",
    "rel.sec.boundary-and-secret-hygiene": "Secret Hygiene, Permission Boundaries & Safe Defaults",
    "qual.drift.version-and-artifact-sync": "Version Synchronization & Build Artifact Drift Checks",
    "prod.habits.self-scoring-dogfooding": "Continuous Automated Quality & CI Verification Gate",
    "ai.eval.adversarial-anti-inflation-calibration": "Adversarial Evaluation & Calibration Rigor",
    "ai.gov.agent-instructions-and-skills": "AI Operating Instructions, Skills & Rules",
    "ai.gov.blind-replay-and-atomic-change-clarity": "Blind-Replay Change Clarity & Atomic Rollback",
    "ai.gov.developer-guardrails-and-review-process": "Developer Guardrails & Pre-Merge Review Process",
    "dataml.eval.slice-fairness-and-calibration": "Slice Fairness & Model Calibration",
}

CLEAN_DOMAIN_TITLES: Dict[str, str] = {
    "rel.observability-and-trends": "Observability, Logging & Regression Monitoring",
    "ai.evals-and-orchestration": "Model Evaluation, Calibration & Orchestration",
}

_PREFIX_PLAIN_GUIDE: Tuple[Tuple[str, str, str], ...] = (
    (
        "rel.obs.actionable-diagnostics",
        "When errors lack clear messages, context, or structured logs, bugs and runtime failures take much longer to diagnose and fix.",
        "Add structured error logging with clear failure messages and context, and document common troubleshooting steps.",
    ),
    (
        "rel.obs.",
        "Without visibility into errors, latency, and regressions, problems tend to reach users before the team notices.",
        "Add structured logging, error context, and regression monitoring for key workflows and runtime paths.",
    ),
    (
        "rel.sec.",
        "Missing secret hygiene or loose permission boundaries increases the risk of accidental credential leaks or unintended changes.",
        "Keep secrets in git-ignored `.env` files with a `.env.example`, document security practices in `SECURITY.md`, and run secret scanning in CI.",
    ),
    (
        "eng.solid.srp",
        "Very large files mix unrelated concerns, making changes harder to review, test, and maintain safely.",
        "Split oversized modules into smaller, focused files with one clear responsibility each.",
    ),
    (
        "eng.solid.",
        "Tight coupling and mixed responsibilities slow down changes and make regressions more likely.",
        "Separate core logic from I/O, framework handlers, and UI state into modular helpers.",
    ),
    (
        "eng.schemas.",
        "Without validated schemas, invalid data or breaking API changes can slip through silently.",
        "Define formal schemas or strict types for inputs, outputs, and stored records, and validate them in tests.",
    ),
    (
        "eng.perf.",
        "Unbounded complexity or missing performance checks can cause slow builds, sluggish UI, or memory spikes over time.",
        "Break up overly complex functions and add lightweight performance or bundle-size checks.",
    ),
    (
        "qual.testing.",
        "Thin or missing automated tests make it harder to catch bugs before changes ship.",
        "Add focused unit and integration tests covering core behavior, edge cases, and failure paths.",
    ),
    (
        "qual.drift.",
        "Out-of-sync versions, configs, or generated files cause confusing bugs and broken releases.",
        "Keep package versions and generated artifacts aligned using one automated consistency check in CI.",
    ),
    (
        "qual.static.",
        "Unchecked code issues, import cycles, or complexity hotspots make bugs harder to spot early.",
        "Enable automated linters and type checks in CI and resolve flagged complexity or cycle issues.",
    ),
    (
        "prod.habits.",
        "Without automated quality gates in CI, regressions can silently slip into the main branch.",
        "Add a required CI workflow that runs your tests, lint checks, and build verification on every pull request.",
    ),
    (
        "prod.",
        "Unclear goals, missing decision notes, or weak workflow guardrails slow down collaboration.",
        "Document key architectural decisions and link changes to concise specs or pull request checklists.",
    ),
    (
        "ux.",
        "Poor usability, missing accessibility checks, or unclear setup friction frustrates users and contributors.",
        "Clarify user-facing copy, organize docs clearly, and add basic accessibility and setup checks.",
    ),
    (
        "ai.gov.blind-replay",
        "When commits bundle unrelated edits or omit blast radius and rollback notes, reviewers cannot understand or revert a change without opening chat/prompt history.",
        "Keep commits atomic (one intent, <= 12 files) with clear subjects, and include Intent, Blast Radius, and Rollback Path sections in `.github/PULL_REQUEST_TEMPLATE.md`.",
    ),
    (
        "ai.gov.developer-guardrails",
        "Without branch protection, review ownership, and human stop-and-review gates, destructive or unverified changes can land straight on the main branch.",
        "Enforce branch-first PR-only merges, add `CODEOWNERS` and PR/issue templates, require human review before destructive actions, and wire CI verification.",
    ),
    (
        "ai.gov.agent-instructions",
        "Empty or missing AI instruction files force coding agents to guess repo conventions, boundaries, and test commands.",
        "Add concrete boundaries, runnable test/lint commands, and session orientation links in `AGENTS.md`, plus modular `.agents/skills/*/SKILL.md` and `.agents/rules/*.md`.",
    ),
    (
        "ai.",
        "Unclear AI guardrails or missing evaluation checks make automated or model-driven behavior harder to trust.",
        "Document agent/AI instructions, constrain permissions, and add repeatable evaluation checks for model behavior.",
    ),
    (
        "habits.",
        "Missing workflow guardrails make automated contributors less predictable and harder to review.",
        "Add clear repository instructions, explicit permission boundaries, and automated CI verification.",
    ),
    (
        "fin.",
        "Heavy builds, bloated bundles, or unbudgeted compute increase maintenance and operating costs.",
        "Trim unused assets/dependencies and run fast checks before heavier CI jobs.",
    ),
    (
        "cs.",
        "Sparse onboarding, troubleshooting, or release docs create avoidable friction for users and maintainers.",
        "Add a concise quickstart, troubleshooting notes, and clear examples for common tasks.",
    ),
)

_GK_PREFIX_RE = re.compile(r"^Required check failed:\s*", re.IGNORECASE)
_GK_TRAIL_RE = re.compile(r"\s*\([^)]*\):\s*scored\s+[\d.]+\s*<\s*required\s+[\d.]+\s*$", re.IGNORECASE)
_RULE_EXTRACT_RE = re.compile(r"^([a-z][a-z0-9_.-]+)")


def _clean_text(raw: Any) -> str:
    return re.sub(r"`([^`]*)`", r"\1", str(raw or "")).strip()


def _extract_rule_key(finding: Dict[str, Any]) -> str:
    cid = str(finding.get("criterionId") or "").strip()
    if cid:
        return cid
    raw = str(finding.get("ruleId") or "").strip()
    m = _RULE_EXTRACT_RE.match(raw)
    return m.group(1) if m else raw


def _is_tautological(text: str) -> bool:
    low = text.lower()
    return (
        not text
        or "failed the minimum passing bar" in low
        or "remediate gatekeeper" in low
        or low.startswith("improve `")
        or "actionable detractors, evidence citations" in low
    )


def sanitize_finding_titles(finding: Dict[str, Any]) -> None:
    """Replaces legacy self-referential rubric titles in saved reports with clean repo-facing titles."""
    rkey = _extract_rule_key(finding)
    if rkey in CLEAN_CRITERION_TITLES:
        finding["title"] = CLEAN_CRITERION_TITLES[rkey]
    else:
        raw_t = str(finding.get("title") or "")
        cleaned = _GK_TRAIL_RE.sub("", _GK_PREFIX_RE.sub("", raw_t)).strip()
        if cleaned and cleaned != raw_t:
            finding["title"] = CLEAN_CRITERION_TITLES.get(cleaned, cleaned)
    dom_id = str(finding.get("domainId") or "")
    if dom_id in CLEAN_DOMAIN_TITLES:
        finding["domainTitle"] = CLEAN_DOMAIN_TITLES[dom_id]
    if finding.get("title"):
        finding["title"] = _clean_text(finding["title"])


def _guide_for(rule_key: str, ftype: str) -> Tuple[str, str]:
    for prefix, why, todo in _PREFIX_PLAIN_GUIDE:
        if rule_key.startswith(prefix):
            return why, todo
    if ftype == "component_anomaly":
        return (
            "Inconsistent folder or component structure can hide missing tests, docs, or misaligned checks.",
            "Review the flagged directory and either add the missing setup or exclude generated/vendor paths in config.",
        )
    if ftype == "structural_lint":
        return (
            "Code-size, syntax, or static-lint violations raise maintenance risk and can cause subtle bugs.",
            "Open the flagged file and fix the reported lint or module-size issue, then re-run checks.",
        )
    if ftype == "operational_gap":
        return (
            "Without live operational signals (CI runs, PRs, alerts), repo health relies only on static snapshots.",
            "Connect the matching operational feed (such as GitHub Actions in Settings -> Integrations) to track real runtime health.",
        )
    return (
        "This gap lowers repository reliability, clarity, or maintainability compared with best-practice baselines.",
        "Review the evidence listed below and address the specific file or configuration gap in the repository.",
    )


def build_plain_finding_summary(finding: Dict[str, Any]) -> Dict[str, str]:
    """Produces a crisp plain-English summary: headline, whatWeFound, whyItMatters, whatToDo."""
    repo = str(finding.get("repo") or "this repository")
    ftype = str(finding.get("type") or "")
    rkey = _extract_rule_key(finding)
    headline = CLEAN_CRITERION_TITLES.get(rkey) or _clean_text(finding.get("title") or rkey)
    why, fallback_todo = _guide_for(rkey, ftype)

    ev_list = [_clean_text(e) for e in (finding.get("evidence") or []) if not _is_tautological(_clean_text(e))]
    sc, tgt = finding.get("score"), finding.get("targetScore")
    lead = f"In {repo}, {headline.lower()} scored {float(sc):.2f}/10 (target {float(tgt):.2f})." if (sc is not None and tgt is not None and float(tgt) > 0) else f"Issue spotted in {repo}: {headline}."
    if ftype in ("component_anomaly", "structural_lint") and finding.get("path"):
        lead = f"In {repo} ({finding['path']}), {headline}."
    detail = f" {ev_list[0]}" if ev_list else ""
    what_we_found = (lead + detail).strip()

    raw_rem = _clean_text(finding.get("remediation") or "")
    what_to_do = fallback_todo if _is_tautological(raw_rem) else raw_rem
    return {
        "headline": headline,
        "whatWeFound": what_we_found,
        "whyItMatters": why,
        "whatToDo": what_to_do,
    }


__all__ = ["CLEAN_CRITERION_TITLES", "CLEAN_DOMAIN_TITLES", "build_plain_finding_summary", "sanitize_finding_titles"]
