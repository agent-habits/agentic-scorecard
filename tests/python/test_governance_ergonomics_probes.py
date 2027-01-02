"""Unit tests for `probes_governance_ergonomics.py`."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from agentic_scorecard import load_rubric_preset
from agentic_scorecard.probes_governance_ergonomics import evaluate_governance_ergonomics_probes
from agentic_scorecard.rubric_linter import lint_rubric_corpus

ROOT = Path(__file__).resolve().parents[2]
IDS = (
    "ux.gov.human-readable-policy-and-config",
    "prod.gov.criterion-justification-and-multi-perspective",
    "ux.gov.control-plane-discoverability-and-safe-tuning",
    "ai.gov.human-above-the-loop-policy-coauthoring",
)


class TestGovernanceErgonomicsProbes(unittest.TestCase):
    def test_bare_repo_scores_low_with_actionable_detractors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = evaluate_governance_ergonomics_probes(Path(tmp))
            for cid in IDS:
                self.assertIn(cid, res)
                self.assertLess(res[cid]["score"], 5.5, msg=f"{cid} too high on bare repo: {res[cid]}")
                self.assertTrue(res[cid]["detractors"])
                self.assertTrue(res[cid]["nextSteps"])

    def test_self_repo_scores_at_least_8_on_all_four_criteria(self) -> None:
        res = evaluate_governance_ergonomics_probes(ROOT)
        for cid in IDS:
            self.assertGreaterEqual(res[cid]["score"], 8.0, msg=f"{cid} below 8.0: {res[cid]}")

    def test_corpus_contains_all_four_criteria_with_zero_violations(self) -> None:
        lint = lint_rubric_corpus(ROOT)
        self.assertTrue(lint["passed"], msg=str(lint["violations"]))
        self.assertEqual(lint["summary"]["criteria"], 217)
        pack = load_rubric_preset("comprehensive")
        seen = {cr["id"] for d in pack["disciplines"] for dom in d["domains"] for cat in dom["categories"] for cr in cat["criteria"]}
        for cid in IDS:
            self.assertIn(cid, seen)


if __name__ == "__main__":
    unittest.main()
