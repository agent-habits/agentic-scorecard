"""Tests for scan history persistence, 3-tier telemetry, posture sanitization, and lastAiRun."""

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

from agentic_scorecard.portal_server import create_portal_server
from agentic_scorecard.posture_reporting import build_observational_posture, build_scoring_breakdown
from agentic_scorecard.scan_history import build_run_telemetry_summary, collect_scan_history, get_scan_run_detail
from agentic_scorecard.score_store import SQLiteScoreStore


def _make_dossier(repo_root: Path, static_score: float, *, live_score: float | None = None, crit_score: float = 5.2, gk_failed: list[str] | None = None) -> dict:
    live = None
    if live_score is not None:
        hybrid = round(static_score * 0.65 + live_score * 0.35, 2)
        live = {
            "provider": "ollama",
            "primaryModel": "qwen2.5-coder:7b",
            "adversarialModel": "llama3.2:latest",
            "arbiterModel": "qwen2.5-coder:7b",
            "debateMode": "dual-cross",
            "timings": {"staticBaselineMs": 320.5, "liveModelInferenceMs": 14200.0, "totalEndToEndMs": 14520.5},
            "scores": {"staticBaselineScore": static_score, "liveOllamaCalibratedScore": live_score, "hybridCompositeScore": hybrid, "tier": "B"},
            "batchPlanSummary": {"totalFilesQueued": 10, "totalBatchesAvailable": 4, "batchesExecutedLive": 2},
            "llmHealthTelemetry": {"configuredNumCtx": 8192, "batchesExecuted": 2, "totalFilesSent": 4, "totalPromptTokens": 3200, "totalOutputTokens": 450, "maxPromptTokensInBatch": 1800, "limitsCheckVerdict": "HEALTHY_NO_LIMIT_ISSUES"},
            "batchReviews": [{"batchId": "b1", "group": "core", "calibratedBatchScore": live_score, "filesEvaluated": ["a.py", "b.py"], "inferenceMs": 7100.0, "adversarialProsecutor": {"verdict": "AGREE"}, "primaryChair": {"proposedChange": "Add tests"}}],
        }
    return {
        "repoName": repo_root.name,
        "targetRepo": str(repo_root).replace("\\", "/"),
        "comprehensiveReport": {
            "summary": {"finalScore": static_score, "tier": "B", "gateAction": "PASS WITH ADVISORY", "profile": "comprehensive", "failedGatekeepers": gk_failed or []},
            "disciplines": [
                {
                    "id": "engineering-design", "title": "Engineering", "score": static_score, "weight": 1.0,
                    "domains": [{"id": "eng.solid", "title": "SOLID", "categories": [{"id": "c1", "criteria": [
                        {"id": "eng.solid.srp.file-cohesion", "title": "File Cohesion", "score": crit_score, "evidence": ["a.py"]},
                    ]}]}],
                },
                {
                    "id": "reliability", "title": "Reliability", "score": crit_score, "weight": 1.0,
                    "domains": [{"id": "rel.obs", "title": "Obs", "categories": [{"id": "c2", "criteria": [
                        {"id": "rel.obs.actionable-diagnostics", "title": "Actionable Diagnostics", "score": crit_score, "isGatekeeper": True, "evidence": ["logs"]},
                    ]}]}],
                },
            ],
        },
        "fullContentScan": {"totalFiles": 12, "totalLinesScanned": 950, "totalChunks": 18, "chunksCachedReused": 6, "chunksFreshlyScanned": 12, "linesDroppedCount": 0},
        "sreObservability": {
            "coverage": {"totalRepoFiles": 15, "totalEvaluatedFiles": 12, "repoCoveragePercentage": 80.0, "totalBytesScanned": 24576},
            "latencyMetrics": {"fileDiscoveryAndCoverageMs": 12.0, "deterministicProbesMs": 95.0, "staticAnalyzersMs": 30.0, "pythonAstAndSizeLintMs": 80.0, "hierarchicalRollupMs": 103.5, "totalPipelineMs": 320.5},
            "throughputMetrics": {"filesPerSecond": 37.4, "peakMemoryKb": 2048.0},
        },
        "liveLlmEvaluation": live,
        "versionMetadata": {"schemaVersion": "1.3.0", "rubricVersion": "1.0.0", "rubricFingerprint": "fp-test"},
    }


class ScanHistoryAndPostureLinksTests(unittest.TestCase):
    def test_save_full_run_persists_telemetry_and_history_computes_deltas(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo_dir = Path(tmp) / "demo-repo"
            rep_dir = repo_dir / ".repo-scoring" / "reports"
            rep_dir.mkdir(parents=True)
            db_path = repo_dir / ".repo-scoring" / "scores.db"
            store = SQLiteScoreStore(db_path=db_path, target_dir=repo_dir)

            d1 = _make_dossier(repo_dir, 5.4, live_score=None, crit_score=4.8)
            r1 = store.save_full_run(repo_dir, d1)
            d1["sqliteRunId"] = r1

            d2 = _make_dossier(repo_dir, 6.2, live_score=7.4, crit_score=6.6)
            r2 = store.save_full_run(repo_dir, d2)
            d2["sqliteRunId"] = r2

            (rep_dir / "demo-repo-feedback-report.json").write_text(json.dumps(d2), encoding="utf-8")

            snap = build_run_telemetry_summary(d2)
            self.assertEqual(snap["mode"], "live-ollama")
            self.assertEqual(snap["tokenomics"]["totalTokens"], 3650)
            self.assertEqual(snap["models"]["primaryModel"], "qwen2.5-coder:7b")
            self.assertEqual(snap["iterations"]["batchesExecuted"], 2)
            self.assertGreater(snap["durationMs"], 14000)

            entries = [{"root": repo_dir, "slug": "demo-repo", "dossier": d2}]
            hist = collect_scan_history(entries, limit=10)
            self.assertEqual(hist["summary"]["totalRuns"], 2)
            self.assertEqual(hist["summary"]["aiRunsCount"], 1)
            self.assertEqual(hist["summary"]["staticRunsCount"], 1)
            self.assertEqual(hist["summary"]["totalTokens"], 3650)
            self.assertIn("qwen2.5-coder:7b", hist["summary"]["modelsObserved"])
            latest = hist["runs"][0]
            self.assertEqual(latest["runId"], r2)
            self.assertEqual(latest["prevRunId"], r1)
            self.assertAlmostEqual(latest["staticDelta"], 0.8, places=2)
            self.assertGreater(latest["scoreDelta"], 0)
            self.assertTrue(latest["hasRichTelemetry"])

            ai_only = collect_scan_history(entries, mode="live-ollama")
            self.assertEqual(ai_only["total"], 1)

            det = get_scan_run_detail(entries[0], r2)
            self.assertIsNotNone(det)
            assert det is not None
            self.assertEqual(det["changes"]["prevRunId"], r1)
            self.assertTrue(any(c["criterionId"] == "eng.solid.srp.file-cohesion" and c["delta"] > 0 for c in det["changes"]["improvedCriteria"]))
            self.assertEqual(det["telemetry"]["tokenomics"]["promptTokens"], 3200)
            self.assertEqual(len(det["telemetry"]["batchReviews"]), 1)

            # Live HTTP endpoint check
            srv = create_portal_server([repo_dir], port=0, portal_mode="next")
            port = srv.server_address[1]
            t = threading.Thread(target=srv.serve_forever, daemon=True)
            t.start()
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/v1/scans/history?limit=5") as resp:
                    payload = json.loads(resp.read().decode("utf-8"))
                    self.assertEqual(payload["total"], 2)
                    self.assertEqual(payload["runs"][0]["runId"], r2)
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/v1/scans/history/demo-repo/{r2}") as resp:
                    d_payload = json.loads(resp.read().decode("utf-8"))
                    self.assertEqual(d_payload["overview"]["runId"], r2)
                    self.assertEqual(d_payload["telemetry"]["models"]["adversarialModel"], "llama3.2:latest")
            finally:
                srv.shutdown()
                srv.server_close()

    def test_posture_sanitizes_legacy_gk_and_surfaces_last_ai_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo_dir = Path(tmp) / "legacy-repo"
            repo_dir.mkdir()
            d = _make_dossier(
                repo_dir,
                5.58,
                live_score=None,
                gk_failed=["rel.obs.actionable-diagnostics (Actionable Detractors, Evidence Citations & Next-Step Directives): scored 5.27 < required 6.44"],
            )
            d["historyRuns"] = [
                {"runId": "run-old-ai", "createdAt": "2026-12-30T00:20:36Z", "staticScore": 5.58, "liveScore": 7.5, "hybridScore": 6.25},
                {"runId": "run-new-static", "createdAt": "2026-12-30T00:48:05Z", "staticScore": 5.58, "liveScore": None, "hybridScore": 5.58},
            ]
            bd = build_scoring_breakdown(d)
            self.assertFalse(bd["hasAiReview"])
            self.assertIsNotNone(bd["lastAiRun"])
            self.assertEqual(bd["lastAiRun"]["runId"], "run-old-ai")
            self.assertAlmostEqual(bd["lastAiRun"]["liveScore"], 7.5, places=2)

            posture = build_observational_posture(d, reference_score=6.5)
            self.assertNotIn("actionable detractors", " ".join(posture["failedGatekeepers"]).lower())
            self.assertIn("Actionable Error Diagnostics & Structured Logging", posture["failedGatekeepers"][0])
            self.assertIn("prior AI review scored 7.50", posture["observations"][0])


if __name__ == "__main__":
    unittest.main()
