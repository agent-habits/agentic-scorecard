"""Tests for maturityStatus stub schema, linter exemptions, opt-in isolation, and API fields."""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from agentic_scorecard.policy_knowledge import build_discipline_knowledge_v1
from agentic_scorecard.posture_workbench import build_rubric_explorer_catalog
from agentic_scorecard.probes_extended import detect_repo_archetypes
from agentic_scorecard.rubric_linter import lint_rubric_corpus

ROOT_DIR = Path(__file__).resolve().parents[2]

_SAMPLE_STUB_DISC = """---
id: sample-stub
weight: 0.5
scope: extended
origin: extended
maturityStatus: stub
tiers:
  - comprehensive
curriculumSources:
  - "Open Syllabus Reference 101"
disclaimer: "Informational governance stub only; not professional advice."
enhancementUrl: "https://github.com/agent-habits/agentic-scorecard/issues/new?template=rubric_proposal.yml"
domainIds:
  - stub.only-domain
persona:
  role: "Stub Reviewer"
  personality: "Concise and explicit about scope."
docsToFollow:
  - AGENTS.md
industryStandards:
  - Open Syllabus Reference 101
  - Community Review Standard
---

# Sample Stub Discipline

## Summary

Concise opt-in stub for testing schema exemptions and isolation.

## What It Means

Provides lightweight structure for non-code academic repositories without polluting default software gates.

## Why It Matters

Acknowledges broader disciplines cleanly while inviting community expansion through pull requests.

## Justification

Software-first repositories should never fail because an opt-in academic stub is intentionally small.

## Perspectives & Trade-offs

- **Academic breadth**: Documents key expectations early so contributors have a concrete starting point.
- **Software pragmatism**: Remains strictly opt-in so standard code scans stay focused.

## References & Further Reading

- **[Open Syllabus Guide](https://example.org/syllabus)** — Editorial Group (`course`, Core Sequence)
  - *Why read:* Explains foundational outcomes for the stub discipline.
  - *Agent research hint:* Verify whether syllabus outcomes map cleanly to observable artifacts.
- **[Community Rubric Spec](https://example.org/spec)** — Framework Docs (`standard`, Authoring Rules)
  - *Why read:* Defines how stubs graduate into beta and mature packs.
  - *Agent research hint:* Check maturity status and disclaimer presence before enabling.
"""

_SAMPLE_STUB_DOM = """---
id: stub.only-domain
weight: 1.0
origin: extended
tiers:
  - comprehensive
categories:
  - id: stub.only-cat
    title: Stub Category
    tiers:
      - comprehensive
    criteriaIds:
      - stub.only.criterion
---

# Stub Only Domain

## Summary

Single domain with one criterion to verify stub linter exemption.

## What It Means

Allows stub disciplines to start small with one focused domain and criterion.

## Why It Matters

Prevents artificial filler domains in nascent community disciplines.

## Justification

Exempting stubs from multi-domain depth penalties preserves honest maturity labeling.

## Perspectives & Trade-offs

- **Low barrier**: Contributors can propose one strong starting domain first.
- **Graduation path**: Mature disciplines still require two or more substantive domains.

## References & Further Reading

- **[Open Syllabus Guide](https://example.org/syllabus)** — Editorial Group (`course`, Module 1)
  - *Why read:* Grounds the domain in recognized coursework.
  - *Agent research hint:* Confirm the domain maps cleanly to one cohesive course sequence.
- **[Community Rubric Spec](https://example.org/spec)** — Framework Docs (`standard`, Stub Policy)
  - *Why read:* Explains graduation criteria for beta promotion.
  - *Agent research hint:* Verify opt-in status remains explicit.
"""

_SAMPLE_STUB_CRIT = """---
id: stub.only.criterion
weight: 1.0
origin: extended
tiers:
  - comprehensive
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
probeId: probe:stub.only.criterion
docsToFollow:
  - AGENTS.md
---

# Sample Stub Criterion

## Summary

Checks whether baseline syllabus documentation exists in an opted-in repository.

## What It Means

Looks for clear provenance notes tying repository artifacts to the opted-in discipline.

## Why It Matters

Establishes reproducible starting evidence before deeper domain checks exist.

## Justification

Even minimal stubs should describe concrete, reviewable expectations.

## Perspectives & Trade-offs

- **Clarity first**: Keep checks light and educational for new contributors.
- **No false precision**: Avoid asserting strict numeric thresholds without empirical justification.

## References & Further Reading

- **[Open Syllabus Guide](https://example.org/syllabus)** — Editorial Group (`course`, Outcome 1)
  - *Why read:* Defines the baseline outcome expectation.
  - *Agent research hint:* Look for explicit syllabus citations in docs.
- **[Community Rubric Spec](https://example.org/spec)** — Framework Docs (`standard`, Criterion Authoring)
  - *Why read:* Clarifies required enablement guide sections.
  - *Agent research hint:* Confirm slot anchors derive cleanly from the rank guide.

## Improvement Playbook

- Step 1: Add a concise scope README citing primary references.
- Step 2: Expand rubric criteria via community pull request.

## 1-10 Enablement Guide

- **1**: No reference documentation or scope statement exists.
- **5**: Concise scope statement and at least one primary source citation exist. | *Evidence:* Scope README. | *How-to:* Document intended scope and references.
- **7**: Structured outcomes map cleanly to repository artifacts. | *Evidence:* Outcomes index. | *How-to:* Link artifacts to outcomes.
- **9**: Peer-reviewed documentation and repeatable verification steps exist. | *Evidence:* Review log. | *How-to:* Record peer checks.
- **10**: Exemplary open-curriculum governance artifact.
"""


class TestCurriculumStubsAndSchema(unittest.TestCase):
    def test_stub_exempts_depth_penalty_and_validates_fields(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
            ddir = root / "rubrics" / "disciplines" / "sample-stub"
            dom_dir = ddir / "domains" / "stub.only-domain"
            crit_dir = dom_dir / "criteria"
            crit_dir.mkdir(parents=True)
            (ddir / "discipline.md").write_text(_SAMPLE_STUB_DISC, encoding="utf-8")
            (dom_dir / "domain.md").write_text(_SAMPLE_STUB_DOM, encoding="utf-8")
            (crit_dir / "stub.only.criterion.md").write_text(_SAMPLE_STUB_CRIT, encoding="utf-8")

            res = lint_rubric_corpus(root)
            self.assertTrue(res["passed"], f"Unexpected stub lint violations: {res['violations']}")
            self.assertEqual(res["summary"]["singleDomainDisciplines"], 0)
            self.assertEqual(res["summary"]["singleCritDomains"], 0)

            bad_md = _SAMPLE_STUB_DISC.replace("maturityStatus: stub", "maturityStatus: draft")
            (ddir / "discipline.md").write_text(bad_md, encoding="utf-8")
            bad_res = lint_rubric_corpus(root)
            self.assertFalse(bad_res["passed"])
            rules = [e["rule"] for e in bad_res["violations"]["schema"]]
            self.assertIn("discipline-invalid-maturity-status", rules)

    def test_stubs_never_auto_detected_and_api_exposes_maturity(self) -> None:
        arch = detect_repo_archetypes(ROOT_DIR)
        stub_ids = {
            "literature-and-literary-criticism",
            "medicine-and-clinical-informatics",
            "law-and-jurisprudence",
            "philosophy-and-applied-ethics",
            "fine-art-and-art-history",
        }
        self.assertTrue(stub_ids.isdisjoint(set(arch["recommendedExtendedDisciplines"])))

        cat = build_rubric_explorer_catalog(ROOT_DIR)
        self.assertTrue(all("maturityStatus" in d for d in cat["disciplines"]))
        know = build_discipline_knowledge_v1("engineering-design", [], None)
        self.assertIsNotNone(know)
        assert know is not None
        self.assertEqual(know["maturityStatus"], "mature")
        self.assertIn("disclaimer", know)
        self.assertIn("enhancementUrl", know)


if __name__ == "__main__":
    unittest.main()
