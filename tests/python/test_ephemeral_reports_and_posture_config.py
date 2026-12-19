"""Tests for Ephemeral `.repo-scoring/reports/` & Optional Configurable Committed Posture Path."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard.repo_config import load_repo_config, resolve_posture_output_paths  # noqa: E402


class TestEphemeralReportsAndPostureConfig(unittest.TestCase):
    def test_01_docs_contains_zero_generated_scan_reports(self) -> None:
        self.assertFalse((ROOT_DIR / "docs" / "reports").exists(), "docs/reports/ must not hold scan outputs")
        self.assertFalse((ROOT_DIR / "docs" / "SCORING_REGISTER.md").exists(), "SCORING_REGISTER.md is generated output and must stay in .repo-scoring/reports/")
        cfg = load_repo_config(ROOT_DIR)
        self.assertFalse(cfg["commitPostureSnapshot"])
        self.assertEqual(cfg["postureSnapshotPath"], ".scorecard/posture")

    def test_02_ephemeral_default_vs_opt_in_configurable_posture_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / ".gitignore").write_text(".repo-scoring/\n", encoding="utf-8")
            (t / "agentic-scorecard.config.json").write_text(
                json.dumps({"commitPostureSnapshot": False, "postureSnapshotPath": "posture/snapshots"}),
                encoding="utf-8",
            )
            def_paths = resolve_posture_output_paths(t)
            self.assertFalse(def_paths["commitPostureSnapshot"])
            self.assertIsNone(def_paths["committedPostureDir"])
            self.assertTrue(def_paths["ephemeralReportsDir"].endswith("/.repo-scoring/reports"))

            opt_paths = resolve_posture_output_paths(t, force_commit=True)
            self.assertTrue(opt_paths["commitPostureSnapshot"])
            self.assertTrue(opt_paths["committedPostureDir"].endswith("/posture/snapshots"))


if __name__ == "__main__":
    unittest.main()
