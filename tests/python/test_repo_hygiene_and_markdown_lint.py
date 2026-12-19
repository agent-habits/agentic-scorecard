"""Unit Tests for Repository Organization Hygiene & Zero Markdown Lint Warnings."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

import agentic_scorecard  # noqa: E402
from agentic_scorecard.repo_hygiene import build_repo_org_probe  # noqa: E402


class TestRepoHygieneAndMarkdownLint(unittest.TestCase):
    def test_01_public_repo_has_zero_markdown_lint_violations(self) -> None:
        res = agentic_scorecard.lint_markdown_files(ROOT_DIR)
        self.assertTrue(res["passed"], msg=res["violations"][:10])
        self.assertEqual(res["violationCount"], 0)
        self.assertGreaterEqual(res["filesScanned"], 45)

    def test_02_public_repo_root_organization_is_compact_8_dirs(self) -> None:
        org = agentic_scorecard.audit_repo_organization(ROOT_DIR)
        self.assertTrue(org["passed"], msg=org["violations"])
        self.assertEqual(org["violationCount"], 0)
        self.assertEqual(org["topLevelDirCount"], 8)
        self.assertTrue(org["hasEditorConfig"])
        self.assertTrue(org["hasMarkdownLintConfig"])

    def test_03_detects_duplicate_skills_root_stray_file_and_crlf_md(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / ".agents" / "skills").mkdir(parents=True)
            (t / "skills").mkdir()
            (t / ".gitignore").write_text(".repo-scoring/\n", encoding="utf-8", newline="\n")
            (t / "debug.log").write_text("noise\n", encoding="utf-8", newline="\n")
            (t / "README.md").write_bytes(b"# Heading\r\nImmediate text   \r\n")

            org = agentic_scorecard.audit_repo_organization(t)
            codes = {v["code"] for v in org["violations"]}
            self.assertIn("DUPLICATE_AGENT_ROOT", codes)
            self.assertIn("STRAY_ROOT_FILE", codes)

            md = agentic_scorecard.lint_markdown_files(t)
            rules = {v["rule"] for v in md["violations"]}
            self.assertIn("LF", rules)
            self.assertIn("MD009", rules)
            self.assertIn("MD022", rules)

            probe = build_repo_org_probe(t, pre_org=org, pre_md=md)
            self.assertLess(probe["score"], 7.0)
            self.assertGreaterEqual(len(probe["detractors"]), 2)

    def test_04_self_repo_evaluates_eng_org_criterion(self) -> None:
        res = agentic_scorecard.run_repo_score(ROOT_DIR, profile="comprehensive", mode="once", check=True, min_score=6.5)
        self.assertEqual(res["exitCode"], 0)
        score = res["reportSummary"]["finalScore"]
        self.assertGreaterEqual(score, 6.50)
        self.assertLess(score, 8.20)


if __name__ == "__main__":
    unittest.main()
