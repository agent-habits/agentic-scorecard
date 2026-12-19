"""Tests for Gartner-Realistic Calibration Curves & Achievable Planning Horizons."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "python"))

from agentic_scorecard import (  # noqa: E402
    HORIZON_PRESETS,
    STRICTNESS_PRESETS,
    apply_strictness_calibration,
    build_hierarchical_scorecard,
    generate_target_repo_feedback_report,
    prepare_calibrated_evaluation,
    render_interactive_html_report,
    render_portable_backlog_json,
    render_portable_backlog_markdown,
)


class TestCalibrationAndPlanningHorizons(unittest.TestCase):
    def test_01_strictness_curve_monotonicity_and_bounds(self) -> None:
        self.assertEqual(apply_strictness_calibration(1.0, "enterprise-strict"), 1.0)
        self.assertEqual(apply_strictness_calibration(10.0, "enterprise-strict"), 10.0)
        self.assertAlmostEqual(apply_strictness_calibration(8.4, "enterprise-strict"), 7.08, delta=0.05)
        self.assertAlmostEqual(apply_strictness_calibration(8.0, "enterprise-strict"), 6.44, delta=0.05)
        for raw in (5.5, 7.0, 8.0, 8.5):
            es = apply_strictness_calibration(raw, "enterprise-strict")
            bal = apply_strictness_calibration(raw, "balanced")
            len_ = apply_strictness_calibration(raw, "lenient")
            self.assertLess(es, bal)
            self.assertLess(bal, len_)
        self.assertIn("enterprise-strict", STRICTNESS_PRESETS)
        self.assertEqual(list(HORIZON_PRESETS.keys()), ["conservative", "next-step", "quarterly", "aaa-north-star"])

    def test_02_prepare_calibrated_evaluation_scales_gatekeepers_and_probes(self) -> None:
        pack = {"disciplines": [{"id": "d1", "title": "D1", "weight": 1.0, "domains": [{"id": "dom1", "title": "Dom1", "weight": 1.0, "categories": [{"id": "c1", "title": "C1", "weight": 1.0, "criteria": [{"id": "crit.a", "title": "Crit A", "weight": 1.0, "minRequiredScore": 8.0, "isGatekeeper": True}]}]}]}]}
        probes = {"crit.a": {"score": 8.0, "evidence": ["2 tests"], "detractors": [{"severity": "minor", "issue": "Gap", "impactPoints": 2.0}], "nextSteps": [{"action": "Fix", "expectedDelta": 2.0, "targetScore": 10.0}]}}
        cal_pack, cal_probes = prepare_calibrated_evaluation(pack, probes, "enterprise-strict")
        crit = cal_pack["disciplines"][0]["domains"][0]["categories"][0]["criteria"][0]
        self.assertEqual(crit["minRequiredScore"], apply_strictness_calibration(8.0, "enterprise-strict"))
        self.assertEqual(cal_probes["crit.a"]["rawScore"], 8.0)
        self.assertEqual(cal_probes["crit.a"]["score"], crit["minRequiredScore"])
        self.assertLessEqual(cal_probes["crit.a"]["nextSteps"][0]["expectedDelta"], 0.85)

    def test_03_horizon_monotonicity_and_achievable_sprint_backlog_cap(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "README.md").write_text("# Demo\n", encoding="utf-8")
            (t / "src" / "main.py").parent.mkdir(parents=True)
            (t / "src" / "main.py").write_text("def run():\n    return 1\n", encoding="utf-8")

            dossier = generate_target_repo_feedback_report(t, save_to_db=False, include_ops_live=False, strictness="enterprise-strict", horizon="next-step")
            cal = dossier["calibration"]
            self.assertEqual(cal["strictness"], "enterprise-strict")
            self.assertEqual(cal["horizon"], "next-step")
            hs = cal["horizonSummaries"]
            self.assertLessEqual(hs["conservative"]["futureScore"], hs["next-step"]["futureScore"])
            self.assertLessEqual(hs["next-step"]["futureScore"], hs["quarterly"]["futureScore"])
            self.assertLessEqual(hs["quarterly"]["futureScore"], hs["aaa-north-star"]["futureScore"])
            self.assertGreater(hs["next-step"]["gain"], 0.0)
            self.assertLess(hs["next-step"]["gain"], 1.0)

            sc = build_hierarchical_scorecard(dossier["comprehensiveReport"], horizon="next-step")
            self.assertEqual(sc["activeSprintCount"], HORIZON_PRESETS["next-step"]["maxItems"])
            b_json = render_portable_backlog_json(dossier)
            self.assertLessEqual(len(b_json), HORIZON_PRESETS["next-step"]["maxItems"])
            b_md = render_portable_backlog_markdown(dossier)
            self.assertNotIn("enterprise-strict", b_md)
            self.assertNotIn("aaa-north-star", b_md)
            self.assertIn("additional items omitted from this pass", b_md)
            html_out = render_interactive_html_report(dossier)
            visible_html = html_out.split('<textarea id="raw-md"')[0]
            self.assertNotIn("Planning Horizons:", visible_html)
            self.assertNotIn("aaa-north-star", visible_html)
            self.assertNotIn("Strictness:", visible_html)


if __name__ == "__main__":
    unittest.main()
