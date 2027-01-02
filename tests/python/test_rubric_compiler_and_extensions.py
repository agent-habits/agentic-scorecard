"""
Python Unit Tests: Single-Source Markdown Rubric Compiler, Tier Filtering,
Evaluation Plan-Lock Auditing, Custom Components & User Extensions.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

import agentic_scorecard  # noqa: E402


class TestRubricCompilerAndExtensions(unittest.TestCase):
    def test_01_compile_single_source_20_disciplines_and_tiers(self) -> None:
        compiled = agentic_scorecard.compile_rubrics_from_source(ROOT_DIR, write_presets=False)
        comp = compiled["comprehensivePack"]
        std = compiled["standardPack"]
        lite = compiled["litePack"]
        full = compiled["fullCatalogPack"]

        self.assertEqual(len(comp["disciplines"]), 9)
        self.assertEqual(len(std["disciplines"]), 9)
        self.assertEqual(len(lite["disciplines"]), 9)
        self.assertEqual(len(full["disciplines"]), 30)

        count_crits = lambda p: [c for d in p["disciplines"] for dom in d["domains"] for cat in dom["categories"] for c in cat["criteria"]]
        lite_c = count_crits(lite)
        std_c = count_crits(std)
        comp_c = count_crits(comp)
        full_c = count_crits(full)

        self.assertEqual(len(lite_c), 10)
        self.assertGreaterEqual(len(std_c), 28)
        self.assertLess(len(std_c), len(comp_c))
        self.assertGreaterEqual(len(comp_c), 58)
        self.assertGreaterEqual(len(full_c), 91)

        for cr in comp_c:
            te = cr.get("tierEvaluation") or {}
            self.assertIn("comprehensive", te, f"Missing tierEvaluation.comprehensive on {cr['id']}")

    def test_02_plan_lock_generation_and_drift_audit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            lock = agentic_scorecard.build_evaluation_plan_lock(ROOT_DIR, tier="comprehensive", evidence_track="internal", write_files=False)
            self.assertGreaterEqual(lock["includedCount"], 54)
            self.assertGreaterEqual(len(lock["sourceManifest"]), 20)
            lock_file = tmp_path / "plan.lock.json"
            lock_file.write_text(json.dumps(lock, indent=2), encoding="utf-8")

            clean_audit = agentic_scorecard.audit_evaluation_plan_lock(ROOT_DIR, lock_file)
            self.assertTrue(clean_audit["passed"], f"Expected clean plan-lock audit, got: {clean_audit}")
            self.assertEqual(clean_audit["status"], "DRIFT_FREE")

            tampered = {**lock, "rubricFingerprint": "0" * 64}
            lock_file.write_text(json.dumps(tampered, indent=2), encoding="utf-8")
            bad_audit = agentic_scorecard.audit_evaluation_plan_lock(ROOT_DIR, lock_file)
            self.assertFalse(bad_audit["passed"])
            self.assertEqual(bad_audit["status"], "DRIFT_DETECTED")

    def test_03_custom_markdown_extensions_components_and_probe_hooks(self) -> None:
        ext_md = ROOT_DIR / "examples" / "custom-rubric-extension" / "custom-rubric.md"
        ext_cfg = json.loads((ROOT_DIR / "examples" / "custom-rubric-extension" / "repo-score.config.json").read_text(encoding="utf-8"))
        compiled = agentic_scorecard.compile_rubrics_from_source(ROOT_DIR, extension_paths=[ext_md], owner_config=ext_cfg, write_presets=False)
        comp = compiled["comprehensivePack"]

        disc_ids = {d["id"] for d in comp["disciplines"]}
        self.assertIn("custom-compliance", disc_ids)
        self.assertEqual(comp["customComponents"][0]["id"], "custom-payments-worker")

        eng = next(d for d in comp["disciplines"] if d["id"] == "engineering-design")
        srp_cat = next(c for dom in eng["domains"] for c in dom["categories"] if c["id"] == "eng.solid.srp-and-ocp")
        srp_crit_ids = {cr["id"] for cr in srp_cat["criteria"]}
        self.assertIn("eng.solid.srp.custom-component-boundary", srp_crit_ids)

        hooks = {
            "compliance.release.custom-signoff": lambda _r: {
                "score": 8.6,
                "evidence": ["Verified custom-payments-worker dual-reviewer policy in repo-score.config.json."],
                "detractors": [{"severity": "minor", "issue": "Custom signoff hook lacks CI PR bot check.", "impactPoints": 1.4}],
                "nextSteps": [{"action": "Enforce signoff check in PR workflow.", "expectedDelta": 1.4, "targetScore": 10.0}],
            }
        }
        probes = agentic_scorecard.run_all_probes(ROOT_DIR, custom_hooks=hooks)
        report = agentic_scorecard.evaluate_and_rollup(comp, probes)
        self.assertTrue(report["summary"]["adversarialAuditPassed"])
        custom_disc = next(d for d in report["disciplines"] if d["id"] == "custom-compliance")
        self.assertEqual(custom_disc["score"], 8.6)
        eng_rep = next(d for d in report["disciplines"] if d["id"] == "engineering-design")
        attached_cr = next(cr for dom in eng_rep["domains"] for c in dom["categories"] for cr in c["criteria"] if cr["id"] == "eng.solid.srp.custom-component-boundary")
        self.assertEqual(attached_cr["score"], 5.0)


if __name__ == "__main__":
    unittest.main()
