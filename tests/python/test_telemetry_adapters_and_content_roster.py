"""Regression tests for PLAN-37 Phase 4: telemetryAdapters & first-class contentRoster (SQLite v3)."""

from __future__ import annotations

import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC_PY = str(ROOT / "src" / "python")
if SRC_PY not in sys.path:
    sys.path.insert(0, SRC_PY)

from agentic_scorecard import (  # noqa: E402
    SQLiteScoreStore,
    evaluate_telemetry_adapters,
    generate_target_repo_feedback_report,
    load_content_roster,
    render_feedback_report_markdown,
    render_interactive_html_report,
    run_all_probes,
)


class TestTelemetryAdaptersAndContentRoster(unittest.TestCase):
    def test_01_adapter_ingestion_overrides_and_blocks_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tel_dir = root / ".scorecard" / "telemetry"
            tel_dir.mkdir(parents=True)
            (tel_dir / "metrics.json").write_text(
                json.dumps({
                    "summary": {"totalLevels": 10, "solvableCount": 10, "solvabilityScore": 8.9, "avgParRatio": 1.1},
                    "detractors": ["One bonus room lacks a signifier."],
                    "nextSteps": ["Add a lantern signifier."],
                }),
                encoding="utf-8",
            )
            cfg = {
                "telemetryAdapters": [
                    {
                        "id": "level-metrics",
                        "path": ".scorecard/telemetry/metrics.json",
                        "criteriaMap": {
                            "game.level.kishotenketsu-and-zero-bypass": {
                                "scoreField": "summary.solvabilityScore",
                                "evidenceTemplate": "Verified {summary.totalLevels} levels ({summary.solvableCount} solvable).",
                                "detractorsField": "detractors",
                                "nextStepsField": "nextSteps",
                            }
                        },
                    },
                    {"id": "evil", "path": "../../etc/passwd", "criteriaMap": {}},
                ]
            }
            (root / "agentic-scorecard.config.json").write_text(json.dumps(cfg), encoding="utf-8")
            (root / "README.md").write_text("# Game\n", encoding="utf-8")
            (root / ".gitignore").write_text(".env\n", encoding="utf-8")

            res = evaluate_telemetry_adapters(root, cfg)
            self.assertEqual(len(res["adaptersLoaded"]), 1)
            self.assertEqual(len(res["errors"]), 1)
            self.assertIn("unsafe path", res["errors"][0])

            ov = res["probeOverrides"]["game.level.kishotenketsu-and-zero-bypass"]
            self.assertEqual(ov["score"], 8.9)
            self.assertEqual(ov["evidence"][0], "Verified 10 levels (10 solvable).")

            probes = run_all_probes(root)
            self.assertEqual(probes["game.level.kishotenketsu-and-zero-bypass"]["score"], 8.9)

    def test_02_content_roster_sqlite_v3_and_renderers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tel_dir = root / ".scorecard" / "telemetry"
            tel_dir.mkdir(parents=True)
            (tel_dir / "roster.json").write_text(
                json.dumps({
                    "artifacts": [
                        {"artifactId": "lvl-01", "title": "Entry", "group": "Ch 1", "score": 8.4, "metrics": {"solvable": True}},
                        {"artifactId": "lvl-02", "title": "Vault", "group": "Ch 2", "score": 5.8, "metrics": {"solvable": False}},
                    ]
                }),
                encoding="utf-8",
            )
            cfg = {
                "contentRoster": {
                    "id": "levels",
                    "title": "Playable Levels Roster",
                    "telemetryPath": ".scorecard/telemetry/roster.json",
                    "minPassScore": 6.5,
                }
            }
            (root / "agentic-scorecard.config.json").write_text(json.dumps(cfg), encoding="utf-8")
            (root / "README.md").write_text("# Game\n", encoding="utf-8")
            (root / ".gitignore").write_text(".env\n", encoding="utf-8")

            roster = load_content_roster(root, cfg)
            self.assertIsNotNone(roster)
            assert roster is not None
            self.assertEqual(roster["artifactCount"], 2)
            self.assertEqual(roster["passingCount"], 1)
            self.assertEqual(roster["failingCount"], 1)
            self.assertEqual(roster["averageScore"], 7.1)

            dossier = generate_target_repo_feedback_report(root, save_to_db=True, include_ops_live=False)
            self.assertEqual(dossier["contentRoster"]["artifactCount"], 2)

            db_path = Path(dossier["workspacePaths"]["dbPath"])
            conn = sqlite3.connect(str(db_path))
            rows = conn.execute("SELECT artifact_id, score, passed FROM artifact_scores ORDER BY artifact_id").fetchall()
            mig_v3 = conn.execute("SELECT version FROM schema_migrations WHERE version = 3").fetchone()
            conn.close()
            self.assertEqual(mig_v3, (3,))
            self.assertEqual(rows, [("lvl-01", 8.4, 1), ("lvl-02", 5.8, 0)])

            md_txt = render_feedback_report_markdown(dossier)
            html_txt = render_interactive_html_report(dossier, markdown_text=md_txt)
            self.assertIn("Playable Levels Roster", md_txt)
            self.assertIn("lvl-01", md_txt)
            self.assertIn("Playable Levels Roster", html_txt)
            self.assertIn("lvl-02", html_txt)


if __name__ == "__main__":
    unittest.main()
