"""Rubric-backed plain-language guidance engine for Findings & Collectors.

Explains for every finding and collector across all 179 criteria:
  - whyItMatters: practical impact in plain English
  - howItIsScored: exact 1-10 ranking model, weight, baseline vs advisory, repo score vs target
  - checkedSignals: explicit named signal checklist (met / missing / check) with concrete how-to
  - rankMilestones: current rank stage -> next milestone -> target rank from hydrated 1-10 slots
  - improvementPlan: ordered, concrete 3-5 step plan to improve the score
  - rubricUrl: direct link to `/policy/criteria/<criterionId>`
"""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_CATALOG_CACHE: Optional[Dict[str, Dict[str, Any]]] = None

_DOC_GOV_PREFIXES = (
    "ai.gov.", "prod.trace.", "prod.habits.", "cs.", "rel.sec.", "ux.dx.", "habits.cfg.", "habits.h",
)

# Each tuple: (label, match_keywords, detail, how_to)
_SIGNAL_GUIDES: Dict[str, List[Tuple[str, Tuple[str, ...], str, str]]] = {
    "ai.gov.agent-instructions-and-skills": [
        ("Root AI entrypoint file", ("root ai entrypoint", "agents.md", "claude.md", "copilot-instructions"), "Provides AGENTS.md, CLAUDE.md, GEMINI.md, or .github/copilot-instructions.md.", "Add a concise root AGENTS.md summarizing repo layout, goals, and key commands."),
        ("Modular skills, rules, or agent personas", ("modular skills", ".agents/skills", ".agents/rules", ".claude/skills"), "Scoped .agents/skills/*/SKILL.md or .agents/rules/*.md files for progressive disclosure.", "Create .agents/rules/ or .agents/skills/<name>/SKILL.md for recurring workflows."),
        ("Explicit forbidden actions & boundaries", ("forbidden actions", "boundaries", "boundary/forbidden"), "Clear rules stating what agents must never do (e.g., never push to main).", "Document explicit boundaries (branch-first PR-only, forbidden mutations, read-only rules) in AGENTS.md."),
        ("Runnable verification commands", ("runnable verification", "test/lint/build commands"), "Concrete CLI commands agents can run to verify edits before finishing.", "Embed exact test, lint, and build commands (e.g., pytest, npm test) inside AGENTS.md."),
        ("Session orientation & decision pointers", ("session orientation", "decision pointers", "adr/status"), "Links to architecture docs, ADRs, roadmap, or status guides.", "Link docs/FRAMEWORK_ARCHITECTURE.md, ADRs, and PR workflow guides from AGENTS.md."),
    ],
    "ai.gov.blind-replay-and-atomic-change-clarity": [
        ("PR template blind-replay fields", ("pr template", "blind-replay", "blast radius"), "PR template asks for Intent, Blast Radius, and Rollback Path.", "Add Intent, Blast Radius, and Rollback Path sections to .github/PULL_REQUEST_TEMPLATE.md."),
        ("Atomic commit scoping & clear intent", ("atomic commit", "recent git history", "conventional"), "Recent Git commits are focused (<= 12 non-generated files) with clear subjects.", "Keep commits single-intent with Conventional Commit subjects so diffs explain themselves."),
        ("Codified atomic-scoping & branch-first rules", ("codified atomic", "branch-first commit"), "Repo docs explicitly specify single-purpose atomic commits and PR-only merges.", "Document atomic scoping and branch-first PR workflow inside AGENTS.md or CONTRIBUTING.md."),
        ("Independent audit trail & decision record", ("audit trail", "changelog", "docs/adr"), "Maintained CHANGELOG.md, ADRs, or CI logs independent of chat transcripts.", "Maintain CHANGELOG.md, ADRs, or CI logs recording change rationale."),
    ],
    "ai.gov.developer-guardrails-and-review-process": [
        ("Branch-first / PR-only main protection", ("branch-first", "branch-protection", "main protection"), "Protects main from direct pushes via ruleset or documented PR-only policy.", "Add .github/branch-protection-ruleset.json and require PRs into main."),
        ("Structured review ownership & templates", ("review ownership", "codeowners", "issue_template"), "Defines CODEOWNERS plus PR/issue templates for consistent review.", "Add .github/CODEOWNERS, PR template, and CONTRIBUTING.md review checklist."),
        ("Human-in-the-loop stop/review gates", ("human-in-the-loop", "stop/review", "irreversibility"), "Explicit checkpoints requiring human approval before destructive or irreversible steps.", "Add explicit stop-and-review rules and approval gates to AGENTS.md."),
        ("Automated pre-merge & pre-commit gates", ("pre-merge", "pre-commit", ".github/workflows"), "CI workflows paired with automated tests or pre-commit hooks.", "Configure .github/workflows/ CI checks running tests and linters on every PR."),
    ],
    "eng.solid.minimal-footprint-and-parsimony": [
        ("Compact executable module sizes", ("oversized", "line", "footprint"), "Keeps source modules lean instead of sprawling monoliths.", "Split large modules into small, cohesive single-purpose helpers."),
        ("Minimal third-party dependency surface", ("dependency", "dependencies", "bloat"), "Avoids unnecessary runtime packages in favor of standard libraries.", "Audit manifests and prune unused or trivial runtime dependencies."),
        ("Small atomic commit/PR diffs", ("commit", "diff", "atomic"), "Recent changes stay focused rather than bundling unrelated edits.", "Keep each PR focused on one change set and delete dead code alongside edits."),
    ],
    "prod.trace.adr-guides-and-dev-playbook": [
        ("Numbered ADR decision log", ("adr", "decision", "decisions"), "Captures architectural trade-offs in docs/adr/ or decision docs.", "Add a docs/adr/ directory with a short template for recording key choices."),
        ("Developer & agent playbook", ("agents.md", "contributing", "guide", "playbook"), "Clear setup, coding, testing, and review guides checked into the repo.", "Maintain CONTRIBUTING.md and AGENTS.md with exact workflow and test steps."),
        ("PR & issue traceability templates", ("template", "pull_request", "issue"), "Standardizes linking changes back to issues, intent, and rollout notes.", "Add .github/PULL_REQUEST_TEMPLATE.md linking intent, verification, and rollback."),
    ],
    "qual.testing.behavioral-vs-ephemeral-tests": [
        ("Durable behavioral / E2E tests", ("behavioral", "e2e", "integration"), "Tests assert end-to-end user or API contracts rather than internal details.", "Add API, CLI, or E2E behavioral smoke tests covering core product flows."),
        ("Balanced unit vs system coverage", ("test files", "ratio", "unit"), "Pairs fast unit guidance tests with lasting system-level specs.", "Promote critical happy/failure paths into durable contract tests."),
        ("Low mock density / refactor resilience", ("mock", "brittle"), "Avoids mock-heavy tests that break on safe internal refactors.", "Assert observable outputs instead of mocking internal helper calls."),
    ],
    "ux.dx.collaboration-and-extensibility-readiness": [
        ("Contributor guide (CONTRIBUTING.md)", ("contributing", "onboarding"), "Documents local setup, branching, testing, and PR expectations.", "Add CONTRIBUTING.md covering setup, tests, and PR workflow."),
        ("Ownership map (CODEOWNERS)", ("codeowners", "ownership"), "Clarifies who reviews each module or subsystem.", "Add .github/CODEOWNERS mapping core directories to maintainers."),
        ("Runnable extension examples", ("examples", "extension", "plugin"), "Ships runnable examples showing how to extend or integrate safely.", "Add a minimal examples/ directory verified by CI."),
    ],
    "rel.persist.scalability-robustness-and-dr": [
        ("Atomic state writes", ("atomic", "os.replace", "mkstemp", "renamesync"), "Persists critical state via temp file + atomic rename.", "Write state files to a temp file and atomically replace to prevent corruption."),
        ("Health & readiness endpoint", ("health", "readiness"), "Exposes `/health` or readiness check for monitoring and orchestration.", "Add a lightweight health/readiness endpoint or CLI self-check."),
        ("Containerized reproducible runtime", ("docker", "compose", "container"), "Ships Dockerfile/Compose setup for isolated scaling and recovery.", "Add a reproducible Dockerfile or Compose configuration for safe deployments."),
        ("Recovery & architecture docs", ("recovery", "architecture", "readme"), "Documents backup, restore, and scaling procedures.", "Document backup/restore and rollback steps in docs/RECOVERY.md."),
    ],
    "rel.obs.enterprise-supportability-and-siem": [
        ("Structured JSONL / SIEM export", ("siem", "jsonl", "cef"), "Emits secret-free structured audit events ready for SIEM ingestion.", "Emit redacted JSONL/webhook audit events compatible with SIEM collectors."),
        ("Audit & provenance correlation", ("provenance", "audit", "correlation"), "Links actions and scans via stable IDs for end-to-end traceability.", "Attach correlation/run IDs to key mutations and diagnostic records."),
        ("Security & support guide", ("security.md", "support.md"), "Documents vulnerability reporting, triage contacts, and support scope.", "Add SECURITY.md with contact details and triage guidance."),
    ],
}

_ZERO_MET_RE = re.compile(r"\bverified\s+0/\d+\b", re.IGNORECASE)
_CLEAN_TICK_RE = re.compile(r"`([^`]*)`")


def _clean(raw: Any) -> str:
    return _CLEAN_TICK_RE.sub(r"\1", str(raw or "")).strip()


def is_doc_or_governance_rule(rule_id: str) -> bool:
    """True for lightweight doc/config/instruction/guardrail criteria (never 'Complete rewrite')."""
    rid = str(rule_id or "").strip().lower()
    return any(rid.startswith(p) for p in _DOC_GOV_PREFIXES)


def _load_criterion_catalog() -> Dict[str, Dict[str, Any]]:
    global _CATALOG_CACHE
    if _CATALOG_CACHE is not None:
        return _CATALOG_CACHE
    catalog: Dict[str, Dict[str, Any]] = {}
    try:
        from .rubric_store import RubricStore
        root = Path(__file__).resolve().parents[3]
        if (root / "rubrics" / "registry.yaml").is_file():
            pack = RubricStore(root).load_tier_pack("full-catalog", use_disk_cache=True)
            for disc in pack.get("disciplines") or []:
                for dom in disc.get("domains") or []:
                    for cat in dom.get("categories") or []:
                        for cr in cat.get("criteria") or []:
                            cid = str(cr.get("id") or "").strip()
                            if cid:
                                catalog[cid] = cr
    except Exception:
        catalog = {}
    _CATALOG_CACHE = catalog
    return catalog


def _resolve_signals(rkey: str, cr: Dict[str, Any], evidence: List[str], detractors: List[str]) -> List[Dict[str, str]]:
    ev_lines = [str(e or "") for e in evidence]
    det_lines = [str(d or "") for d in detractors]
    all_text = "\n".join(ev_lines + det_lines).lower()
    zero_met = bool(_ZERO_MET_RE.search(all_text))

    guide = _SIGNAL_GUIDES.get(rkey)
    if guide:
        out: List[Dict[str, str]] = []
        for label, keywords, detail, how_to in guide:
            status = "check"
            matched_line = ""
            if zero_met:
                status = "missing"
            else:
                for ln in ev_lines:
                    low = ln.lower()
                    if any(kw in low for kw in keywords):
                        if "[missing]" in low or low.startswith("missing "):
                            status, matched_line = "missing", _clean(ln)
                            break
                        if "[met]" in low or low.startswith("found ") or "verified" in low:
                            status, matched_line = "met", _clean(ln)
                            break
                if status == "check":
                    for ln in det_lines:
                        low = ln.lower()
                        if any(kw in low for kw in keywords) and ("missing" in low or "no " in low or "lack" in low):
                            status, matched_line = "missing", _clean(ln)
                            break
            out.append({
                "label": label,
                "status": status,
                "detail": matched_line or detail,
                "howTo": how_to,
            })
        return out

    methods = [_clean(m) for m in (cr.get("evaluationMethods") or []) if _clean(m)]
    if methods:
        return [{"label": m[:96], "status": "check", "detail": m, "howTo": ""} for m in methods[:4]]
    tier_ev = cr.get("tierEvaluation") if isinstance(cr.get("tierEvaluation"), dict) else {}
    return [
        {"label": f"{t.title()} tier check", "status": "check", "detail": _clean(tier_ev[t]), "howTo": ""}
        for t in ("lite", "standard", "comprehensive")
        if tier_ev.get(t)
    ][:3]


def _build_milestones(cr: Dict[str, Any], score: Optional[float], target: Optional[float]) -> Optional[Dict[str, Any]]:
    slots = [s for s in (cr.get("rubricSlots") or []) if isinstance(s, dict)]
    if not slots:
        return None
    by_rank = {int(s.get("rank") or s.get("score") or 0): s for s in slots}
    cur_rk = max(1, min(10, int(round(score)))) if score is not None else 1
    nxt_rk = min(10, cur_rk + 1) if score is not None else 5
    tgt_rk = max(1, min(10, int(math.ceil(target)))) if target is not None else min(10, max(7, cur_rk + 1))
    pick = lambda rk: by_rank.get(rk) or {}
    cur_s, nxt_s, tgt_s = pick(cur_rk), pick(nxt_rk), pick(tgt_rk)
    # Find next populated slot if nxt_rk is intentionally blank.
    if nxt_s.get("isBlank"):
        for r in range(nxt_rk + 1, 11):
            cand = by_rank.get(r)
            if cand and not cand.get("isBlank"):
                nxt_rk, nxt_s = r, cand
                break
    return {
        "currentRank": cur_rk,
        "currentStage": str(cur_s.get("stage") or cur_s.get("label") or f"Rank {cur_rk}"),
        "nextRank": nxt_rk,
        "nextStage": str(nxt_s.get("stage") or nxt_s.get("label") or f"Rank {nxt_rk}"),
        "nextSummary": str(nxt_s.get("summary") or nxt_s.get("expectation") or ""),
        "nextHowTo": str(nxt_s.get("howTo") or ""),
        "targetRank": tgt_rk,
        "targetStage": str(tgt_s.get("stage") or tgt_s.get("label") or f"Rank {tgt_rk}"),
        "targetSummary": str(tgt_s.get("summary") or tgt_s.get("expectation") or ""),
    }


def build_finding_guidance(finding: Dict[str, Any]) -> Dict[str, Any]:
    """Builds structured rubric-backed guidance for a single normalized finding."""
    rkey = str(finding.get("criterionId") or finding.get("ruleId") or "").split(" (", 1)[0].strip()
    cr = _load_criterion_catalog().get(rkey) or {}
    plain = finding.get("plainSummary") or {}
    sc = finding.get("score")
    tgt = finding.get("targetScore")
    weight = float(cr.get("weight") or 1.0)
    is_gk = finding.get("type") == "required_check" or bool(cr.get("isGatekeeper"))
    mode_lbl = "required baseline check" if is_gk else "advisory governance criterion"
    milestones = _build_milestones(cr, float(sc) if sc is not None else None, float(tgt) if tgt is not None else None)

    ev_lines = [str(x) for x in (finding.get("evidence") or [])]
    det_lines = [e for e in ev_lines if e.lower().startswith("missing ") or "[missing]" in e.lower()]
    signals = _resolve_signals(rkey, cr, ev_lines, det_lines)

    met_cnt = sum(1 for s in signals if s["status"] == "met")
    sig_note = f" Checked {len(signals)} signal(s) ({met_cnt} met, {sum(1 for s in signals if s['status'] == 'missing')} missing)." if signals else ""
    sc_part = f"Scored {float(sc):.2f}/10 vs target {float(tgt):.2f}" if (sc is not None and tgt is not None) else "Tracked on a 1–10 maturity ladder"
    ms_part = f" Currently at Rank {milestones['currentRank']} ({milestones['currentStage']}); next milestone is Rank {milestones['nextRank']} ({milestones['nextStage']})." if milestones else ""
    how_scored = f"{sc_part} ({mode_lbl}, weight {weight:.1f}).{sig_note}{ms_part}"

    # Build deduplicated 3-5 step improvement plan
    candidates: List[str] = []
    for st in (finding.get("nextSteps") or []):
        candidates.append(_clean(st))
    for s in signals:
        if s["status"] == "missing" and s.get("howTo"):
            candidates.append(s["howTo"])
    for pb in (cr.get("improvementPlaybook") or []):
        candidates.append(_clean(pb))
    if plain.get("whatToDo"):
        candidates.append(_clean(plain["whatToDo"]))
    plan: List[str] = []
    seen = set()
    for step in candidates:
        k = step.lower()[:60]
        if step and k not in seen and "remediate gatekeeper" not in k:
            seen.add(k)
            plan.append(step)
        if len(plan) >= 5:
            break

    return {
        "whyItMatters": str(plain.get("whyItMatters") or "Closing this gap improves repository reliability, clarity, and governance readiness."),
        "howItIsScored": how_scored,
        "checkedSignals": signals,
        "rankMilestones": milestones,
        "improvementPlan": plan,
        "rubricUrl": f"/policy/criteria/{rkey}" if rkey in _load_criterion_catalog() else "",
    }


def build_collector_guidance(sample: Dict[str, Any], members: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Floats rubric-backed guidance up onto a Collector, summarizing score range across repos."""
    base = dict(sample.get("guidance") or build_finding_guidance(sample))
    scores = [float(m["score"]) for m in members if m.get("score") is not None]
    targets = [float(m["targetScore"]) for m in members if m.get("targetScore") is not None]
    if scores and len(members) > 1:
        lo, hi = min(scores), max(scores)
        tgt = max(targets) if targets else None
        range_txt = f"{lo:.2f}–{hi:.2f}/10" if hi - lo >= 0.01 else f"{lo:.2f}/10"
        tgt_txt = f" (target {tgt:.2f})" if tgt is not None else ""
        tail = base["howItIsScored"].split(". ", 1)[1] if ". " in base.get("howItIsScored", "") else ""
        base["howItIsScored"] = f"Scores across {len(members)} items range {range_txt}{tgt_txt}. {tail}".strip()
    return base


__all__ = ["build_collector_guidance", "build_finding_guidance", "is_doc_or_governance_rule"]
