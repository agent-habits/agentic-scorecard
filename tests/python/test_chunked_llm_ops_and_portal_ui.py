"""Unit Tests for 0-Drop Overlapping Chunked LLM Batching, Live GitHub Ops & UI Auditing."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard import (  # noqa: E402
    audit_ui_surface_quality,
    collect_live_operational_evidence,
    generate_target_repo_feedback_report,
    parse_github_remote,
    plan_llm_context_batches,
    render_interactive_html_report,
    render_portfolio_portal_html,
)


class TestChunkedLlmOpsAndPortalUi(unittest.TestCase):
    def test_01_chunked_llm_batches_preserve_all_lines_with_overlap(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            lines = [f"def fn_{i}(x):\n    return x + {i}" for i in range(60)]
            big_text = "\n".join(lines)
            expected_total = len(big_text.splitlines())
            (root / "src" / "huge.py").write_text(big_text, encoding="utf-8")
            (root / "src" / "tiny.py").write_text("VALUE = 42\n", encoding="utf-8")

            plan = plan_llm_context_batches(root, max_batch_chars=900, max_chunk_chars=650, chunk_overlap_lines=6)
            self.assertEqual(plan["linesDroppedCount"], 0)
            self.assertEqual(plan["truncatedFilesCount"], 0)
            self.assertGreaterEqual(plan["chunkedLargeFilesCount"], 1)

            huge_units = [u for b in plan["batches"] for u in b["units"] if u["file"] == "src/huge.py"]
            self.assertGreaterEqual(len(huge_units), 2)
            self.assertEqual(huge_units[0]["startLine"], 1)
            self.assertEqual(huge_units[-1]["endLine"], expected_total)
            self.assertGreater(len(huge_units[0]["symbolOutline"]), 0)
            # Every line index 1..expected_total must be covered with zero gaps
            covered = set()
            for u in huge_units:
                covered.update(range(u["startLine"], u["endLine"] + 1))
            self.assertEqual(covered, set(range(1, expected_total + 1)))

    def test_02_ops_connectors_remote_parse_and_mocked_live_github(self) -> None:
        def fake_fetcher(ep: str) -> object:
            if ep.startswith("repos/") and "/actions/runs" in ep:
                return {"workflow_runs": [
                    {"status": "completed", "conclusion": "success", "created_at": "2026-12-10T01:00:00Z", "updated_at": "2026-12-10T01:00:30Z"},
                    {"status": "completed", "conclusion": "failure", "created_at": "2026-12-10T02:00:00Z", "updated_at": "2026-12-10T02:01:00Z"},
                ]}
            if ep.startswith("repos/") and "/pulls" in ep:
                return [{"state": "closed", "merged_at": "2026-12-10T01:10:00Z"}, {"state": "open", "merged_at": None}]
            if ep.startswith("repos/") and "/issues" in ep:
                return [{"id": 1, "title": "Real Issue"}, {"id": 2, "title": "PR Item", "pull_request": {}}]
            return None

        res = parse_github_remote(ROOT_DIR)
        if res["detected"]:
            target_repo = ROOT_DIR
            self.assertIn(res["repo"], ("repo-scoring", "agentic-scorecard"))
            ops = collect_live_operational_evidence(target_repo, fetcher=fake_fetcher)
        else:
            with tempfile.TemporaryDirectory() as tmp:
                target_repo = Path(tmp) / "agentic-scorecard"
                target_repo.mkdir(parents=True, exist_ok=True)
                subprocess.run(["git", "init"], cwd=target_repo, check=True, capture_output=True)
                subprocess.run(["git", "remote", "add", "origin", "https://github.com/agent-habits/agentic-scorecard.git"], cwd=target_repo, check=True, capture_output=True)
                res = parse_github_remote(target_repo)
                self.assertTrue(res["detected"])
                self.assertIn(res["repo"], ("repo-scoring", "agentic-scorecard"))
                ops = collect_live_operational_evidence(target_repo, fetcher=fake_fetcher)

        self.assertTrue(ops["connected"])
        self.assertEqual(ops["ciActions"]["passRatePct"], 50.0)
        self.assertEqual(ops["pullRequests"]["mergedCount"], 1)
        self.assertEqual(ops["issues"]["openIssuesCount"], 1)
        self.assertGreater(ops["operationalScores"]["ciStabilityScore"], 6.8)

    def test_03_portal_report_and_site_score_high_in_ui_auditor(self) -> None:
        site_html = (ROOT_DIR / "docs/site" / "index.html").read_text(encoding="utf-8")
        site_audit = audit_ui_surface_quality(site_html, "docs/site/index.html")
        self.assertGreaterEqual(site_audit["score"], 9.0, msg=site_audit["improvements"])

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "demo-ui"
            (root / "src").mkdir(parents=True)
            (root / "README.md").write_text("# Demo\n", encoding="utf-8")
            (root / ".gitignore").write_text(".repo-scoring/\n", encoding="utf-8")
            (root / "src" / "app.py").write_text("def run():\n    return 1\n", encoding="utf-8")

            dossier = generate_target_repo_feedback_report(root, profile="comprehensive", include_live_llm=False, include_ops_live=False)
            rep_html = render_interactive_html_report(dossier, markdown_text="# Demo\n")
            rep_audit = audit_ui_surface_quality(rep_html, "report-html")
            self.assertGreaterEqual(rep_audit["score"], 9.0, msg=rep_audit["improvements"])

            portal_html = render_portfolio_portal_html([{"root": root, "reportsDir": root / ".repo-scoring" / "reports", "dossier": dossier}], site_audit=site_audit)
            portal_audit = audit_ui_surface_quality(portal_html, "portal-ui")
            self.assertGreaterEqual(portal_audit["score"], 9.0, msg=portal_audit["improvements"])
            self.assertIn("/api/rescore", json.dumps(portal_html))


if __name__ == "__main__":
    unittest.main()
