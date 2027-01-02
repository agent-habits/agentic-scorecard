"""Tests for blind-replay change clarity, developer guardrails & content-aware AI instruction probes."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "python"))

from agentic_scorecard.probes_ai_guardrails import evaluate_ai_guardrails_probes
from agentic_scorecard.rubric_linter import lint_rubric_corpus


def _git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )


def _init_git(repo: Path) -> None:
    _git(repo, "init")
    _git(repo, "config", "user.email", "test@example.com")
    _git(repo, "config", "user.name", "Test User")


class TestAiGuardrailsAndBlindReplay(unittest.TestCase):
    def test_bare_repo_scores_low_with_actionable_next_steps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bare = Path(tmp) / "bare"
            bare.mkdir()
            res = evaluate_ai_guardrails_probes(bare)
            self.assertEqual(res["ai.gov.agent-instructions-and-skills"]["score"], 3.5)
            self.assertEqual(res["ai.gov.blind-replay-and-atomic-change-clarity"]["score"], 3.6)
            self.assertEqual(res["ai.gov.developer-guardrails-and-review-process"]["score"], 3.6)
            for out in res.values():
                self.assertTrue(out["detractors"])
                self.assertTrue(out["nextSteps"])

    def test_shallow_agents_md_does_not_earn_high_score(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "shallow"
            repo.mkdir()
            (repo / "AGENTS.md").write_text("# Agents\nBe helpful.\n", encoding="utf-8")
            res = evaluate_ai_guardrails_probes(repo)
            self.assertEqual(res["ai.gov.agent-instructions-and-skills"]["score"], 5.2)

    def test_well_governed_atomic_git_repo_scores_high(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "governed"
            (repo / ".github" / "workflows").mkdir(parents=True)
            (repo / ".agents" / "skills" / "demo").mkdir(parents=True)
            (repo / ".agents" / "rules").mkdir(parents=True)
            (repo / "tests").mkdir()
            (repo / "AGENTS.md").write_text(
                "# Agent Guidelines\n\n"
                "- **Never push directly to `main`** (branch-first, PR-only).\n"
                "- Keep changes in **atomic commits** (one intent per commit).\n"
                "- **STOP & REVIEW** — ask before destructive deletions.\n"
                "- Read `docs/ARCHITECTURE.md` at start of session.\n"
                "- Verify: `pytest` and `npm test`.\n",
                encoding="utf-8",
            )
            (repo / ".agents" / "skills" / "demo" / "SKILL.md").write_text("---\nname: demo\n---\n# Demo\n", encoding="utf-8")
            (repo / ".agents" / "rules" / "guard.md").write_text("# Guard\nRead-only checks.\n", encoding="utf-8")
            (repo / "CONTRIBUTING.md").write_text("# Contributing\nAtomic commits and PR reviews.\n", encoding="utf-8")
            (repo / "CHANGELOG.md").write_text("# Changelog\n", encoding="utf-8")
            (repo / ".github" / "branch-protection-ruleset.json").write_text("{}\n", encoding="utf-8")
            (repo / ".github" / "CODEOWNERS").write_text("* @maintainer\n", encoding="utf-8")
            (repo / ".github" / "workflows" / "ci.yml").write_text("name: ci\n", encoding="utf-8")
            (repo / ".github" / "PULL_REQUEST_TEMPLATE.md").write_text(
                "## Summary\nWhy\n## Blast Radius & Changed Behavior\nScope\n## Rollback Path\nRevert\n",
                encoding="utf-8",
            )
            _init_git(repo)
            for idx in range(1, 5):
                (repo / f"mod_{idx}.py").write_text(f"X = {idx}\n", encoding="utf-8")
                _git(repo, "add", ".")
                _git(repo, "commit", "-m", f"feat(core): add module {idx}")

            res = evaluate_ai_guardrails_probes(repo)
            self.assertGreaterEqual(res["ai.gov.agent-instructions-and-skills"]["score"], 8.5)
            self.assertGreaterEqual(res["ai.gov.blind-replay-and-atomic-change-clarity"]["score"], 8.5)
            self.assertGreaterEqual(res["ai.gov.developer-guardrails-and-review-process"]["score"], 8.5)
            ev_joined = " ".join(res["ai.gov.blind-replay-and-atomic-change-clarity"]["evidence"])
            self.assertIn("Recent Git history (4 commits)", ev_joined)

    def test_mega_bundle_git_history_flags_blind_replay_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "bundled"
            repo.mkdir()
            _init_git(repo)
            for c_idx in range(1, 4):
                for f_idx in range(16):
                    (repo / f"file_{c_idx}_{f_idx}.txt").write_text("x\n", encoding="utf-8")
                _git(repo, "add", ".")
                _git(repo, "commit", "-m", "wip")

            res = evaluate_ai_guardrails_probes(repo)
            replay = res["ai.gov.blind-replay-and-atomic-change-clarity"]
            self.assertLess(replay["score"], 6.0)
            det_text = " ".join(d["issue"] for d in replay["detractors"])
            self.assertIn("Blind-replay warning", det_text)

    def test_rubric_corpus_contains_new_criteria_with_zero_violations(self) -> None:
        lint = lint_rubric_corpus(ROOT)
        self.assertTrue(lint["passed"], f"Lint violations: {lint['violations']}")
        self.assertEqual(lint["summary"]["totalViolations"], 0)
        self.assertGreaterEqual(lint["summary"]["criteria"], 173)
        base = ROOT / "rubrics" / "disciplines" / "ai-agent-development" / "domains" / "ai.agent-management-and-governance" / "criteria"
        self.assertTrue((base / "ai.gov.blind-replay-and-atomic-change-clarity.md").is_file() or (base / "ai.gov.blind-replay-and-atomic-change-clarity.yaml").is_file())
        self.assertTrue((base / "ai.gov.developer-guardrails-and-review-process.md").is_file() or (base / "ai.gov.developer-guardrails-and-review-process.yaml").is_file())


if __name__ == "__main__":
    unittest.main()
