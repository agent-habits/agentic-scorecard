"""Graduated repo-readiness & configuration probes for Agent Habits H5 & H7.

Scores whether a repository *considers, plans, configures, and enables* Habit 5
(System Outcomes) and Habit 7 (Visible Accountability) even before live external
operational telemetry is connected. Caps readiness at 8.5 / 10 because runtime
outcome/audit proof lives separately in `external-operational` criteria.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Tuple

from .repo_config import is_self_repo

_TIER_SCORES = (3.6, 5.0, 6.4, 7.6, 8.5)
_STAGE_LABELS = (
    "not configured yet",
    "considered / planned",
    "configured / templated",
    "CI-backed readiness",
    "full repo readiness (ops feed optional for 9+)",
)


def _exists(root: Path, *parts: str) -> bool:
    return root.joinpath(*parts).exists()


def _glob_any(root: Path, rel_dir: str, patterns: Tuple[str, ...]) -> List[str]:
    base = root / rel_dir
    if not base.is_dir():
        return []
    hits: List[str] = []
    for pat in patterns:
        for p in sorted(base.glob(pat)):
            if p.is_file():
                hits.append(str(p.relative_to(root)).replace("\\", "/"))
            if len(hits) >= 4:
                return hits
    return hits


def _build_eval(signals: List[Tuple[str, bool, str, str]], extra_note: str = "") -> Dict[str, Any]:
    met = sum(1 for _, ok, _, _ in signals if ok)
    score = _TIER_SCORES[min(met, 4)]
    ev = [f"Repo readiness: {met}/{len(signals)} signals ({_STAGE_LABELS[min(met, 4)]})."]
    dets: List[Dict[str, Any]] = []
    nxts: List[Dict[str, Any]] = []
    for label, ok, found_detail, missing_action in signals:
        if ok:
            ev.append(f"Found {label}: {found_detail}.")
        else:
            dets.append({"severity": "medium" if met <= 1 else "minor", "issue": f"Missing {label}.", "impactPoints": round((9.0 - score) / max(1, len(signals) - met), 2)})
            nxts.append({"action": missing_action, "expectedDelta": 0.9 if met < 3 else 0.5, "targetScore": min(9.0, score + 1.0)})
    if extra_note:
        dets.append({"severity": "info", "issue": extra_note, "impactPoints": 0.0})
    if not nxts:
        nxts.append({"action": "Connect live operational telemetry in Settings → Integrations to push beyond 8.5 repo readiness.", "expectedDelta": round(10.0 - score, 2), "targetScore": 9.5})
    return {"score": score, "evidence": ev, "detractors": dets, "nextSteps": nxts}


def _check_h5_signals(root: Path) -> List[Tuple[str, bool, str, str]]:
    plan_hits = [p for p in ("AGENTS.md", "CLAUDE.md", ".agents", "CONTRIBUTING.md", "README.md") if _exists(root, p)]
    doc_hits = _glob_any(root, "docs", ("*SLO*", "*slo*", "*runbook*", "*RUNBOOK*", "*ARCHITECTURE*", "*ALIGNMENT*", "*adr*/*"))
    tpl_hits = [p for p in (".github/PULL_REQUEST_TEMPLATE.md", ".github/pull_request_template.md", ".github/ISSUE_TEMPLATE") if _exists(root, *p.split("/"))]
    cfg_hits = [p for p in ("agentic-scorecard.config.json", "repo-score.config.json", ".repo-score.json", "docs/templates/operational", ".scorecard") if _exists(root, *p.split("/"))]
    ci_hits = _glob_any(root, ".github/workflows", ("*.yml", "*.yaml"))
    if _exists(root, ".gitlab-ci.yml"):
        ci_hits.append(".gitlab-ci.yml")
    test_hits = [d for d in ("tests", "test", "e2e", "spec") if _exists(root, d)]
    return [
        (
            "outcome & handoff planning docs",
            bool(plan_hits and (len(plan_hits) >= 2 or doc_hits)),
            ", ".join((plan_hits + doc_hits)[:4]),
            "Add outcome & handoff expectations in `AGENTS.md`, `CONTRIBUTING.md`, or `docs/` architecture notes.",
        ),
        (
            "PR / issue handoff templates",
            bool(tpl_hits),
            ", ".join(tpl_hits[:3]),
            "Add `.github/PULL_REQUEST_TEMPLATE.md` capturing verification, risk, and handoff notes.",
        ),
        (
            "outcome / governance configuration",
            bool(cfg_hits),
            ", ".join(cfg_hits[:3]),
            "Add `agentic-scorecard.config.json` (or `docs/templates/operational/`) defining quality & outcome thresholds.",
        ),
        (
            "automated CI & test health checks",
            bool(ci_hits and test_hits),
            ", ".join((ci_hits[:2] + test_hits[:2])),
            "Add automated test/health workflows under `.github/workflows/` paired with a `tests/` directory.",
        ),
    ]


def _check_h7_signals(root: Path) -> List[Tuple[str, bool, str, str]]:
    own_hits = [p for p in ("CODEOWNERS", ".github/CODEOWNERS", "MAINTAINERS", "SECURITY.md", "CONTRIBUTING.md", ".github/branch-protection-ruleset.json") if _exists(root, *p.split("/"))]
    trace_hits = [p for p in ("CHANGELOG.md", "docs/adr", "docs/decisions", "docs/VISION_AND_ORIGIN.md", "AGENTS.md", ".agents") if _exists(root, *p.split("/"))]
    audit_hits = [p for p in ("docs/templates/operational", "rubrics/evaluation-plan.lock.yaml", ".repo-scoring/reports/assessment-provenance.ledger.json") if _exists(root, *p.split("/"))]
    audit_mods = _glob_any(root, "src", ("**/*audit*.py", "**/*provenance*.py", "**/*siem*.py", "**/*logger*.ts", "**/*logger*.js"))
    ci_hits = _glob_any(root, ".github/workflows", ("*.yml", "*.yaml"))
    if _exists(root, ".gitlab-ci.yml"):
        ci_hits.append(".gitlab-ci.yml")
    return [
        (
            "explicit ownership & boundaries",
            bool(own_hits),
            ", ".join(own_hits[:3]),
            "Add `.github/CODEOWNERS`, `SECURITY.md`, or `CONTRIBUTING.md` establishing explicit ownership.",
        ),
        (
            "decision & change traceability",
            bool(trace_hits and (len(trace_hits) >= 2 or _exists(root, "CHANGELOG.md"))),
            ", ".join(trace_hits[:3]),
            "Maintain `CHANGELOG.md` and decision records (`docs/adr/` or `AGENTS.md` governance rules).",
        ),
        (
            "audit / provenance / logging hooks",
            bool(audit_hits or audit_mods),
            ", ".join((audit_hits + audit_mods)[:3]),
            "Configure structured audit logging, provenance ledgers, or `docs/templates/operational/` hooks.",
        ),
        (
            "CI accountability workflow trail",
            bool(ci_hits),
            ", ".join(ci_hits[:2]),
            "Add `.github/workflows/` CI checks so changes leave an auditable pass/fail record.",
        ),
    ]


def evaluate_habit_readiness_probes(target_dir: str | Path) -> Dict[str, Dict[str, Any]]:
    """Evaluates graduated H5 & H7 config/planning readiness probes for any repo."""
    root = Path(target_dir).resolve()
    h5_sigs = _check_h5_signals(root)
    h7_sigs = _check_h7_signals(root)
    out: Dict[str, Dict[str, Any]] = {
        "habits.h5.outcome-config-and-planning": _build_eval(
            h5_sigs,
            extra_note="Live runtime outcome & rollback telemetry is tracked separately under external-operational evidence.",
        ),
        "habits.h7.accountability-config-and-planning": _build_eval(
            h7_sigs,
            extra_note="Live production decision traces & incident ownership are tracked separately under external-operational evidence.",
        ),
    }
    if not is_self_repo(root):
        h5_met = sum(1 for _, ok, _, _ in h5_sigs if ok)
        handoff_sc = {0: 4.8, 1: 5.8, 2: 6.8, 3: 7.5, 4: 8.1}[min(h5_met, 4)]
        out["habits.h5.system-health-and-handoff-clarity"] = {
            "score": handoff_sc,
            "evidence": [f"Evaluated handoff clarity across {h5_met}/4 repo readiness signals (docs, templates, configs, CI)."],
            "detractors": [] if h5_met >= 3 else [{"severity": "minor", "issue": "Missing handoff templates or CI health gates for clean cross-team handoffs.", "impactPoints": round(8.5 - handoff_sc, 2)}],
            "nextSteps": [] if h5_met >= 4 else [{"action": "Add PR handoff checklists, clear README/docs, and automated CI checks.", "expectedDelta": round(8.5 - handoff_sc, 2), "targetScore": 8.5}],
        }
    return out


__all__ = ["evaluate_habit_readiness_probes"]
