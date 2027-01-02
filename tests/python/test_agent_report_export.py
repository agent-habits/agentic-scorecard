"""Tests for coding-agent action brief & multi-format repo / scan-run report exports."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "python"))

from agentic_scorecard.agent_report_exporter import (
    AGENTIC_SCORECARD_SITE_URL, AGENT_HABITS_GUIDE_URL, AGENT_HABITS_URL,
    build_coding_agent_brief_data, export_repo_report, render_coding_agent_brief_markdown,
)
from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.cli import main as cli_main
from agentic_scorecard.feedback_report import write_feedback_report_bundle
from agentic_scorecard.scan_manager import PortalScanManager, WorkspaceRegistry


def _make_dossier(repo_name: str, repo_path: str) -> dict:
    return {
        "repoName": repo_name, "targetRepo": repo_path,
        "workspacePaths": {"reportsDir": f"{repo_path}/.repo-scoring/reports"},
        "detectedArchetypes": ["software-engineering"],
        "configStatus": {"configFound": False, "configPath": None, "standards": {}},
        "tierSummaries": {"comprehensive": {"totalCriteria": 2, "finalScore": 5.4, "tier": "D", "gateAction": "BLOCK", "adversarialChallengesCount": 1}},
        "comprehensiveReport": {
            "summary": {"finalScore": 5.4, "projectedFutureScore": 7.1, "potentialGain": 1.7, "tier": "D", "tierLabel": "D-Tier", "failedGatekeepers": ["eng.solid.srp.file-cohesion (5.00 < 6.50)"], "adversarialChallengesCount": 1},
            "disciplines": [
                {"id": "engineering-design", "title": "Engineering Design", "score": 5.4, "presentScore": 5.4, "futureScore": 7.1, "potentialDelta": 1.7, "status": "FAIL_GATE", "domains": [
                    {"id": "eng.solid-principles", "title": "SOLID", "presentScore": 5.4, "futureScore": 7.1, "potentialDelta": 1.7, "status": "FAIL_GATE", "categories": [
                        {"id": "eng.solid.cat", "title": "Cohesion", "criteria": [
                            {"id": "eng.solid.srp.file-cohesion", "title": "SRP File Cohesion", "score": 5.0, "presentScore": 5.0, "futureScore": 7.0, "potentialDelta": 2.0, "isGatekeeper": True, "gatekeeperPassed": False, "status": "FAIL_GATE",
                             "evidence": ["File src/big.py has 540 lines"], "evidenceItems": ["File src/big.py has 540 lines"],
                             "detractors": [{"issue": "Oversized module src/big.py"}],
                             "nextSteps": [{"action": "Split src/big.py into cohesive helpers"}],
                             "improvementPlaybook": ["Identify distinct responsibilities", "Extract helper module under 320 lines"],
                             "industryStandards": ["SOLID SRP"], "agentInstructions": "Keep edits atomic."},
                        ]},
                    ]},
                ]},
            ],
        },
        "structuralLint": {"summary": {"astLintIssuesCount": 0, "jsonErrorsCount": 0, "maxSourceFile": "src/big.py", "maxSourceLines": 540}, "violations": {"lineViolations": [{"file": "src/big.py", "lines": 540, "limit": 320}]}},
        "componentAudit": {"componentCount": 1, "components": [{"id": "src", "path": "src"}], "anomalies": []},
        "sreObservability": {"throughputMetrics": {"avgMsPerFile": 2.0}, "latencyMetrics": {"totalPipelineMs": 120.0}, "coverage": {"repoCoveragePercentage": 95.0, "totalEvaluatedFiles": 19, "totalRepoFiles": 20}},
        "configAndIntegrationSuggestions": {"suggestedConfig": {}, "missingOperationalIntegrations": []},
        "improvementItems": [],
    }


class TestAgentReportExport(unittest.TestCase):
    def test_brief_data_and_markdown_include_context_links_and_reasoning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "demo"
            (repo / ".repo-scoring").mkdir(parents=True)
            dossier = _make_dossier("demo", str(repo).replace("\\", "/"))
            data = build_coding_agent_brief_data(dossier, repo_root=repo)
            self.assertEqual(data["contextLinks"]["agentHabits"], AGENT_HABITS_URL)
            self.assertEqual(data["contextLinks"]["sevenHabits"], AGENT_HABITS_GUIDE_URL)
            self.assertEqual(data["contextLinks"]["agenticScorecardSite"], AGENTIC_SCORECARD_SITE_URL)
            self.assertGreaterEqual(len(data["prioritizedActions"]), 1)
            self.assertIn("Oversized module src/big.py", data["prioritizedActions"][0]["whyItMatters"])
            self.assertIn("Split src/big.py", " ".join(data["prioritizedActions"][0]["steps"]))

            md = render_coding_agent_brief_markdown(dossier, repo_root=repo)
            for needle in (AGENT_HABITS_URL, AGENT_HABITS_GUIDE_URL, AGENTIC_SCORECARD_SITE_URL, "Why / Reasoning", "Steps to Execute", "Verification Commands", "src/big.py"):
                self.assertIn(needle, md)

            written = write_feedback_report_bundle(dossier, "# Report\n", "<html></html>")
            self.assertIn("agentBriefReport", written)
            self.assertTrue(Path(written["agentBriefReport"]).is_file())

    def test_cli_export_agent_report_stdout_and_json_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "cli-demo"
            repo.mkdir(parents=True)
            dossier = _make_dossier("cli-demo", str(repo).replace("\\", "/"))
            with patch("agentic_scorecard.cli.generate_target_repo_feedback_report", return_value=dossier):
                buf = io.StringIO()
                with redirect_stdout(buf):
                    rc = cli_main(["--target", str(repo), "--export-agent-report", "-"])
                self.assertEqual(rc, 0)
                self.assertIn("# Coding-Agent Action Brief", buf.getvalue())
                self.assertIn(AGENT_HABITS_URL, buf.getvalue())

                out_json = Path(tmp) / "brief.json"
                buf2 = io.StringIO()
                with redirect_stdout(buf2):
                    rc2 = cli_main(["--target", str(repo), "--export-agent-report", str(out_json), "--agent-report-format", "json"])
                self.assertEqual(rc2, 0)
                loaded = json.loads(out_json.read_text(encoding="utf-8"))
                self.assertEqual(loaded["reportType"], "coding-agent-action-brief")
                self.assertEqual(loaded["contextLinks"]["agenticScorecardSite"], AGENTIC_SCORECARD_SITE_URL)

    def test_api_v1_repo_and_scan_history_export_endpoints(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "api-demo"
            (repo / ".repo-scoring" / "reports").mkdir(parents=True)
            dossier = _make_dossier("api-demo", str(repo).replace("\\", "/"))
            reg = WorkspaceRegistry([repo])
            def _load(paths):
                return [{"root": Path(p), "reportsDir": Path(p) / ".repo-scoring" / "reports", "dossier": dossier} for p in paths]
            router = ApiV1Router(reg, PortalScanManager(reg, None), _load)

            code, _, raw = router.handle_get("/api/v1/repos/api-demo/export", {"format": ["agent-md"]})
            self.assertEqual(code, 200)
            payload = json.loads(raw)
            self.assertEqual(payload["format"], "agent-md")
            self.assertIn(AGENT_HABITS_URL, payload["content"])

            code, ctype, raw_dl = router.handle_get("/api/v1/repos/api-demo/export", {"format": ["csv"], "download": ["1"]})
            self.assertEqual(code, 200)
            self.assertTrue(ctype.startswith("text/csv"))
            self.assertIn(b"CriterionID", raw_dl)

            code, _, _ = router.handle_get("/api/v1/repos/api-demo/export", {"format": ["bogus"]})
            self.assertEqual(code, 400)

            fake_det = {"overview": {"runId": "run-42", "createdAt": "2026-12-29T00:00:00Z", "branch": "main", "commitSha": "abc1234", "mode": "static"}, "changes": {"scoreDelta": 0.25, "prevRunId": "run-41"}}
            with patch("agentic_scorecard.platform_api.get_scan_run_detail", return_value=fake_det):
                code, _, raw_scan = router.handle_get("/api/v1/scans/history/api-demo/run-42/export", {"format": ["agent-json"]})
            self.assertEqual(code, 200)
            exp_obj = json.loads(json.loads(raw_scan)["content"])
            self.assertEqual(exp_obj["runContext"]["runId"], "run-42")
            self.assertEqual(exp_obj["runContext"]["scoreDelta"], 0.25)

    def test_unsupported_format_raises(self) -> None:
        with self.assertRaises(ValueError):
            export_repo_report(_make_dossier("x", "."), fmt="invalid")

    def test_component_scoped_brief_cli_and_api_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "comp-demo"
            (repo / "src").mkdir(parents=True)
            (repo / "src" / "big.py").write_text("x = 1\n", encoding="utf-8")
            (repo / "scorecard.yaml").write_text("components:\n  - id: src\n    path: src\n", encoding="utf-8")
            (repo / ".repo-scoring" / "reports").mkdir(parents=True)
            dossier = _make_dossier("comp-demo", str(repo).replace("\\", "/"))
            data = build_coding_agent_brief_data(dossier, repo_root=repo, component_id="src")
            self.assertEqual(data["componentScope"]["id"], "src")
            self.assertTrue(any("--component src" in c for c in data["verificationCommands"]))
            md = render_coding_agent_brief_markdown(dossier, repo_root=repo, component_id="src")
            self.assertIn("**Component Scope:** `src`", md)

            with patch("agentic_scorecard.cli.generate_target_repo_feedback_report", return_value=dossier):
                buf = io.StringIO()
                with redirect_stdout(buf):
                    rc = cli_main(["--target", str(repo), "--export-agent-report", "-", "--component", "src"])
                self.assertEqual(rc, 0)
                self.assertIn("**Component Scope:** `src`", buf.getvalue())

            reg = WorkspaceRegistry([repo])
            router = ApiV1Router(reg, PortalScanManager(reg, None), lambda paths: [{"root": Path(p), "reportsDir": Path(p) / ".repo-scoring" / "reports", "dossier": dossier} for p in paths])
            code, _, raw = router.handle_get("/api/v1/repos/comp-demo/components/src/export", {"format": ["agent-md"]})
            self.assertEqual(code, 200)
            payload = json.loads(raw)
            self.assertEqual(payload["filename"], "comp-demo-src-agent-brief.md")
            self.assertIn("**Component Scope:** `src`", payload["content"])
            code_dl, ctype_dl, raw_dl = router.handle_get("/api/v1/repos/comp-demo/components/src/export", {"format": ["agent-md"], "download": ["1"]})
            self.assertEqual(code_dl, 200)
            self.assertTrue(ctype_dl.startswith("text/markdown"))
            self.assertIn(b"**Component Scope:** `src`", raw_dl)


if __name__ == "__main__":
    unittest.main()
