"""Tests for scannable-vs-binary coverage classification, gap inventory & selective scans."""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

_SRC_PY = str(Path(__file__).resolve().parents[2] / "src" / "python")
if _SRC_PY not in sys.path:
    sys.path.insert(0, _SRC_PY)

from agentic_scorecard.coverage_gaps import compute_repo_coverage_gaps, path_matches_scope, prepare_scoped_scan_overrides
from agentic_scorecard.orchestrator import plan_llm_context_batches
from agentic_scorecard.portal_server import create_portal_server
from agentic_scorecard.sre_observability import _collect_repo_coverage_inventory


class CoverageGapsAndSelectiveScansTests(unittest.TestCase):
    def _build_fixture_repo(self, root: Path) -> dict:
        (root / "src").mkdir(parents=True)
        (root / "public" / "images").mkdir(parents=True)
        (root / "tests").mkdir()
        (root / "src" / "app.py").write_text("def hello():\n    return 'ok'\n", encoding="utf-8")
        (root / "tests" / "test_app.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")
        (root / "public" / "site.webmanifest").write_text('{"name":"demo"}\n', encoding="utf-8")
        (root / "public" / "agent.md").write_text("# Agent\n", encoding="utf-8")
        (root / "public" / "logo.svg").write_text("<svg></svg>\n", encoding="utf-8")
        (root / "public" / "images" / "banner.png").write_bytes(b"\x89PNG\r\n\x1a\n")
        (root / "public" / "images" / "favicon.ico").write_bytes(b"\x00\x00\x01\x00")
        (root / "README.md").write_text("# Demo\n", encoding="utf-8")
        rep_dir = root / ".repo-scoring" / "reports"
        rep_dir.mkdir(parents=True)
        dossier = {
            "repoName": root.name,
            "targetRepo": str(root).replace("\\", "/"),
            "comprehensiveReport": {"summary": {"finalScore": 6.5, "tier": "C"}, "disciplines": []},
            "componentAudit": {"components": [{"id": "src-core", "path": "src", "maturity": "production", "score": 7.2}]},
            "liveLlmEvaluation": {
                "batchReviews": [{"batchId": "b1", "group": "src", "filesEvaluated": ["src/app.py"], "calibratedBatchScore": 7.5}],
            },
        }
        (rep_dir / f"{root.name}-feedback-report.json").write_text(json.dumps(dossier), encoding="utf-8")
        return dossier

    def test_separates_binary_assets_from_scannable_coverage(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "site-demo"
            dossier = self._build_fixture_repo(repo)
            inv = _collect_repo_coverage_inventory(repo)
            pub = next(d for d in inv["directoryBreakdown"] if d["directory"] == "public")
            self.assertEqual(pub["totalFiles"], 5)
            self.assertEqual(pub["scannableFiles"], 3)
            self.assertEqual(pub["evaluatedFiles"], 3)
            self.assertEqual(pub["binaryFiles"], 2)
            self.assertEqual(pub["coveragePercentage"], 100.0)
            self.assertEqual(inv["binaryAssetFiles"], 2)
            self.assertEqual(inv["repoCoveragePercentage"], 100.0)

            gaps = compute_repo_coverage_gaps(repo, dossier)
            self.assertEqual(gaps["staticSummary"]["scannableCoveragePct"], 100.0)
            self.assertEqual(gaps["staticSummary"]["binaryFiles"], 2)
            self.assertEqual(gaps["llmSummary"]["coveredBatches"], 1)
            self.assertGreaterEqual(gaps["llmSummary"]["uncoveredBatches"], 2)
            src_comp = next(c for c in gaps["components"] if c["id"] == "src-core")
            self.assertEqual(src_comp["llmBatchesCovered"], 1)
            self.assertEqual(src_comp["llmCoveragePct"], 100.0)

    def test_selective_batch_planning_and_scope_overrides(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "site-demo"
            self._build_fixture_repo(repo)
            self.assertTrue(path_matches_scope("README.md", ["(root)"]))
            self.assertFalse(path_matches_scope("src/app.py", ["(root)"]))
            self.assertTrue(path_matches_scope("src/app.py", ["src"]))

            only_src = plan_llm_context_batches(repo, include_paths=["src"])
            self.assertEqual(only_src["totalFilesQueued"], 1)
            self.assertEqual(only_src["batches"][0]["filePaths"][0], "src/app.py")

            only_root = plan_llm_context_batches(repo, include_paths=["(root)"])
            self.assertEqual(only_root["totalFilesQueued"], 1)
            self.assertEqual(only_root["batches"][0]["filePaths"][0], "README.md")

            sc, mb, ovr = prepare_scoped_scan_overrides(repo, {"scanScope": "gaps"}, {})
            self.assertEqual(sc, "gaps")
            self.assertEqual(mb, "all")
            self.assertTrue(ovr["onlyUncovered"])
            self.assertEqual(len(ovr["priorBatchReviews"]), 1)

            sc2, mb2, ovr2 = prepare_scoped_scan_overrides(repo, {"scanScope": "full"}, {})
            self.assertEqual(sc2, "full")
            self.assertEqual(mb2, "all")
            self.assertFalse(ovr2["onlyUncovered"])

    def test_live_http_coverage_endpoint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "site-demo"
            self._build_fixture_repo(repo)
            srv = create_portal_server([repo], port=0, portal_mode="next")
            port = srv.server_address[1]
            t = threading.Thread(target=srv.serve_forever, daemon=True)
            t.start()
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/v1/repos/site-demo/coverage") as resp:
                    payload = json.loads(resp.read().decode("utf-8"))
                    self.assertEqual(payload["staticSummary"]["scannableCoveragePct"], 100.0)
                    self.assertEqual(payload["staticSummary"]["binaryFiles"], 2)
                    self.assertGreaterEqual(payload["llmSummary"]["uncoveredBatches"], 2)
            finally:
                srv.shutdown()
                srv.server_close()


if __name__ == "__main__":
    unittest.main()
