"""Tests for Hierarchical Present-vs-Future Breakdown Tables & Portable Backlog/CSV Exports."""
from __future__ import annotations

import csv
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "python"))

from agentic_scorecard import (  # noqa: E402
    audit_ui_surface_quality,
    build_hierarchical_scorecard,
    generate_target_repo_feedback_report,
    render_feedback_report_markdown,
    render_interactive_html_report,
    render_portable_backlog_json,
    render_portable_backlog_markdown,
    render_scorecard_csv,
    write_feedback_report_bundle,
)


class TestRubricBreakdownAndBacklogExport(unittest.TestCase):
    def test_01_hierarchical_scorecard_present_future_delta_math(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "README.md").write_text("# Sample Project\n", encoding="utf-8")
            (t / "src" / "main.py").parent.mkdir(parents=True)
            (t / "src" / "main.py").write_text("def run():\n    return 42\n", encoding="utf-8")
            dossier = generate_target_repo_feedback_report(t, save_to_db=False, include_ops_live=False)
            comp = dossier["comprehensiveReport"]
            sc = build_hierarchical_scorecard(comp)
            self.assertGreater(sc["totalDomains"], 0)
            self.assertGreater(sc["totalCriteria"], 0)
            self.assertGreaterEqual(sc["projectedFutureScore"], comp["summary"]["finalScore"])
            self.assertEqual(sc["potentialGain"], round(max(0.0, sc["projectedFutureScore"] - comp["summary"]["finalScore"]), 2))
            for d in comp["disciplines"]:
                self.assertIn("presentScore", d)
                self.assertIn("futureScore", d)
                self.assertIn("potentialDelta", d)
                for dm in d["domains"]:
                    self.assertEqual(dm["potentialDelta"], round(max(0.0, dm["futureScore"] - dm["presentScore"]), 2))
                    for cat in dm["categories"]:
                        for cr in cat["criteria"]:
                            self.assertLessEqual(cr["presentScore"], cr["futureScore"])
                            self.assertLessEqual(cr["futureScore"], 10.0)
                            self.assertEqual(cr["potentialDelta"], round(max(0.0, cr["futureScore"] - cr["presentScore"]), 2))

    def test_02_html_report_breakdown_tables_print_and_ui_audit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "README.md").write_text("# UI Demo\n", encoding="utf-8")
            (t / "src" / "app.py").parent.mkdir(parents=True)
            (t / "src" / "app.py").write_text("def ok():\n    return 1\n", encoding="utf-8")
            dossier = generate_target_repo_feedback_report(t, save_to_db=False, include_ops_live=False)
            md_txt = render_feedback_report_markdown(dossier)
            html_out = render_interactive_html_report(dossier, markdown_text=md_txt)
            for token in (
                "domain-rollup-tbl",
                "printFullReport()",
                "Download Backlog (.md)",
                "Copy Backlog MD",
                "Download CSV",
                'id="raw-backlog-md"',
                'id="raw-scorecard-csv"',
                'id="raw-backlog-json"',
            ):
                self.assertIn(token, html_out)
            audit = audit_ui_surface_quality(html_out, "feedback-report-html")
            self.assertGreaterEqual(audit["score"], 9.0, f"UI audit score dropped: {audit}")

    def test_03_portable_backlog_md_json_csv_and_bundle_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "README.md").write_text("# Export Demo\n", encoding="utf-8")
            (t / "src" / "mod.py").parent.mkdir(parents=True)
            (t / "src" / "mod.py").write_text("x = 1\n", encoding="utf-8")
            dossier = generate_target_repo_feedback_report(t, save_to_db=False, include_ops_live=False)
            b_md = render_portable_backlog_markdown(dossier)
            b_json = render_portable_backlog_json(dossier)
            csv_txt = render_scorecard_csv(dossier)

            self.assertIn("- [ ] **", b_md)
            self.assertIn("Discipline | Domain | Score | Target | +Δ | Status", b_md)
            self.assertGreater(len(b_json), 0)
            self.assertIn("priority", b_json[0])
            rows = list(csv.reader(io.StringIO(csv_txt)))
            expected_crits = sum(dm["criteriaCount"] for d in dossier["comprehensiveReport"]["disciplines"] for dm in d["domains"])
            self.assertEqual(len(rows) - 1, expected_crits)

            md_txt = render_feedback_report_markdown(dossier)
            html_out = render_interactive_html_report(dossier, markdown_text=md_txt)
            written = write_feedback_report_bundle(dossier, md_txt, html_out)
            for key in ("jsonReport", "mdReport", "htmlReport", "backlogMdReport", "backlogJsonReport", "scorecardCsvReport"):
                self.assertTrue(Path(written[key]).is_file(), f"Missing output {key}")
            parsed_json = json.loads(Path(written["backlogJsonReport"]).read_text(encoding="utf-8"))
            self.assertEqual(len(parsed_json), len(b_json))


if __name__ == "__main__":
    unittest.main()
