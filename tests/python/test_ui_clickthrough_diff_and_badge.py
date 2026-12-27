"""Unit & E2E tests for deep-link hash nav, SQLite run diff, SVG badge & Chrome click-through."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from agentic_scorecard import (
    SQLiteScoreStore,
    compute_run_diff_from_db,
    export_repo_scoring_badge,
    generate_target_repo_feedback_report,
    render_feedback_report_markdown,
    render_interactive_html_report,
    render_repo_scoring_badge_svg,
    run_interactive_ui_clickthrough_audit,
    write_feedback_report_bundle,
)


class TestUiClickthroughDiffAndBadge(unittest.TestCase):
    def test_01_bl106_sqlite_run_diff_across_two_runs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "diff.db"
            store = SQLiteScoreStore(db_path=db)
            self.assertFalse(compute_run_diff_from_db(db, "demo")["hasDiff"])

            d1 = {
                "repoName": "demo", "targetRepo": "/tmp/demo",
                "versionMetadata": {"schemaVersion": "1.3.0", "rubricVersion": "2.0", "rubricFingerprint": "fp1"},
                "comprehensiveReport": {"summary": {"finalScore": 6.80, "tier": "C", "gateAction": "ADVISORY"}, "disciplines": [{"id": "eng", "title": "Eng", "score": 6.80, "domains": [{"id": "d1", "categories": [{"id": "c1", "criteria": [{"id": "crit-a", "score": 6.0}, {"id": "crit-b", "score": 7.6}]}]}]}]},
            }
            d2 = {
                "repoName": "demo", "targetRepo": "/tmp/demo",
                "versionMetadata": {"schemaVersion": "1.3.0", "rubricVersion": "2.0", "rubricFingerprint": "fp1"},
                "comprehensiveReport": {"summary": {"finalScore": 7.15, "tier": "B", "gateAction": "PASS"}, "disciplines": [{"id": "eng", "title": "Eng", "score": 7.15, "domains": [{"id": "d1", "categories": [{"id": "c1", "criteria": [{"id": "crit-a", "score": 6.8}, {"id": "crit-b", "score": 7.5}]}]}]}]},
            }
            store.save_full_run("/tmp/demo", d1)
            store.save_full_run("/tmp/demo", d2)
            diff = compute_run_diff_from_db(db, "demo")
            self.assertTrue(diff["hasDiff"])
            self.assertEqual(diff["overallDelta"], 0.35)
            self.assertEqual(diff["improvedCriteria"][0]["criterionId"], "crit-a")
            self.assertEqual(diff["regressedCriteria"][0]["criterionId"], "crit-b")

    def test_02_bl107_branded_svg_badge_export(self) -> None:
        svg = render_repo_scoring_badge_svg("alpha", 8.15, tier="A", passed=True)
        self.assertIn("<svg", svg)
        self.assertIn("Agentic Scorecard", svg)
        self.assertIn("8.15/10 (A)", svg)
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "alpha"
            (repo / "src").mkdir(parents=True)
            (repo / "README.md").write_text("# Alpha\n", encoding="utf-8")
            (repo / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
            res = export_repo_scoring_badge(repo)
            self.assertTrue(Path(res["badgePath"]).is_file())
            self.assertIn("Agentic Scorecard", Path(res["badgePath"]).read_text(encoding="utf-8"))

    def test_03_live_headless_chrome_clickthrough_experience(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "agentic-scorecard"
            (repo / "src").mkdir(parents=True)
            (repo / "README.md").write_text("# E2E\n", encoding="utf-8")
            (repo / "src" / "main.py").write_text("def ok():\n    return 1\n", encoding="utf-8")
            dossier = generate_target_repo_feedback_report(repo, save_to_db=True, include_ops_live=False)
            md_txt = render_feedback_report_markdown(dossier)
            write_feedback_report_bundle(dossier, md_txt, render_interactive_html_report(dossier, markdown_text=md_txt))
            out_dir = Path(tmp) / "shots"
            res = run_interactive_ui_clickthrough_audit([repo], out_dir=out_dir)
            self.assertEqual(res["passedChecks"], res["totalChecks"], msg=json.dumps(res, indent=2))
            self.assertEqual(res["score"], 10.0)
            self.assertEqual(res["consoleErrorsCount"], 0, msg=res["consoleErrors"])
            self.assertEqual(res["failedRequestsCount"], 0, msg=res["failedRequests"])
            self.assertTrue((out_dir / "portal-dark.png").is_file())
            self.assertTrue((out_dir / "portal-light.png").is_file())


if __name__ == "__main__":
    unittest.main()
