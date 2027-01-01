"""Unit tests for 1-10 governance enablement rankGuide, blanks compatibility, and 6 new criteria."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from agentic_scorecard.action_taxonomy import classify_action_space
from agentic_scorecard.probes_governance_growth import evaluate_governance_growth_probes
from agentic_scorecard.rank_guide import build_enablement_slots, infer_assessment_profile, validate_assessment_fields, validate_rank_guide
from agentic_scorecard.rubric_linter import lint_rubric_corpus
from agentic_scorecard.rubric_store import RubricStore

ROOT_DIR = Path(__file__).resolve().parents[2]
NEW_CRITERIA_IDS = (
    "eng.solid.minimal-footprint-and-parsimony",
    "prod.trace.adr-guides-and-dev-playbook",
    "qual.testing.behavioral-vs-ephemeral-tests",
    "ux.dx.collaboration-and-extensibility-readiness",
    "rel.persist.scalability-robustness-and-dr",
    "rel.obs.enterprise-supportability-and-siem",
)


class TestRankGuideAndNewCriteria(unittest.TestCase):
    def test_build_enablement_slots_returns_all_ten_and_preserves_blanks(self) -> None:
        cr = {
            "id": "demo.crit",
            "title": "Demo Criterion",
            "slotAnchors": {"low": "Minimal start", "msp": "Baseline ok", "benchmark": "Solid", "high": "Mature", "aaa": "Mastery"},
            "rankGuide": {
                "1": "First awareness.",
                "3": "",  # intentional blank
                "6": {"summary": "Adversarial peer review.", "tier": "standard", "tracks": ["static", "adversarial"], "evidence": "PR review notes", "howTo": "Pair with reviewer."},
            },
        }
        slots = build_enablement_slots(cr)
        self.assertEqual([s["rank"] for s in slots], list(range(1, 11)))
        by_r = {s["rank"]: s for s in slots}
        self.assertEqual(by_r[1]["summary"], "First awareness.")
        self.assertTrue(by_r[1]["explicit"])
        self.assertTrue(by_r[3]["isBlank"])
        self.assertEqual(by_r[3]["summary"], "")
        self.assertTrue(by_r[4]["isBlank"])  # unanchored & omitted -> blank
        self.assertEqual(by_r[5]["summary"], "Baseline ok")  # falls back to slotAnchors.msp
        self.assertEqual(by_r[6]["tracks"], ["static", "adversarial"])
        self.assertEqual(by_r[6]["evidence"], "PR review notes")
        self.assertEqual(by_r[10]["summary"], "Mastery")

    def test_validate_rank_guide_catches_invalid_entries(self) -> None:
        self.assertEqual(validate_rank_guide({"1": "", "5": "Good", "10": {"tracks": ["operational"], "tierNotes": {"lite": "Fast check"}}}), [])
        errs = validate_rank_guide({"11": "Too high", "4": {"tier": "bogus", "tracks": ["invalid"]}})
        self.assertEqual(len(errs), 3)
        self.assertEqual(validate_assessment_fields({"assessmentMode": "deterministic-no-llm", "requiresLlm": False, "verificationTracks": ["static"]}), [])
        self.assertEqual(len(validate_assessment_fields({"assessmentMode": "bogus", "requiresLlm": "yes", "verificationTracks": ["bad"]})), 3)

    def test_orthogonal_ranks_depth_lenses_and_tracks(self) -> None:
        store = RubricStore(ROOT_DIR)
        full = store.load_tier_pack("full-catalog", use_disk_cache=False)
        by_id = {cr["id"]: cr for d in full["disciplines"] for dm in d["domains"] for cat in dm["categories"] for cr in cat["criteria"]}

        # Operational-only criterion: ALL 10 ranks must be operational, zero tier stamps, no LLM required
        ops = by_id["habits.ops.runtime-decision-auditability"]
        self.assertEqual(ops["assessmentProfile"]["assessmentMode"], "operational-only")
        self.assertFalse(ops["assessmentProfile"]["requiresLlm"])
        self.assertTrue(all(s["tracks"] == ["operational"] for s in ops["rubricSlots"]))
        self.assertTrue(all("tier" not in s for s in ops["rubricSlots"]))

        # Deterministic no-LLM criteria: ALL 10 ranks must be static only, zero tier stamps, no LLM required
        for cid in ("eng.solid.srp.file-cohesion", "qual.testing.rollup-math-invariants"):
            cr = by_id[cid]
            self.assertEqual(cr["assessmentProfile"]["assessmentMode"], "deterministic-no-llm")
            self.assertFalse(cr["assessmentProfile"]["requiresLlm"])
            self.assertTrue(all(s["tracks"] == ["static"] for s in cr["rubricSlots"]))
            self.assertTrue(all("tier" not in s for s in cr["rubricSlots"]))
            self.assertIn("lite", cr["assessmentProfile"]["depthLenses"])

        # Explicit override via infer_assessment_profile
        prof = infer_assessment_profile({"id": "custom.x", "evidenceSource": "internal-repo", "tierEvaluation": {"lite": "Quick", "comprehensive": "Deep"}})
        self.assertEqual(prof["depthLenses"], {"lite": "Quick", "comprehensive": "Deep"})

    def test_new_criteria_loaded_linted_and_taxonomy_mapped(self) -> None:
        audit = lint_rubric_corpus(ROOT_DIR)
        self.assertTrue(audit["passed"], msg=audit["violations"])
        store = RubricStore(ROOT_DIR)
        full = store.load_tier_pack("full-catalog", use_disk_cache=False)
        by_id = {
            cr["id"]: cr
            for d in full["disciplines"]
            for dm in d["domains"]
            for cat in dm["categories"]
            for cr in cat["criteria"]
        }
        for cid in NEW_CRITERIA_IDS:
            self.assertIn(cid, by_id, msg=f"Missing {cid}")
            cr = by_id[cid]
            self.assertEqual(len(cr["rubricSlots"]), 10)
            self.assertIn("slotAnchors", cr)
            self.assertTrue(all(not s["isBlank"] for s in cr["rubricSlots"]))
            ax = classify_action_space({"type": "criterion_gap", "criterionId": cid, "disciplineId": "engineering-design"})
            self.assertTrue(ax["actionSubId"])

        # Flagship enriched criterion exercises intentional blank rank 3
        srp = by_id["eng.solid.srp.file-cohesion"]
        self.assertEqual(len(srp["rubricSlots"]), 10)
        self.assertTrue(next(s for s in srp["rubricSlots"] if s["rank"] == 3)["isBlank"])

    def test_governance_growth_probes_score_self_and_temp_repo(self) -> None:
        self_res = evaluate_governance_growth_probes(ROOT_DIR)
        for cid in NEW_CRITERIA_IDS:
            self.assertIn(cid, self_res)
            self.assertGreaterEqual(self_res[cid]["score"], 6.0, msg=f"Unexpected low self-score for {cid}: {self_res[cid]}")
            self.assertTrue(self_res[cid]["evidence"])
            self.assertTrue(self_res[cid]["nextSteps"])
        with tempfile.TemporaryDirectory() as tmp:
            emp_res = evaluate_governance_growth_probes(Path(tmp))
            for cid in NEW_CRITERIA_IDS:
                self.assertGreaterEqual(emp_res[cid]["score"], 1.0)
                self.assertLessEqual(emp_res[cid]["score"], 10.0)


if __name__ == "__main__":
    unittest.main()
