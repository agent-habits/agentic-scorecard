"""Unit & Live HTTP API Tests for Closed-Loop Operational Evidence Reinforcement."""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard import (  # noqa: E402
    OperationalEvidenceStore,
    compute_closed_loop_reinforcement,
    create_scoring_api_server,
    normalize_operational_telemetry,
)


class TestOpsReinforcement(unittest.TestCase):
    def test_01_normalization_divergence_and_sqlite_trend(self) -> None:
        healthy = normalize_operational_telemetry({
            "sourceAdapter": "github-actions+linear",
            "ciPassRatePct": 98.0, "flakeRatePct": 0.5,
            "ticketCycleTimeHours": 12.0, "escapedDefectsCount": 0,
            "mttrMinutes": 15.0, "errorBudgetBurnPct": 5.0,
        })
        self.assertGreater(healthy["scores"]["overallOperationalScore"], 8.5)
        aligned = compute_closed_loop_reinforcement(8.4, healthy)
        self.assertEqual(aligned["correlationStatus"], "ALIGNED")

        degraded = normalize_operational_telemetry({
            "sourceAdapter": "jira+sentry",
            "ciPassRatePct": 72.0, "flakeRatePct": 12.0,
            "ticketCycleTimeHours": 96.0, "escapedDefectsCount": 4,
            "mttrMinutes": 180.0, "errorBudgetBurnPct": 65.0,
        })
        div = compute_closed_loop_reinforcement(8.6, degraded)
        self.assertEqual(div["correlationStatus"], "STATIC_OUTCOME_DIVERGENCE")
        self.assertLess(div["reinforcedCompositeScore"], 8.6)
        self.assertGreaterEqual(len(div["calibrationRecommendations"]), 1)

        with tempfile.TemporaryDirectory() as tmp:
            store = OperationalEvidenceStore(Path(tmp) / "ops.db")
            store.record_snapshot("demo-app", degraded, div)
            imp = compute_closed_loop_reinforcement(8.4, healthy, store.get_history("demo-app"))
            self.assertEqual(imp["processHealthTrend"], "IMPROVING")
            store.record_snapshot("demo-app", healthy, imp)
            summary = store.summarize_process_health("demo-app")
            self.assertEqual(summary["snapshotsCount"], 2)
            self.assertEqual(summary["divergenceCount"], 1)
            self.assertEqual(summary["processHealthTrend"], "IMPROVING")

    def test_02_live_operational_http_endpoints(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "service.db"
            srv = create_scoring_api_server(db_path, host="127.0.0.1", port=0)
            base = f"http://127.0.0.1:{srv.server_address[1]}"
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                req = urllib.request.Request(
                    f"{base}/v1/operational",
                    data=json.dumps({
                        "repoName": "svc-app", "staticScore": 8.5, "sourceAdapter": "github-actions",
                        "ciPassRatePct": 96.0, "flakeRatePct": 1.0, "escapedDefectsCount": 0,
                    }).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=10) as r:
                    self.assertEqual(r.status, 201)
                    posted = json.loads(r.read().decode("utf-8"))
                self.assertTrue(posted["ok"])
                self.assertEqual(posted["reinforcement"]["correlationStatus"], "ALIGNED")

                with urllib.request.urlopen(f"{base}/v1/repos/svc-app/operational", timeout=10) as r:
                    self.assertEqual(r.status, 200)
                    got = json.loads(r.read().decode("utf-8"))
                self.assertEqual(got["snapshotsCount"], 1)
                self.assertEqual(len(got["history"]), 1)
            finally:
                srv.shutdown()
                srv.server_close()


if __name__ == "__main__":
    unittest.main()
