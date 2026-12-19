"""Unit Tests for External Repo Generalization, Configurable Standards, LLM Telemetry & Feedback Report."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard import (  # noqa: E402
    generate_target_repo_feedback_report,
    load_repo_config,
    plan_llm_context_batches,
    render_feedback_report_markdown,
    run_repo_score,
    suggest_repo_config_and_integrations,
)
from agentic_scorecard.orchestrator import build_provider_envelope  # noqa: E402
from agentic_scorecard.repo_config import resolve_line_limits_for_file  # noqa: E402
from agentic_scorecard.sre_observability import run_sre_observed_evaluation  # noqa: E402
from agentic_scorecard import load_rubric_preset  # noqa: E402


def _make_external_repo(root: Path) -> None:
    (root / "backend/app").mkdir(parents=True, exist_ok=True)
    (root / "frontend/src/components/ui").mkdir(parents=True, exist_ok=True)
    (root / "tests").mkdir(parents=True, exist_ok=True)
    (root / "docs").mkdir(parents=True, exist_ok=True)
    (root / "reference").mkdir(parents=True, exist_ok=True)
    (root / "README.md").write_text("# Demo External Repo\n", encoding="utf-8")
    (root / ".gitignore").write_text(".env\n__pycache__/\n", encoding="utf-8")
    (root / ".env.example").write_text("API_KEY=changeme\n", encoding="utf-8")
    (root / "agents.md").write_text("# Agent Guidelines\n", encoding="utf-8")
    (root / "pytest.ini").write_text("[pytest]\ntestpaths = tests\n", encoding="utf-8")
    (root / "docker-compose.yml").write_text("services:\n  api:\n    image: python:3.12\n", encoding="utf-8")
    (root / "backend/app/main.py").write_text("\n".join(["x = 1"] * 40), encoding="utf-8")
    (root / "frontend/src/components/ui/sidebar.tsx").write_text("\n".join(["export const x = 1;"] * 850), encoding="utf-8")
    (root / "tests/test_api.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")
    (root / "docs/ARCH.md").write_text("# Architecture\n", encoding="utf-8")
    (root / "reference/large_fixture.json").write_text('{"ok": true}\n', encoding="utf-8")


class TestExternalRepoGeneralization(unittest.TestCase):
    def test_01_configurable_standards_and_module_scopes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_external_repo(root)
            (root / "repo-score.config.json").write_text(
                json.dumps({
                    "standards": {"idealFileLines": 500, "hardCeilingLines": 900},
                    "moduleScopes": [{"path": "backend", "maxFileLines": 700}],
                    "excludePaths": ["**/components/ui/**", "reference/**"],
                }),
                encoding="utf-8",
            )
            cfg = load_repo_config(root)
            self.assertTrue(cfg["configFound"])
            self.assertEqual(resolve_line_limits_for_file("backend/app/main.py", cfg), (700, 900))
            self.assertEqual(resolve_line_limits_for_file("src/scripts/helper.py", cfg), (500, 900))

    def test_02_external_probes_pass_audit_and_exclude_ui(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_external_repo(root)
            rep = run_repo_score(target_dir=root, profile="comprehensive", check=False)["report"]
            self.assertTrue(rep["summary"]["adversarialAuditPassed"])
            self.assertEqual(rep["summary"]["adversarialChallengesCount"], 0)
            rep_text = json.dumps(rep)
            self.assertNotIn("docs/BACKLOG.md", rep_text)
            self.assertNotIn("sidebar.tsx", rep_text)

            sre = run_sre_observed_evaluation(root, load_rubric_preset("comprehensive"))
            self.assertGreaterEqual(sre["coverage"]["authoredCoveragePercentage"], 90.0)
            self.assertGreaterEqual(sre["findingsSummary"]["staticAnalyzersPassed"], 2)

    def test_03_suggest_config_and_missing_integrations(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_external_repo(root)
            sug = suggest_repo_config_and_integrations(root)
            self.assertFalse(sug["configFound"])
            self.assertIn("backend", sug["suggestedConfig"]["sourceDirs"])
            self.assertIn("frontend/src/components/ui/**", sug["suggestedConfig"]["excludePaths"])
            self.assertGreaterEqual(len(sug["missingOperationalIntegrations"]), 4)

    def test_04_llm_num_ctx_batch_telemetry_and_feedback_markdown(self) -> None:
        env = build_provider_envelope("ollama-local", "llama3.2:latest", "http://127.0.0.1:11434/api/chat", "sys", "usr")
        self.assertEqual(env["body"]["options"]["num_ctx"], 8192)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_external_repo(root)
            (root / "backend/app/big.py").write_text("\n".join(["def fn_line(): return 'x = 12345'"] * 400), encoding="utf-8")
            bp = plan_llm_context_batches(root)
            self.assertEqual(bp["truncatedFilesCount"], 0)
            self.assertEqual(bp["linesDroppedCount"], 0)
            self.assertGreaterEqual(bp["chunkedLargeFilesCount"], 1)
            self.assertGreaterEqual(bp["skippedExcludedCount"], 2)

            dossier = generate_target_repo_feedback_report(root, profile="comprehensive", include_live_llm=False)
            md = render_feedback_report_markdown(dossier)
            self.assertIn("Actionable Improvement Backlog Items", md)
            self.assertIn("Suggested `repo-score.config.json`", md)
            self.assertIn("Missing Operational Data Integrations Checklist", md)


if __name__ == "__main__":
    unittest.main()
