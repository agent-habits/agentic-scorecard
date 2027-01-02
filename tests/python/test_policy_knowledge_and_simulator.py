"""Unit tests for `policy_knowledge.py`: Reading Rooms & Live Impact Simulator."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.governance_store import GovernancePolicyStore
from agentic_scorecard.scan_manager import PortalScanManager, WorkspaceRegistry


def _fake_entries(root: Path) -> list[dict]:
    return [{
        "slug": "alpha-service",
        "root": root,
        "reportsDir": str(root),
        "dossier": {
            "repoName": "alpha-service",
            "comprehensiveReport": {
                "summary": {"finalScore": 6.8},
                "disciplines": [
                    {
                        "id": "engineering-design",
                        "weight": 1.5,
                        "score": 8.0,
                        "domains": [{
                            "id": "eng.solid-principles",
                            "score": 8.0,
                            "categories": [{
                                "id": "eng.solid.srp-and-ocp",
                                "criteria": [
                                    {"id": "eng.solid.srp.file-cohesion", "title": "SRP", "score": 8.0, "weight": 1.0, "minRequiredScore": 8.0, "isGatekeeper": True, "evidence": ["ok"], "detractors": []},
                                ],
                            }],
                        }],
                    },
                    {
                        "id": "quality",
                        "weight": 1.5,
                        "score": 5.6,
                        "domains": [{
                            "id": "qual.automated-testing",
                            "score": 5.6,
                            "categories": [{
                                "id": "qual.testing.cat",
                                "criteria": [
                                    {"id": "qual.testing.suite-completeness", "title": "Tests", "score": 5.6, "weight": 1.0, "minRequiredScore": 7.0, "isGatekeeper": True, "evidence": [], "detractors": ["Missing E2E"]},
                                ],
                            }],
                        }],
                    },
                ],
            },
        },
    }]


class TestPolicyKnowledgeAndSimulator(unittest.TestCase):
    def _make_router(self, troot: Path) -> tuple[ApiV1Router, GovernancePolicyStore]:
        reg = WorkspaceRegistry([troot])
        mgr = PortalScanManager(reg)
        gs = GovernancePolicyStore(None)
        router = ApiV1Router(reg, mgr, lambda _p: _fake_entries(troot), governance_store=gs)
        return router, gs

    def test_discipline_and_domain_reading_room_payloads(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            router, _ = self._make_router(Path(tmp))
            c1, _, b1 = router.handle_get("/api/v1/policy/disciplines/engineering-design", {})
            self.assertEqual(c1, 200)
            d1 = json.loads(b1)
            self.assertEqual(d1["disciplineId"], "engineering-design")
            self.assertTrue(d1["summary"])
            self.assertTrue(d1["whatItMeans"])
            self.assertTrue(d1["whyItMatters"])
            self.assertTrue(d1["justification"])
            self.assertGreaterEqual(len(d1["perspectives"]), 3)
            self.assertGreaterEqual(len(d1["references"]), 2)
            self.assertGreaterEqual(d1["domainCount"], 4)

            c2, _, b2 = router.handle_get("/api/v1/policy/domains/eng.solid-principles", {})
            self.assertEqual(c2, 200)
            d2 = json.loads(b2)
            self.assertEqual(d2["disciplineId"], "engineering-design")
            self.assertTrue(d2["summary"])
            self.assertGreaterEqual(len(d2["perspectives"]), 3)
            self.assertGreaterEqual(d2["criteriaCount"], 1)

            c3, _, b3 = router.handle_get("/api/v1/policy/criteria/eng.solid.srp.file-cohesion", {})
            self.assertEqual(c3, 200)
            defn = json.loads(b3)["definition"]
            self.assertTrue(defn.get("whatItMeans"))
            self.assertGreaterEqual(len(defn.get("references") or []), 2)

            c4, _, _ = router.handle_get("/api/v1/policy/disciplines/does-not-exist", {})
            self.assertEqual(c4, 404)
            c5, _, _ = router.handle_get("/api/v1/policy/domains/does-not-exist", {})
            self.assertEqual(c5, 404)

    def test_simulate_policy_change_does_not_mutate_store(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            router, gs = self._make_router(Path(tmp))
            before_snap = gs.snapshot()

            # Raising threshold above 6.8 moves alpha-service to below_threshold
            c1, _, b1 = router.handle_post("/api/v1/policy/simulate", {"scope": "org", "minimumPassScore": 7.5})
            self.assertEqual(c1, 200)
            s1 = json.loads(b1)
            self.assertTrue(s1["simulated"])
            self.assertFalse(s1["mutated"])
            self.assertEqual(s1["summary"]["newlyBelowThresholdRepos"], 1)
            self.assertEqual(s1["repos"][0]["statusBefore"], "passing")
            self.assertEqual(s1["repos"][0]["statusAfter"], "below_threshold")

            # Disabling quality lifts weighted score from 6.8 -> 8.0
            c2, _, b2 = router.handle_post("/api/v1/policy/simulate", {"scope": "org", "disabledDisciplines": ["quality"]})
            self.assertEqual(c2, 200)
            s2 = json.loads(b2)
            self.assertEqual(s2["repos"][0]["scoreBefore"], 6.8)
            self.assertEqual(s2["repos"][0]["scoreAfter"], 8.0)
            self.assertEqual(s2["repos"][0]["scoreDelta"], 1.2)

            # Confirm preset simulation works too
            c3, _, b3 = router.handle_post("/api/v1/policy/simulate", {"scope": "org", "preset": "enterprise-governed"})
            self.assertEqual(c3, 200)
            s3 = json.loads(b3)
            self.assertEqual(s3["repos"][0]["thresholdAfter"], 7.0)

            # Governance store remained completely untouched
            self.assertEqual(gs.snapshot(), before_snap)


if __name__ == "__main__":
    unittest.main()
