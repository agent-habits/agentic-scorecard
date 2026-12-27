"""Unit tests for quiet versioning, cross-version migration, SQLite v2 upgrade, components & anomalies."""

from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from agentic_scorecard import (
    SQLiteScoreStore,
    build_version_envelope,
    compare_versioned_runs,
    evaluate_components_and_anomalies,
    generate_target_repo_feedback_report,
    load_rubric_preset,
    migrate_config_dict,
    migrate_score_snapshot,
    render_interactive_html_report,
)


class TestVersioningMigrationAndComponents(unittest.TestCase):
    def test_01_version_envelope_and_migration_snapshot(self) -> None:
        pack = load_rubric_preset("lite")
        env1 = build_version_envelope(pack, {"schemaVersion": "1.0.0"})
        env2 = build_version_envelope(pack, migrate_config_dict({"schemaVersion": "1.0.0"}))
        self.assertEqual(env1["rubricFingerprint"], env2["rubricFingerprint"])
        self.assertEqual(env2["configSchemaVersion"], "1.3.0")

        mutated = json.loads(json.dumps(pack))
        mutated["disciplines"][0]["domains"][0]["categories"][0]["criteria"].append({"id": "new-crit-x", "weight": 1.0})
        env3 = build_version_envelope(mutated, {})
        self.assertNotEqual(env1["rubricFingerprint"], env3["rubricFingerprint"])

        mig = migrate_score_snapshot(
            {"old-crit": 8.0, "retired-crit": 7.0, "shared-crit": 7.5},
            target_ids=["renamed-crit", "shared-crit", "added-crit"],
            rename_map={"old-crit": "renamed-crit"},
        )
        self.assertEqual(mig["migratedScores"], {"renamed-crit": 8.0, "shared-crit": 7.5})
        self.assertEqual(mig["droppedIds"], ["retired-crit"])
        self.assertEqual(mig["addedIds"], ["added-crit"])
        self.assertEqual(mig["renamedApplied"], {"old-crit": "renamed-crit"})

    def test_02_cross_version_comparability_and_intentional_feature_dip(self) -> None:
        standalone = compare_versioned_runs(None, {"currentScore": 6.4})
        self.assertEqual(standalone["comparability"], "STANDALONE")
        self.assertFalse(standalone["regressionDetected"])

        # Same version direct regression & improvement
        base = {"runId": "r1", "staticScore": 7.5, "versionMetadata": {"schemaVersion": "1.3.0", "rubricVersion": "1.0", "rubricFingerprint": "aaa"}, "criterionScores": {"c1": 7.5, "c2": 7.5}}
        reg = compare_versioned_runs(base, {"currentScore": 7.0, "versionMetadata": {"schemaVersion": "1.3.0", "rubricVersion": "1.0", "rubricFingerprint": "aaa"}, "criterionScores": {"c1": 7.0, "c2": 7.0}})
        self.assertEqual(reg["comparability"], "DIRECT")
        self.assertTrue(reg["regressionDetected"])

        # Minor taxonomy update -> overlap-normalized across shared criteria cleanly
        overlap = compare_versioned_runs(
            base,
            {"currentScore": 7.3, "versionMetadata": {"schemaVersion": "1.3.0", "rubricVersion": "1.1", "rubricFingerprint": "bbb"}, "criterionScores": {"c1": 7.6, "c2": 7.6, "c3": 5.0}},
        )
        self.assertEqual(overlap["comparability"], "OVERLAP_NORMALIZED")
        self.assertFalse(overlap["regressionDetected"])
        self.assertGreater(overlap["delta"], 0.0)

        # Major taxonomy overhaul -> non-comparable acceptable loss (does not fail PR gate)
        major_break = compare_versioned_runs(
            base,
            {"currentScore": 5.8, "versionMetadata": {"schemaVersion": "2.0.0", "rubricVersion": "3.0", "rubricFingerprint": "zzz"}, "criterionScores": {"x1": 5.8, "x2": 5.8, "x3": 5.8, "x4": 5.8, "x5": 5.8}},
        )
        self.assertEqual(major_break["comparability"], "NON_COMPARABLE_ACCEPTABLE_LOSS")
        self.assertEqual(major_break["status"], "VERSION_BREAK_ACCEPTABLE_LOSS")
        self.assertFalse(major_break["regressionDetected"])

        # Intentional score dip due to experimental/new feature component
        dip_ok = compare_versioned_runs(
            base,
            {"currentScore": 7.1, "versionMetadata": base["versionMetadata"], "criterionScores": {"c1": 7.1, "c2": 7.1}},
            intentional_dip_components=[{"id": "exp-lab", "maturity": "experimental", "allowScoreDip": True}],
        )
        self.assertEqual(dip_ok["status"], "INTENTIONAL_NEW_FEATURE_DIP")
        self.assertFalse(dip_ok["regressionDetected"])

    def test_03_sqlite_v1_to_v2_idempotent_migration(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_file = Path(tmp) / "legacy.db"
            conn = sqlite3.connect(str(db_file))
            conn.executescript(
                """
                CREATE TABLE runs (
                    run_id TEXT PRIMARY KEY, repo_name TEXT NOT NULL, repo_path TEXT NOT NULL,
                    branch TEXT, commit_sha TEXT, profile TEXT, scan_strategy TEXT, status TEXT,
                    rubric_fingerprint TEXT, static_score REAL, live_score REAL, hybrid_score REAL,
                    tier TEXT, verdict TEXT, files_scanned INTEGER DEFAULT 0, chunks_scanned INTEGER DEFAULT 0,
                    created_at TEXT NOT NULL, completed_at TEXT, summary_json TEXT
                );
                CREATE TABLE discipline_scores (run_id TEXT NOT NULL, discipline_id TEXT NOT NULL, title TEXT, score REAL NOT NULL, PRIMARY KEY (run_id, discipline_id));
                CREATE TABLE criterion_scores (run_id TEXT NOT NULL, criterion_id TEXT NOT NULL, discipline_id TEXT, score REAL NOT NULL, is_gatekeeper INTEGER DEFAULT 0, PRIMARY KEY (run_id, criterion_id));
                INSERT INTO runs (run_id, repo_name, repo_path, branch, commit_sha, profile, status, rubric_fingerprint, static_score, hybrid_score, created_at)
                VALUES ('run-v1', 'demo', '/tmp/demo', 'main', 'abc1234', 'comprehensive', 'COMPLETED', 'oldfp', 7.20, 7.20, '2026-12-01T00:00:00Z');
                """
            )
            conn.commit()
            conn.close()

            store = SQLiteScoreStore(db_path=db_file)
            hist = store.get_repo_history("demo")
            self.assertEqual(len(hist), 1)
            self.assertEqual(hist[0]["runId"], "run-v1")

            comp = store.compare_against_baseline("demo", 7.30, current_version_envelope={"schemaVersion": "1.3.0", "rubricVersion": "2.0.0", "rubricFingerprint": "newfp"})
            self.assertTrue(comp["baselineFound"])

    def test_04_out_of_box_components_architecture_autotags_anomalies_and_clean_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ARCHITECTURE.md").write_text("# Architecture\nCore lives in `src/core`.\n", encoding="utf-8")
            (root / "src" / "core").mkdir(parents=True)
            (root / "src" / "core" / "app.py").write_text("def run():\n    return 1\n", encoding="utf-8")
            (root / "experimental_poc").mkdir()
            (root / "experimental_poc" / "proto1.py").write_text("x = 1\n", encoding="utf-8")
            (root / "experimental_poc" / "proto2.py").write_text("x = 2\n", encoding="utf-8")
            (root / "docs").mkdir()
            (root / "docs" / "README.md").write_text("# Docs\n", encoding="utf-8")

            audit = evaluate_components_and_anomalies(root)
            ids = {c["id"]: c for c in audit["components"]}
            self.assertIn("src-core", ids)
            self.assertTrue(ids["src-core"]["declaredInArchitecture"])
            self.assertIn("core-engine", ids["src-core"]["tags"])
            self.assertIn("experimental_poc", ids)
            self.assertTrue(ids["experimental_poc"]["allowScoreDip"])
            self.assertIn("experimental", ids["experimental_poc"]["tags"])
            codes = {a["code"] for a in audit["anomalies"]}
            self.assertIn("UNCATEGORIZED_COMPONENT", codes)
            self.assertIn("NO_MATCHING_TESTS", codes)

            dossier = generate_target_repo_feedback_report(root, save_to_db=False, include_ops_live=False)
            self.assertEqual(dossier["prRegressionCheck"]["comparability"], "STANDALONE")
            html_out = render_interactive_html_report(dossier)
            visible_html = html_out.split('<textarea id="raw-md"')[0]
            self.assertIn("Subsystems &amp; Components", visible_html)
            for jargon in ("enterprise-strict", "next-step", "quarterly", "aaa-north-star"):
                self.assertNotIn(jargon, visible_html)

    def test_05_non_code_component_scoring_js_wrapper_and_story_exclude(self) -> None:
        from agentic_scorecard import suggest_repo_config_and_integrations

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".github" / "workflows").mkdir(parents=True)
            (root / ".github" / "workflows" / "ci.yml").write_text(
                "name: CI\non:\n  push:\n    branches: [main]\n",
                encoding="utf-8",
            )
            (root / "assets").mkdir()
            (root / "assets" / "manifest.json").write_text('{"version": "1.0"}\n', encoding="utf-8")
            (root / "assets" / "logo.svg").write_text("<svg/>\n", encoding="utf-8")
            (root / "broken_cfg").mkdir()
            (root / "broken_cfg" / "bad.json").write_text("{not-valid-json", encoding="utf-8")
            (root / "css").mkdir()
            (root / "css" / "main.css").write_text("body{color:#000}\n", encoding="utf-8")
            for sub in ("core", "editor", "entities", "stories"):
                (root / "js" / sub).mkdir(parents=True)
                (root / "js" / sub / f"{sub}.js").write_text("export const x = 1;\n", encoding="utf-8")
            (root / "js" / "stories" / "compiled.js").write_text("// data\n" * 1050, encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_assets.py").write_text("def test_assets():\n    assert True\n", encoding="utf-8")

            cfg = {
                "isSelfRepo": False,
                "ignoreDirs": [],
                "excludePaths": [],
                "components": [
                    {"id": "gh", "path": ".github", "maturity": "production", "tags": ["infra-ci"], "scoreIndependently": True, "allowScoreDip": False},
                    {"id": "assets", "path": "assets", "maturity": "production", "tags": ["assets"], "scoreIndependently": True, "allowScoreDip": False},
                ],
            }
            audit = evaluate_components_and_anomalies(root, cfg)
            by_path = {c["path"]: c for c in audit["components"]}
            self.assertGreaterEqual(by_path[".github"]["score"], 7.6, msg=by_path[".github"])
            self.assertGreaterEqual(by_path["assets"]["score"], 7.6, msg=by_path["assets"])
            self.assertLess(by_path["broken_cfg"]["score"], 6.0, msg=by_path["broken_cfg"])
            mismatches = [a for a in audit["anomalies"] if a["code"] == "MATURITY_MISMATCH" and a["componentId"] in ("gh", "assets")]
            self.assertEqual(mismatches, [], msg=mismatches)

            for sub, expected_tag in (("editor", "editor-studio"), ("entities", "core-engine"), ("stories", "worldbuilding-narrative")):
                self.assertIn(f"js/{sub}", by_path)
                self.assertIn(expected_tag, by_path[f"js/{sub}"]["tags"])
            self.assertIn("styles", by_path["css"]["tags"])

            sug = suggest_repo_config_and_integrations(root)
            self.assertIn("js/stories/**", sug["suggestedConfig"]["excludePaths"])


if __name__ == "__main__":
    unittest.main()
