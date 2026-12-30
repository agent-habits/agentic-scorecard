"""Unit tests for PortalStateStore, folder discovery, sequential AI queue, and live-LLM API fields."""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

_SRC_PY = str(Path(__file__).resolve().parents[2] / "src" / "python")
if _SRC_PY not in sys.path:
    sys.path.insert(0, _SRC_PY)

from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.api_v1_views import build_portfolio_v1, build_repo_summary_v1
from agentic_scorecard.live_pipeline import run_unified_live_model_scoring
from agentic_scorecard.portal_state import (
    PortalStateStore,
    SequentialLlmQueue,
    discover_git_repos_in_dir,
    extract_live_llm_summary,
)
from agentic_scorecard.portal_telemetry import extract_scan_telemetry, extract_telemetry_brief
from agentic_scorecard.scan_manager import PortalScanManager, WorkspaceRegistry
from agentic_scorecard.sre_observability import run_sre_observed_evaluation


class TestPortalPersistenceAndQueue(unittest.TestCase):
    def test_state_store_round_trip_workspaces_providers_and_jobs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo_a = root / "repo-a"
            repo_a.mkdir()
            state_file = root / ".repo-scoring" / "portal-state.json"

            store1 = PortalStateStore(state_file)
            reg1 = WorkspaceRegistry([repo_a], state_store=store1)
            mgr1 = PortalScanManager(reg1, state_store=store1)
            v1_a = ApiV1Router(reg1, mgr1, lambda _p: [], state_store=store1)
            code, _, _ = v1_a.handle_put(
                "/api/v1/settings/providers",
                {"provider": "ollama", "baseUrl": "http://127.0.0.1:11434", "primaryModel": "qwen2.5-coder:7b", "adversarialModel": "llama3.2:latest"},
            )
            self.assertEqual(code, 200)
            store1.save_jobs([{"jobId": "scan-abc", "status": "running", "logs": ["started"]}])

            # Simulate restart with fresh objects loading from the same JSON file.
            store2 = PortalStateStore(state_file)
            reg2 = WorkspaceRegistry([], state_store=store2)
            mgr2 = PortalScanManager(reg2, state_store=store2)
            v1_b = ApiV1Router(reg2, mgr2, lambda _p: [], state_store=store2)

            self.assertEqual([w["name"] for w in reg2.list_workspaces()], ["repo-a"])
            _, _, body = v1_b.handle_get("/api/v1/settings/providers", {})
            prv = json.loads(body.decode("utf-8"))
            self.assertEqual(prv["primaryModel"], "qwen2.5-coder:7b")
            self.assertEqual(prv["adversarialModel"], "llama3.2:latest")
            jobs = mgr2.list_jobs()
            self.assertEqual(len(jobs), 1)
            self.assertEqual(jobs[0]["status"], "cancelled")
            self.assertIn("restart", jobs[0]["stage"].lower())

    def test_discover_git_repos_in_dir_handles_nested_and_skips_hidden(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            direct = root / "alpha"
            (direct / ".git").mkdir(parents=True)
            nested = root / "world-builder-site"
            (nested / "world-builder-site" / ".git").mkdir(parents=True)
            (root / ".hidden" / ".git").mkdir(parents=True)
            (root / "not-a-repo").mkdir()
            (root / "node_modules" / ".git").mkdir(parents=True)
            rep = direct / ".repo-scoring" / "reports" / "alpha-feedback-report.json"
            rep.parent.mkdir(parents=True)
            rep.write_text("{}", encoding="utf-8")

            found = discover_git_repos_in_dir(root, tracked_paths={direct})
            by_name = {f["name"]: f for f in found}
            self.assertEqual(sorted(by_name), ["alpha", "world-builder-site"])
            self.assertTrue(by_name["alpha"]["alreadyTracked"])
            self.assertTrue(by_name["alpha"]["hasExistingReport"])
            self.assertFalse(by_name["world-builder-site"]["alreadyTracked"])

    def test_sequential_llm_queue_runs_fifo_without_overlap(self) -> None:
        order: list[str] = []
        active = 0
        max_active = 0
        lock = threading.Lock()
        done = threading.Event()

        def runner(job_id: str, delay: float) -> None:
            nonlocal active, max_active
            with lock:
                active += 1
                max_active = max(max_active, active)
            time.sleep(delay)
            with lock:
                order.append(job_id)
                active -= 1
                if len(order) == 3:
                    done.set()

        q = SequentialLlmQueue(runner)
        p1 = q.enqueue("j1", 0.04)
        p2 = q.enqueue("j2", 0.02)
        p3 = q.enqueue("j3", 0.01)
        self.assertEqual((p1, p2, p3), (1, 2, 3))
        self.assertTrue(done.wait(timeout=3.0))
        self.assertEqual(order, ["j1", "j2", "j3"])
        self.assertEqual(max_active, 1)

    def test_api_v1_portfolio_and_repo_summary_expose_live_llm_fields(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "demo"
            rep_dir = root / ".repo-scoring" / "reports"
            rep_dir.mkdir(parents=True)
            dossier = {
                "repoName": "demo",
                "discoverySetup": {"repoType": "web-application"},
                "comprehensiveReport": {
                    "summary": {"finalScore": 7.1, "tier": "B", "gateAction": "PASS WITH ADVISORY", "gatekeepersPassed": True},
                    "disciplines": [{"id": "quality", "title": "Quality", "score": 7.1}],
                },
                "liveLlmEvaluation": {
                    "primaryModel": "qwen2.5-coder:7b",
                    "adversarialModel": "llama3.2:latest",
                    "arbiterModel": "qwen2.5-coder:7b",
                    "scores": {"staticBaselineScore": 7.1, "liveOllamaCalibratedScore": 6.4, "hybridCompositeScore": 6.86},
                    "llmHealthTelemetry": {"batchesExecuted": 2, "totalPromptTokens": 4200, "totalOutputTokens": 310, "limitsCheckVerdict": "HEALTHY_NO_LIMIT_ISSUES"},
                    "batchReviews": [{"batchId": "b1", "group": "src", "calibratedBatchScore": 6.4, "filesEvaluated": ["a.py"], "primaryChair": {"proposedChange": "Split helper"}, "adversarialProsecutor": {"verdict": "CONFIRMED"}}],
                },
            }
            entry = {"root": root, "slug": "demo", "reportsDir": rep_dir, "dossier": dossier}
            pf = build_portfolio_v1([entry])
            self.assertEqual(pf["repos"][0]["scanMode"], "live-ollama")
            self.assertEqual(pf["repos"][0]["hybridScore"], 6.86)
            self.assertEqual(pf["repos"][0]["repoType"], "web-application")

            rs = build_repo_summary_v1(entry)
            self.assertTrue(rs["liveLlm"]["enabled"])
            self.assertEqual(rs["liveLlm"]["hybridScore"], 6.86)
            self.assertEqual(rs["discoverySetup"]["repoType"], "web-application")
            self.assertFalse(extract_live_llm_summary({})["enabled"])

    def test_live_pipeline_applies_calibration_to_static_baseline(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.py").write_text("x = 1\n", encoding="utf-8")
            pack = {"id": "t", "disciplines": [{"id": "quality", "title": "Quality", "weight": 1.0, "domains": [{"id": "d", "title": "D", "weight": 1.0, "categories": [{"id": "c", "title": "C", "weight": 1.0, "criteria": [{"id": "k", "title": "K", "weight": 1.0, "depth": "standard", "evidenceTrack": "internal", "isGatekeeper": False}]}]}]}]}
            with mock.patch("agentic_scorecard.live_pipeline.prepare_calibrated_evaluation", return_value=(pack, {"k": {"score": 5.0, "evidence": ["a.py"], "detractors": [{"severity": "minor", "issue": "gap", "impactPoints": 5.0}], "nextSteps": [{"action": "improve", "expectedDelta": 5.0}]}})) as cal_mock, \
                 mock.patch("agentic_scorecard.live_pipeline.plan_llm_context_batches", return_value={"strategy": "dual-cross", "totalFilesQueued": 0, "totalBatches": 0, "batches": []}):
                res = run_unified_live_model_scoring(root, pack, profile="standard", max_batches=1, write_report=False, use_cache=False, strictness="enterprise-strict")
            cal_mock.assert_called_once()
            self.assertEqual(res["scores"]["staticBaselineScore"], 5.0)

    def test_scan_telemetry_preserves_precomputed_timings_and_coverage(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "big.py").write_text("x = 1\n" * 200, encoding="utf-8")
            (root / "small.py").write_text("y = 2\n", encoding="utf-8")
            pack = {"id": "t", "disciplines": [{"id": "quality", "title": "Quality", "weight": 1.0, "domains": [{"id": "d", "title": "D", "weight": 1.0, "categories": [{"id": "c", "title": "C", "weight": 1.0, "criteria": [{"id": "k", "title": "K", "weight": 1.0, "depth": "standard", "evidenceTrack": "internal", "isGatekeeper": True, "gatekeeperThreshold": 6.5}]}]}]}]}
            sre = run_sre_observed_evaluation(
                root, pack, profile="standard",
                precomputed_probes={"k": {"score": 5.0, "evidence": ["big.py"], "detractors": [{"severity": "major", "issue": "gap", "impactPoints": 5.0}], "nextSteps": [{"action": "fix", "expectedDelta": 5.0}]}},
                precomputed_lint={"passed": True, "violations": {}},
                precomputed_timings={"deterministicProbesMs": 12.5, "pythonAstAndSizeLintMs": 7.5},
            )
            self.assertEqual(sre["latencyMetrics"]["deterministicProbesMs"], 12.5)
            self.assertEqual(sre["latencyMetrics"]["pythonAstAndSizeLintMs"], 7.5)
            self.assertGreaterEqual(sre["latencyMetrics"]["totalPipelineMs"], 20.0)
            self.assertEqual(sre["coverage"]["largestFiles"][0]["path"], "big.py")

            dossier = {
                "sreObservability": sre,
                "fullContentScan": {"totalFiles": 2, "totalLinesScanned": 201, "totalChunks": 2, "chunksCachedReused": 1, "chunksFreshlyScanned": 1, "linesDroppedCount": 0},
                "comprehensiveReport": {
                    "summary": {"finalScore": 5.0, "failedGatekeepers": ["k"]},
                    "disciplines": [{"id": "quality", "title": "Quality", "score": 5.0, "domains": [{"id": "d", "categories": [{"id": "c", "criteria": [{"id": "k", "isGatekeeper": True, "score": 5.0, "gatekeeperThreshold": 6.5}]}]}]}],
                },
                "liveLlmEvaluation": {
                    "primaryModel": "qwen2.5-coder:7b", "adversarialModel": "llama3.2:latest",
                    "timings": {"liveModelInferenceMs": 4500.0},
                    "batchPlanSummary": {"totalFilesQueued": 10, "totalBatchesAvailable": 5, "batchesExecutedLive": 2},
                    "llmHealthTelemetry": {"totalFilesSent": 4, "batchesExecuted": 2, "totalPromptTokens": 2000, "totalOutputTokens": 150, "limitsCheckVerdict": "HEALTHY_NO_LIMIT_ISSUES"},
                    "scores": {"staticBaselineScore": 5.0, "liveOllamaCalibratedScore": 6.0, "hybridCompositeScore": 5.35},
                },
            }
            tel = extract_scan_telemetry(dossier)
            self.assertEqual(tel["timings"]["probesMs"], 12.5)
            self.assertEqual(tel["timings"]["astLintMs"], 7.5)
            self.assertEqual(tel["llmCoverage"]["llmFileCoveragePct"], 40.0)
            self.assertEqual(tel["llmCoverage"]["llmBatchCoveragePct"], 40.0)
            self.assertEqual(tel["rubricCoverage"]["criteriaEvaluated"], 1)
            self.assertEqual(tel["rubricCoverage"]["gatekeepersFailed"], 1)
            brief = extract_telemetry_brief(dossier)
            self.assertEqual(brief["llmBatchesExecuted"], 2)
            self.assertEqual(brief["llmTotalBatches"], 5)


if __name__ == "__main__":
    unittest.main()
