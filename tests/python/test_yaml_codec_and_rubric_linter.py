"""Unit tests for Zero-Dep Python/Node YAML 1.2 Codec Parity & Rubric Corpus Linter/Self-Scorer."""
from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from agentic_scorecard import (
    dumps_yaml,
    lint_rubric_corpus,
    lint_yaml_text,
    loads_yaml,
    score_rubric_corpus,
)

ROOT_DIR = Path(__file__).resolve().parents[2]


class TestYamlCodecAndRubricLinter(unittest.TestCase):
    def test_01_yaml_roundtrip_and_comments(self) -> None:
        doc = {
            "id": "demo.criterion",
            "title": "Criterion: with colon # and hash",
            "weight": 1.5,
            "isGatekeeper": False,
            "nullable": None,
            "tiers": ["lite", "standard", "comprehensive"],
            "emptyList": [],
            "emptyMap": {},
            "slotAnchors": {
                "msp": "Basic passing baseline.",
                "high": "100% verified in CI.",
            },
            "categories": [
                {"id": "cat.one", "criteriaIds": ["a.b.c", "d.e.f"]},
            ],
        }
        dumped = dumps_yaml(doc, header_comment="Sample rubric header\nSecond comment line")
        self.assertTrue(dumped.startswith("# Sample rubric header\n# Second comment line\n\n"))
        self.assertEqual(loads_yaml(dumped), doc)
        self.assertEqual(lint_yaml_text(dumped, "sample.yaml"), [])

        # Node.js parity check using zero-dep yaml-codec.mjs
        node_url = (ROOT_DIR / "src" / "node" / "core" / "yaml-codec.mjs").as_uri()
        js = f"import {{ parseYaml, stringifyYaml }} from '{node_url}'; const d = parseYaml(process.argv[1]); console.log(JSON.stringify(d));"
        proc = subprocess.run(["node", "--input-type=module", "-e", js, dumped], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertEqual(json.loads(proc.stdout), doc)

    def test_02_yaml_block_scalars_and_lint_rejections(self) -> None:
        text = "# header\nmulti: |\n  line 1\n  line 2\nfolded: >-\n  hello\n  world\ninline: [a, b, 3]\n"
        parsed = loads_yaml(text)
        self.assertEqual(parsed["multi"], "line 1\nline 2\n")
        self.assertEqual(parsed["folded"], "hello world")
        self.assertEqual(parsed["inline"], ["a", "b", 3])

        self.assertTrue(any(i["rule"] == "yaml-hard-tab" for i in lint_yaml_text("a:\n\tb: 1\n", "bad.yaml")))
        self.assertTrue(any(i["rule"] == "yaml-trailing-whitespace" for i in lint_yaml_text("a: 1  \n", "bad.yaml")))
        self.assertTrue(any(i["rule"] == "yaml-crlf" for i in lint_yaml_text("a: 1\r\n", "bad.yaml")))
        self.assertTrue(any(i["rule"] == "yaml-parse-error" for i in lint_yaml_text("a: 1\na: 2\n", "dup.yaml")))

    def test_03_rubric_linter_and_scorer_detect_thin_and_clean_issues(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cdir = root / "rubrics" / "disciplines" / "demo-disc" / "domains" / "demo.dom" / "criteria"
            cdir.mkdir(parents=True)
            (root / "docs").mkdir()
            (root / "docs" / "OK.md").write_text("# OK\n", encoding="utf-8")
            (cdir.parents[2] / "discipline.yaml").write_text(
                dumps_yaml({"id": "demo-disc", "title": "Demo", "domainIds": ["demo.dom"]}), encoding="utf-8"
            )
            (cdir.parent / "domain.yaml").write_text(
                dumps_yaml({"id": "demo.dom", "title": "Demo Dom", "categories": [{"id": "c1", "criteriaIds": ["demo.c1"]}]}),
                encoding="utf-8",
            )
            (cdir / "demo.c1.yaml").write_text(
                dumps_yaml({
                    "id": "demo.c1",
                    "title": "Demo Criterion",
                    "weight": 1.0,
                    "tiers": ["standard"],
                    "evidenceSource": "internal-repo",
                    "docsToFollow": ["docs/OK.md", "docs/MISSING.md"],
                    "slotAnchors": {"msp": "m", "benchmark": "b", "aaa": "a", "low": "l", "high": "h"},
                    "improvementPlaybook": ["Step 1", "Step 2"],
                    "industryStandards": ["Std 1", "Std 2"],
                }),
                encoding="utf-8",
            )
            audit = lint_rubric_corpus(root)
            self.assertFalse(audit["passed"])
            self.assertEqual(audit["summary"]["docIssues"], 1)
            self.assertEqual(audit["summary"]["singleDomainDisciplines"], 1)
            self.assertEqual(audit["summary"]["singleCritDomains"], 1)

            sc = score_rubric_corpus(root)
            self.assertEqual(sc["component"], "rubrics")
            self.assertEqual(len(sc["dimensions"]), 6)
            self.assertLess(sc["score"], 8.5)


if __name__ == "__main__":
    unittest.main()
