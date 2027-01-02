"""
Multi-Discipline Rubric Corpus & Tier Experience Auditor.

Audits all 30 disciplines compiled from `rubrics/disciplines/` corpus for
criteria specificity, probe linkage, 10-slot anchors, industry playbooks, and
strict tier monotonicity across `lite`, `standard`, `comprehensive`, and `full-catalog`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from .rubric_compiler import compile_rubrics_from_source


def _criteria_in(pack: Dict[str, Any]) -> List[Dict[str, Any]]:
    return [
        cr
        for d in pack.get("disciplines") or []
        for dom in d.get("domains") or []
        for cat in dom.get("categories") or []
        for cr in cat.get("criteria") or []
    ]


def audit_rubric_corpus_and_tiers(repo_root: str | Path = ".") -> Dict[str, Any]:
    """Audits all 30 disciplines, criterion depth, and 4-tier progression."""
    root = Path(repo_root).resolve()
    compiled = compile_rubrics_from_source(root, write_presets=False)
    lite_c = _criteria_in(compiled["litePack"])
    std_c = _criteria_in(compiled["standardPack"])
    comp_c = _criteria_in(compiled["comprehensivePack"])
    full_c = _criteria_in(compiled["fullCatalogPack"])

    full_discs = compiled["fullCatalogPack"].get("disciplines") or []
    disc_gaps: List[Dict[str, Any]] = []
    crit_gaps: List[Dict[str, Any]] = []
    per_disc: List[Dict[str, Any]] = []

    req_disc_fields = (
        "persona", "docsToFollow", "bestPractices",
        "industryStandards", "improvementPlaybook", "actionItemTemplates", "agentInstructions",
    )

    for disc in full_discs:
        did = disc["id"]
        missing_d = [f for f in req_disc_fields if not disc.get(f)]
        if not ((disc.get("persona") or {}).get("role")):
            missing_d.append("persona.role")
        if missing_d:
            disc_gaps.append({"disciplineId": did, "missingFields": sorted(set(missing_d))})

        d_crits = [cr for dom in disc.get("domains") or [] for cat in dom.get("categories") or [] for cr in cat.get("criteria") or []]
        for cr in d_crits:
            miss_c: List[str] = []
            if not cr.get("probeId"):
                miss_c.append("probeId")
            if not ((cr.get("tierEvaluation") or {}).get("comprehensive")):
                miss_c.append("tierEvaluation.comprehensive")
            if len(cr.get("rubricSlots") or []) != 10:
                miss_c.append("rubricSlots(10)")
            if not cr.get("bestPractices"):
                miss_c.append("bestPractices")
            if not cr.get("industryStandards"):
                miss_c.append("industryStandards")
            if not cr.get("improvementPlaybook"):
                miss_c.append("improvementPlaybook")
            if miss_c:
                crit_gaps.append({"disciplineId": did, "criterionId": cr["id"], "missingFields": miss_c})

        per_disc.append({
            "id": did,
            "title": disc["title"],
            "scope": disc.get("scope", "core"),
            "domainsCount": len(disc.get("domains") or []),
            "criteriaCount": len(d_crits),
            "standardsCount": len(disc.get("industryStandards") or []),
            "playbookStepsCount": len(disc.get("improvementPlaybook") or []),
            "hasAgentInstructions": bool(disc.get("agentInstructions")),
        })

    monotonic = len(lite_c) < len(std_c) < len(comp_c) < len(full_c)
    passed = (
        len(full_discs) >= 30
        and monotonic
        and len(disc_gaps) == 0
        and len(crit_gaps) == 0
    )

    tiers = [
        {"profile": "lite", "disciplines": len(compiled["litePack"]["disciplines"]), "criteria": len(lite_c), "useCase": "Rapid $0 baseline PR/prototype check (core gatekeepers only)."},
        {"profile": "standard", "disciplines": len(compiled["standardPack"]["disciplines"]), "criteria": len(std_c), "useCase": "Balanced sprint check across architecture, tests, and workflows."},
        {"profile": "comprehensive", "disciplines": len(compiled["comprehensivePack"]["disciplines"]), "criteria": len(comp_c), "useCase": "Full 9-discipline software & Agent Habits governance audit."},
        {"profile": "full-catalog", "disciplines": len(full_discs), "criteria": len(full_c), "useCase": "All 30 core, extended, curriculum beta, and opt-in stub disciplines."},
    ]
    return {
        "auditId": "bl110-rubric-corpus-and-tier-audit",
        "passed": passed,
        "disciplineCount": len(full_discs),
        "totalCriteria": len(full_c),
        "monotonicTiers": monotonic,
        "tierCounts": {"lite": len(lite_c), "standard": len(std_c), "comprehensive": len(comp_c), "fullCatalog": len(full_c)},
        "tiers": tiers,
        "disciplineGaps": disc_gaps,
        "criterionGaps": crit_gaps,
        "perDisciplineSummary": per_disc,
    }


def render_rubric_corpus_audit_markdown(audit: Dict[str, Any]) -> str:
    """Renders clean Markdown report for `docs/RUBRIC_CORPUS_AND_TIER_AUDIT.md`."""
    tier_rows = "\n".join(
        f"| **`{t['profile']}`** | {t['disciplines']} | {t['criteria']} | {t['useCase']} |"
        for t in audit["tiers"]
    )
    disc_rows = "\n".join(
        f"| `{d['id']}` | `{d['scope']}` | {d['domainsCount']} | {d['criteriaCount']} | {d['standardsCount']} std / {d['playbookStepsCount']} steps | {'Yes' if d['hasAgentInstructions'] else 'No'} |"
        for d in audit["perDisciplineSummary"]
    )
    return f"""# {audit['disciplineCount']}-Discipline Rubric Corpus & Tier Experience Audit

> **Verdict:** `{'PASS' if audit['passed'] else 'NEEDS_WORK'}` · **Disciplines:** `{audit['disciplineCount']}` · **Total Criteria:** `{audit['totalCriteria']}` · **Monotonic Tiers:** `{audit['monotonicTiers']}` · **Gaps:** `{len(audit['disciplineGaps'])}` discipline / `{len(audit['criterionGaps'])}` criterion

---

## 1. Progressive 4-Tier Evaluation Experience (`lite` → `full-catalog`)

| Profile (`--profile`) | Disciplines | Criteria Evaluated | Intended Onboarding & Workflow Fit |
|:--- |:---: |:---: |:--- |
{tier_rows}

```bash
# Quickstart progression on any local repository
python -m agentic_scorecard --target /path/to/repo --profile lite
python -m agentic_scorecard --target /path/to/repo --profile standard
python -m agentic_scorecard --target /path/to/repo --profile comprehensive
python -m agentic_scorecard --target /path/to/repo --profile full-catalog
```

---

## 2. All {audit['disciplineCount']} Disciplines Coverage Matrix

| Discipline ID | Scope | Domains | Criteria | Standards & Playbook Depth | Agent Instructions |
|:--- |:---: |:---: |:---: |:---: |:---: |
{disc_rows}
"""
