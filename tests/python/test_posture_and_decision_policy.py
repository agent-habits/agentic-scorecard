"""Unit tests for observational posture, companion decision policy, merged AI scores & tooling posture."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.governance_store import GovernancePolicyStore
from agentic_scorecard.posture_reporting import (
    build_observational_posture,
    build_portfolio_posture_summary,
    build_scoring_breakdown,
    build_tooling_posture,
    evaluate_companion_decision_policy,
)
from agentic_scorecard.scan_manager import PortalScanManager, WorkspaceRegistry


class PostureAndDecisionPolicyTests(unittest.TestCase):
    def test_observational_posture_never_emits_block_by_default(self) -> None:
        dossier = {
            "comprehensiveReport": {
                "summary": {"finalScore": 5.8, "gatekeepersPassed": False, "failedGatekeepers": ["sec.auth"]},
                "disciplines": [],
            },
            "liveLlmEvaluation": {
                "primaryModel": "qwen2.5-coder:7b",
                "adversarialModel": "llama3.2:latest",
                "scores": {"staticBaselineScore": 5.6, "liveOllamaCalibratedScore": 6.2, "hybridCompositeScore": 5.81},
                "llmHealthTelemetry": {"batchesExecuted": 2},
                "batchReviews": [],
            },
        }
        bd = build_scoring_breakdown(dossier)
        self.assertTrue(bd["hasAiReview"])
        self.assertEqual(bd["deterministicScore"], 5.6)
        self.assertEqual(bd["aiReviewScore"], 6.2)
        self.assertEqual(bd["mergedScore"], 5.81)
        self.assertEqual(bd["weights"], {"deterministic": 0.65, "aiReview": 0.35})

        posture = build_observational_posture(dossier, reference_score=6.5, open_findings=10, high_or_critical=3)
        self.assertEqual(posture["status"], "gatekeeper_gaps")
        self.assertNotIn("block", posture["label"].lower())
        self.assertIn("1 gatekeeper gap", posture["label"].lower())

        # Default companion decision policy is Observe-only (no decision emitted)
        off = evaluate_companion_decision_policy(posture, None)
        self.assertFalse(off["enabled"])
        self.assertEqual(off["mode"], "observe-only")
        self.assertIsNone(off["decision"])

        # Advisory mode warns without blocking
        adv = evaluate_companion_decision_policy(posture, {"enabled": True, "mode": "advisory", "blockBelowScore": 6.5, "holdBelowScore": 7.0, "blockOnGatekeeperGap": True})
        self.assertEqual(adv["decision"], "advisory")
        self.assertEqual(adv["label"], "Policy advisory")

        # Enforced mode emits Block only when explicitly enabled
        enf = evaluate_companion_decision_policy(posture, {"enabled": True, "mode": "enforced", "blockBelowScore": 6.5, "holdBelowScore": 7.0, "blockOnGatekeeperGap": True})
        self.assertEqual(enf["decision"], "block")
        self.assertEqual(enf["label"], "Policy: Block")

    def test_tooling_posture_prescribe_and_govern_model(self) -> None:
        dossier = {
            "staticAnalysis": {
                "analyzers": [
                    {"analyzerId": "static:srp-module-cohesion-linter", "toolName": "SRP Linter", "configFile": "pyproject.toml"},
                ]
            },
            "discoverySetup": {"testFilesCount": 12, "staticAnalyzers": [".github/workflows/ci.yml"]},
            "liveOperationalEvidence": {"ciActions": {"passRatePct": 93.3, "runsSampled": 15, "latestConclusion": "success"}},
        }
        tp = build_tooling_posture(dossier)
        self.assertEqual(tp["executionModel"], "prescribe-and-govern")
        by_id = {c["id"]: c for c in tp["categories"]}
        self.assertEqual(by_id["linters"]["status"], "detected")
        self.assertEqual(by_id["testing"]["status"], "detected")
        self.assertEqual(by_id["sast"]["status"], "recommended")
        self.assertEqual(by_id["ci_automation"]["status"], "detected")
        self.assertIn("93.3%", by_id["ci_automation"]["operationalNote"])
        self.assertEqual(by_id["scorecard_native"]["role"], "executed-by-scorecard")

        # Real repo profile hydration on repo-scoring itself
        self_root = Path(__file__).resolve().parents[2]
        real_tp = build_tooling_posture({}, repo_root=self_root)
        self.assertGreaterEqual(real_tp["detectedCategoriesCount"], 4)
        real_by_id = {c["id"]: c for c in real_tp["categories"]}
        self.assertEqual(real_by_id["linters"]["status"], "detected")
        self.assertEqual(real_by_id["testing"]["status"], "detected")
        self.assertEqual(real_by_id["ci_automation"]["status"], "detected")

    def test_api_v1_exposes_posture_breakdown_and_persists_decision_policy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "sample"
            repo.mkdir()
            gov = GovernancePolicyStore(Path(tmp))
            reg = WorkspaceRegistry([repo])
            mgr = PortalScanManager(reg, governance_store=gov)
            fake_dossier = {
                "repoName": "sample",
                "targetRepo": str(repo),
                "comprehensiveReport": {
                    "summary": {"finalScore": 6.1, "tier": "C", "gatekeepersPassed": True, "failedGatekeepers": []},
                    "disciplines": [{"id": "engineering-design", "title": "Engineering", "score": 6.1, "weight": 1.0, "tier": "C"}],
                },
                "historyRuns": [],
            }
            router = ApiV1Router(reg, mgr, lambda paths: [{"root": repo, "reportsDir": repo, "dossier": fake_dossier}], governance_store=gov)

            code, _, body = router.handle_get("/api/v1/portfolio", {}) or (0, "", b"")
            self.assertEqual(code, 200)
            pf = json.loads(body.decode("utf-8"))
            self.assertIn("portfolioPosture", pf)
            self.assertFalse(pf["decisionPolicy"]["enabled"])
            row = pf["repos"][0]
            self.assertEqual(row["posture"]["label"], "Near target")
            self.assertFalse(row["policyDecision"]["enabled"])
            self.assertEqual(row["scoringBreakdown"]["modeLabel"], "Deterministic only")

            # Persist opt-in enforced decision policy via API
            pc, _, pb = router.handle_put("/api/v1/governance/org", {"decisionPolicy": {"enabled": True, "mode": "enforced", "blockBelowScore": 6.5, "holdBelowScore": 7.0, "blockOnGatekeeperGap": True}}) or (0, "", b"")
            self.assertEqual(pc, 200)
            self.assertTrue(json.loads(pb.decode("utf-8"))["org"]["decisionPolicy"]["enabled"])

            sc, _, sb = router.handle_get("/api/v1/repos/sample", {}) or (0, "", b"")
            self.assertEqual(sc, 200)
            summary = json.loads(sb.decode("utf-8"))
            self.assertEqual(summary["policyDecision"]["decision"], "block")
            self.assertEqual(summary["toolingPosture"]["executionModel"], "prescribe-and-govern")

            pf_sum = build_portfolio_posture_summary(pf["repos"], {"enabled": False, "mode": "observe-only"})
            self.assertEqual(pf_sum["belowReferenceCount"], 1)
            self.assertEqual(pf_sum["decisionPolicy"]["enforcedBlockCount"], 0)


if __name__ == "__main__":
    unittest.main()
