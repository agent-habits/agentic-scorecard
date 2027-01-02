"""Unit & Cross-Runtime Parity Tests for Markdown + YAML Frontmatter Rubric Parser."""
from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from agentic_scorecard.repo_hygiene import check_markdown_text
from agentic_scorecard.rubric_linter import lint_rubric_corpus
from agentic_scorecard.rubric_md import lint_rubric_markdown, parse_rubric_markdown, validate_narrative_fields
from agentic_scorecard.rubric_store import RubricStore

REPO_ROOT = Path(__file__).resolve().parents[2]

SAMPLE_DISC_MD = """---
id: demo-discipline
weight: 1.2
scope: core
tiers: [lite, standard, comprehensive]
domainIds:
  - demo.core
---

# Demo Discipline

## Summary

Plain-English summary of demo discipline.

## What It Means

Cohesive rules organized around human understanding.

## Why It Matters

Teams align faster when standards explain their reasoning.

## Justification

Prevents arbitrary rules and checklist gaming.

## Perspectives & Trade-Offs

- **Canonical View**: Follow well-established design boundaries.
- **Pragmatic View**: Adapt depth to repository lifecycle stage.

## References & Further Reading

- **[Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)** — Robert C. Martin (`book`, Ch. 7)
  - *Why read:* Explains actor-driven cohesion.
  - *Agent research hint:* Separate true multi-actor coupling from data tables.
- **ISO/IEC 25010 Maintainability** — ISO (`standard`, Sec. 4.2)
  - *Why read:* Industry taxonomy for software maintainability.
"""

SAMPLE_CRIT_MD = """---
id: demo.core.cohesion
weight: 1.0
tiers: [lite, standard, comprehensive]
isGatekeeper: true
minRequiredScore: 7.0
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
probeId: probe:srp-file-bounds
---

# File Cohesion Demo

## Summary

Keep source files focused on one cohesive responsibility.

## What It Means

One actor or clear concern per module.

## Why It Matters

Easier code reviews and safer AI edits.

## Justification

Reduces merge conflicts and hidden coupling.

## Perspectives & Trade-Offs

- **Canonical Source (SOLID)**: One reason to change per module.
- **When to Relax**: Declarative lookup tables and generated fixtures may exceed ideal bounds.

## References & Further Reading

- **[Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)** — Robert C. Martin (`book`, Ch. 7)
  - *Why read:* Grounded rationale for SRP.
  - *Agent research hint:* Distinguish data fixtures from tangled logic.
- **[A Philosophy of Software Design](https://web.stanford.edu/~ouster/cgi-bin/book.php)** — John Ousterhout (`book`, Ch. 4)
  - *Why read:* Balances small modules against deep, simple interfaces.

## 1-10 Enablement Guide

- **1**: Monolithic files mix unrelated concerns. | *Evidence:* Files exceed 1,500 lines. | *How-to:* Extract one helper module.
- **3**: *(intentionally blank)*
- **5**: Zero files exceed hard ceiling. | *Evidence:* Line scan passes. | *How-to:* Refactor top 2 hotspots.
- **7**: Most files stay under ideal target. | *Evidence:* Scoped checks pass. | *How-to:* Add complexity checks.
- **8**: All core files pass strict bounds. | *Evidence:* Clean AST lint. | *How-to:* Monitor size trends.
- **10**: Reference modularity with zero cycles. | *Evidence:* Continuous CI lint. | *How-to:* Share templates.

## Improvement Playbook

- Step 1: Audit oversized files with AST counters.
- Step 2: Split parsing, transport, and rendering concerns.
"""


class TestRubricMarkdownParser(unittest.TestCase):
    def test_parse_criterion_and_derived_fields(self) -> None:
        parsed = parse_rubric_markdown(SAMPLE_CRIT_MD, source_path="rubrics/disciplines/demo-discipline/domains/demo.core/criteria/demo.core.cohesion.md")
        self.assertEqual(parsed["title"], "File Cohesion Demo")
        self.assertEqual(parsed["summary"], "Keep source files focused on one cohesive responsibility.")
        self.assertEqual(parsed["whatItMeans"], "One actor or clear concern per module.")
        self.assertEqual(len(parsed["perspectives"]), 2)
        self.assertEqual(parsed["perspectives"][0]["lens"], "Canonical Source (SOLID)")
        self.assertEqual(len(parsed["references"]), 2)
        self.assertEqual(parsed["references"][0]["kind"], "book")
        self.assertEqual(parsed["references"][0]["section"], "Ch. 7")
        self.assertEqual(parsed["references"][0]["whyRead"], "Grounded rationale for SRP.")
        self.assertEqual(parsed["references"][0]["agentResearchHint"], "Distinguish data fixtures from tangled logic.")
        self.assertEqual(parsed["rankGuide"]["3"], "")
        self.assertEqual(parsed["rankGuide"]["5"]["evidence"], "Line scan passes.")
        self.assertEqual(parsed["slotAnchors"]["msp"], "Zero files exceed hard ceiling.")
        self.assertEqual(parsed["slotAnchors"]["aaa"], "Reference modularity with zero cycles.")
        self.assertEqual(parsed["industryStandards"], [
            "Clean Architecture (Robert C. Martin)",
            "A Philosophy of Software Design (John Ousterhout)",
        ])
        self.assertEqual(lint_rubric_markdown(SAMPLE_CRIT_MD, "demo.md"), [])
        self.assertEqual(check_markdown_text(SAMPLE_CRIT_MD.rstrip("\n") + "\n", rel="demo.md"), [])

    def test_validate_narrative_fields_rejects_bad_entries(self) -> None:
        bad = {
            "perspectives": [{"lens": "", "summary": "ok"}],
            "references": [{"title": "Bad", "url": "ftp://example.com", "kind": "tweet"}],
        }
        rules = {e["rule"] for e in validate_narrative_fields(bad, "x.md")}
        self.assertIn("narrative-invalid-perspective-item", rules)
        self.assertIn("narrative-invalid-reference-url", rules)
        self.assertIn("narrative-invalid-reference-kind", rules)

    def test_rubric_store_prefers_md_and_linter_accepts_md_tree(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dom_dir = root / "rubrics" / "disciplines" / "demo-discipline" / "domains" / "demo.core"
            crit_dir = dom_dir / "criteria"
            crit_dir.mkdir(parents=True)
            (root / "rubrics" / "registry.yaml").write_text(
                "disciplines:\n  - id: demo-discipline\n    origin: core\n    tiers: [lite, standard, comprehensive]\n    path: rubrics/disciplines/demo-discipline/discipline.md\n",
                encoding="utf-8",
            )
            (root / "rubrics" / "disciplines" / "demo-discipline" / "discipline.md").write_text(SAMPLE_DISC_MD, encoding="utf-8")
            # Put both .yaml and .md to verify .md wins
            (dom_dir / "domain.yaml").write_text(
                "id: demo.core\ntitle: Legacy YAML Domain\ntiers: [lite, standard, comprehensive]\ncategories:\n  - id: cat.one\n    title: Cat\n    tiers: [lite, standard, comprehensive]\n    criteriaIds: [demo.core.cohesion]\n",
                encoding="utf-8",
            )
            (dom_dir / "domain.md").write_text(
                "---\nid: demo.core\ntiers: [lite, standard, comprehensive]\ncategories:\n  - id: cat.one\n    title: Cat\n    tiers: [lite, standard, comprehensive]\n    criteriaIds: [demo.core.cohesion]\n---\n\n# Modern MD Domain\n\n## Summary\n\nDomain summary.\n",
                encoding="utf-8",
            )
            (crit_dir / "demo.core.cohesion.md").write_text(SAMPLE_CRIT_MD, encoding="utf-8")
            store = RubricStore(root)
            loaded = store.load_discipline("demo-discipline", tier="lite")
            self.assertEqual(loaded["domains"][0]["title"], "Modern MD Domain")
            self.assertEqual(loaded["domains"][0]["categories"][0]["criteria"][0]["title"], "File Cohesion Demo")
            manifests = store.rebuild_tier_manifests(lambda _p: "abc123")
            self.assertTrue(manifests["lite"]["criteriaPaths"][0].endswith(".md"))
            audit = lint_rubric_corpus(root)
            self.assertEqual(audit["summary"]["markdownFiles"], 3)
            self.assertEqual(audit["summary"]["schemaIssues"], 0)
            self.assertEqual(audit["summary"]["yamlIssues"], 0)

    def test_python_node_parser_parity(self) -> None:
        node_script = (
            "import { parseRubricMarkdown } from './src/node/core/rubric-md.mjs';"
            "const chunks = [];"
            "for await (const c of process.stdin) chunks.push(c);"
            "const payload = JSON.parse(Buffer.concat(chunks).toString('utf8'));"
            "console.log(JSON.stringify(payload.map((it) => parseRubricMarkdown(it.text, it.path))));"
        )
        items = [
            {"text": SAMPLE_DISC_MD, "path": "rubrics/disciplines/demo/discipline.md"},
            {"text": SAMPLE_CRIT_MD, "path": "rubrics/disciplines/demo/domains/d/criteria/c.md"},
        ]
        py_out = [parse_rubric_markdown(it["text"], source_path=it["path"]) for it in items]
        proc = subprocess.run(
            ["node", "--input-type=module", "-e", node_script],
            input=json.dumps(items),
            text=True,
            capture_output=True,
            cwd=str(REPO_ROOT),
            check=True,
        )
        node_out = json.loads(proc.stdout)
        self.assertEqual(py_out, node_out)


if __name__ == "__main__":
    unittest.main()
