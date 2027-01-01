"""Tests for machine-readable JSON, YAML, pure-scores CSV, and scorecard CSV reports."""

from __future__ import annotations

import csv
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

from agentic_scorecard.agent_report_exporter import export_repo_report
from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.cli import main as cli_main
from agentic_scorecard.feedback_report import write_feedback_report_bundle
from agentic_scorecard.mcp_server import McpServerAdapter
from agentic_scorecard.report_formats import SCORES_CSV_HEADERS
from agentic_scorecard.scan_manager import PortalScanManager, WorkspaceRegistry
from agentic_scorecard.yaml_codec import lint_yaml_text, loads_yaml


def _sample_dossier(name: str, root_path: str) -> dict:
    return {
        "repoName": name,
        "targetRepo": root_path,
        "profile": "standard",
        "workspacePaths": {"reportsDir": f"{root_path}/.repo-scoring/reports"},
        "detectedArchetypes": ["software-engineering"],
        "calibration": {"strictness": "enterprise-strict", "horizon": "next-step"},
        "configStatus": {"configFound": False, "configPath": None, "standards": {}},
        "comprehensiveReport": {
            "profile": "standard",
            "summary": {"finalScore": 6.8, "projectedFutureScore": 7.9, "potentialGain": 1.1, "tier": "C", "tierLabel": "C-Tier", "gatekeepersPassed": False, "failedGatekeepers": ["eng.solid.srp.file-cohesion (5.20 < 6.50)"]},
            "disciplines": [
                {
                    "id": "engineering-design", "title": "Engineering Design", "weight": 1.2,
                    "score": 6.8, "presentScore": 6.8, "futureScore": 7.9, "potentialDelta": 1.1, "status": "FAIL_GATE",
                    "domains": [
                        {
                            "id": "eng.solid", "title": "SOLID", "weight": 1.0,
                            "presentScore": 6.8, "futureScore": 7.9, "potentialDelta": 1.1, "status": "FAIL_GATE",
                            "categories": [
                                {
                                    "id": "eng.solid.cohesion", "title": "Cohesion", "weight": 1.0,
                                    "presentScore": 6.8, "futureScore": 7.9, "potentialDelta": 1.1, "status": "FAIL_GATE",
                                    "criteria": [
                                        {
                                            "id": "eng.solid.srp.file-cohesion", "title": "SRP File Cohesion",
                                            "weight": 1.0, "minRequiredScore": 6.5, "isGatekeeper": True, "gatekeeperPassed": False,
                                            "score": 5.2, "presentScore": 5.2, "futureScore": 7.2, "potentialDelta": 2.0, "status": "FAIL_GATE",
                                            "evidence": ["File src/app.py has 480 lines\twith tabs"], "evidenceItems": ["File src/app.py has 480 lines"],
                                            "detractors": [{"issue": "Oversized file: src/app.py"}],
                                            "nextSteps": [{"action": "Split src/app.py into focused helpers"}],
                                            "improvementPlaybook": ["Identify separate duties", "Extract helper module"],
                                            "recommendedAction": "Split src/app.py into focused helpers",
                                            "industryStandards": ["SOLID SRP"], "agentInstructions": "Keep edits minimal.",
                                        }
                                    ],
                                }
                            ],
                        }
                    ],
                }
            ],
        },
        "structuralLint": {"summary": {"astLintIssuesCount": 0, "jsonErrorsCount": 0, "maxSourceFile": "src/app.py", "maxSourceLines": 480}, "violations": {"lineViolations": [{"file": "src/app.py", "lines": 480, "limit": 350}]}},
        "componentAudit": {"componentCount": 1, "components": [{"id": "src", "path": "src"}], "anomalies": []},
        "improvementItems": [{"itemId": "IMP-1", "priority": "P0", "area": "engineering-design", "title": "[eng.solid.srp.file-cohesion] Split src/app.py", "issue": "Oversized file", "recommendedAction": "Split module", "improvementPlaybook": ["Extract helpers"], "industryStandards": ["SOLID SRP"]}],
    }


class TestMachineReadableReports(unittest.TestCase):
    def test_export_yaml_csv_and_backlog_formats_round_trip(self) -> None:
        dossier = _sample_dossier("mr-demo", ".")
        for fmt in ("agent-yaml", "yaml", "backlog-yaml"):
            exp = export_repo_report(dossier, fmt=fmt)
            self.assertNotIn("\r\n", exp["content"])
            self.assertEqual(lint_yaml_text(exp["content"], exp["filename"]), [])
            parsed = loads_yaml(exp["content"])
            self.assertIsInstance(parsed, dict)
            if fmt == "agent-yaml":
                self.assertEqual(parsed["reportType"], "coding-agent-action-brief")
                self.assertEqual(parsed["repoName"], "mr-demo")
            elif fmt == "backlog-yaml":
                self.assertEqual(len(parsed["items"]), 1)

        bjson = export_repo_report(dossier, fmt="backlog-json")
        self.assertEqual(json.loads(bjson["content"])[0]["id"], "IMP-1")

        scsv = export_repo_report(dossier, fmt="scores-csv")
        self.assertNotIn("\r\n", scsv["content"])
        rows = list(csv.DictReader(io.StringIO(scsv["content"])))
        self.assertEqual(tuple(rows[0].keys()), SCORES_CSV_HEADERS)
        self.assertEqual([r["Level"] for r in rows], ["summary", "discipline", "domain", "category", "criterion"])
        self.assertEqual(rows[0]["Score"], "6.8")
        self.assertEqual(rows[-1]["ID"], "eng.solid.srp.file-cohesion")

        full_csv = export_repo_report(dossier, fmt="csv")
        self.assertNotIn("\r\n", full_csv["content"])
        frows = list(csv.DictReader(io.StringIO(full_csv["content"])))
        self.assertEqual(len(frows[0]), 18)
        self.assertEqual(frows[0]["CriterionID"], "eng.solid.srp.file-cohesion")

    def test_feedback_bundle_writes_all_machine_readable_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "bundle-demo"
            repo.mkdir(parents=True)
            dossier = _sample_dossier("bundle-demo", str(repo).replace("\\", "/"))
            written = write_feedback_report_bundle(dossier, "# Report\n", "<html></html>")
            for key in ("yamlReport", "agentBriefJsonReport", "agentBriefYamlReport", "scoresCsvReport", "scorecardCsvReport"):
                p = Path(written[key])
                self.assertTrue(p.is_file(), f"Missing {key}: {p}")
                self.assertNotIn(b"\r\n", p.read_bytes())

    def test_cli_direct_format_and_export_flags(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "cli-mr"
            repo.mkdir(parents=True)
            dossier = _sample_dossier("cli-mr", str(repo).replace("\\", "/"))
            with patch("agentic_scorecard.cli.generate_target_repo_feedback_report", return_value=dossier):
                out_yaml = Path(tmp) / "brief.yaml"
                with redirect_stdout(io.StringIO()):
                    rc = cli_main(["--target", str(repo), "--export-agent-report", str(out_yaml)])
                self.assertEqual(rc, 0)
                self.assertEqual(lint_yaml_text(out_yaml.read_text(encoding="utf-8"), "brief.yaml"), [])

                out_bl = Path(tmp) / "backlog.yaml"
                with redirect_stdout(io.StringIO()):
                    rc = cli_main(["--target", str(repo), "--export-backlog", str(out_bl)])
                self.assertEqual(rc, 0)
                self.assertEqual(loads_yaml(out_bl.read_text(encoding="utf-8"))["repoName"], "cli-mr")

                fb_buf = io.StringIO()
                with redirect_stdout(fb_buf):
                    rc = cli_main(["--target", str(repo), "--feedback-report", "--out-dir", "-", "--format", "yaml"])
                self.assertEqual(rc, 0)
                self.assertEqual(lint_yaml_text(fb_buf.getvalue(), "fb.yaml"), [])

            disc_buf = io.StringIO()
            with redirect_stdout(disc_buf):
                rc = cli_main(["--discover", "--target", str(ROOT / "examples" / "lightweight-starter"), "--format", "yaml"])
            self.assertEqual(rc, 0)
            self.assertEqual(lint_yaml_text(disc_buf.getvalue(), "discover.yaml"), [])

            scores_out = Path(tmp) / "scores.csv"
            with redirect_stdout(io.StringIO()):
                rc = cli_main(["--target", str(ROOT / "examples" / "lightweight-starter"), "--profile", "lite", "--format", "scores-csv", "-o", str(scores_out)])
            self.assertEqual(rc, 0)
            srows = list(csv.DictReader(io.StringIO(scores_out.read_text(encoding="utf-8"))))
            self.assertEqual(tuple(srows[0].keys()), SCORES_CSV_HEADERS)
            self.assertEqual(srows[0]["Level"], "summary")

    def test_api_v1_and_mcp_export_yaml_and_scores_csv(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "api-mr"
            (repo / ".repo-scoring" / "reports").mkdir(parents=True)
            dossier = _sample_dossier("api-mr", str(repo).replace("\\", "/"))
            reg = WorkspaceRegistry([repo])
            router = ApiV1Router(reg, PortalScanManager(reg, None), lambda paths: [{"root": Path(p), "reportsDir": Path(p) / ".repo-scoring" / "reports", "dossier": dossier} for p in paths])

            code, ctype, raw_yaml = router.handle_get("/api/v1/repos/api-mr/export", {"format": ["agent-yaml"], "download": ["1"]})
            self.assertEqual(code, 200)
            self.assertTrue(ctype.startswith("application/yaml"))
            self.assertEqual(lint_yaml_text(raw_yaml.decode("utf-8"), "a.yaml"), [])

            code, ctype, raw_scsv = router.handle_get("/api/v1/repos/api-mr/export", {"format": ["scores-csv"], "download": ["1"]})
            self.assertEqual(code, 200)
            self.assertTrue(ctype.startswith("text/csv"))
            self.assertIn(b"RepoName,Profile,Strictness,Level", raw_scsv)

            mcp = McpServerAdapter(router)
            res = mcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": "export_repo_report", "arguments": {"repo": "api-mr", "format": "agent-yaml"}}})
            text = res["result"]["content"][0]["text"]
            self.assertFalse(res["result"]["isError"])
            self.assertEqual(lint_yaml_text(text, "mcp.yaml"), [])

    def test_committed_sample_files_are_valid_and_clean(self) -> None:
        sdir = ROOT / "examples" / "machine-readable-reports"
        j_txt = (sdir / "sample-agent-brief.json").read_text(encoding="utf-8")
        y_txt = (sdir / "sample-agent-brief.yaml").read_text(encoding="utf-8")
        sc_txt = (sdir / "sample-scores.csv").read_text(encoding="utf-8")
        fc_txt = (sdir / "sample-scorecard.csv").read_text(encoding="utf-8")

        j_obj = json.loads(j_txt)
        y_obj = loads_yaml(y_txt)
        self.assertEqual(lint_yaml_text(y_txt, "sample-agent-brief.yaml"), [])
        self.assertEqual(j_obj["reportType"], "coding-agent-action-brief")
        self.assertEqual(y_obj["reportType"], "coding-agent-action-brief")
        self.assertEqual(j_obj["repoName"], y_obj["repoName"])

        s_rows = list(csv.DictReader(io.StringIO(sc_txt)))
        self.assertEqual(tuple(s_rows[0].keys()), SCORES_CSV_HEADERS)
        self.assertEqual(s_rows[0]["Level"], "summary")

        f_rows = list(csv.DictReader(io.StringIO(fc_txt)))
        self.assertEqual(len(f_rows[0]), 18)


if __name__ == "__main__":
    unittest.main()
