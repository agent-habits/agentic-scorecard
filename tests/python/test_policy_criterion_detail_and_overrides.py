"""Tests for per-criterion override persistence, rich policy detail APIs & unpaged aggregation."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "python"))

from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.extensibility import apply_local_rubric_overrides
from agentic_scorecard.finding_aggregator import aggregate_findings_into_collectors
from agentic_scorecard.governance_store import GovernancePolicyStore, apply_runtime_policy_overlay
from agentic_scorecard.rubric_store import RubricStore
from agentic_scorecard.scan_manager import PortalScanManager, WorkspaceRegistry


def _make_dossier(name: str, srp_score: float = 5.2) -> dict:
    return {
        "repoName": name,
        "comprehensiveReport": {
            "summary": {"finalScore": srp_score, "failedGatekeepers": ["eng.solid.srp.file-cohesion"] if srp_score < 6.5 else []},
            "disciplines": [
                {"id": "engineering-design", "title": "Engineering Design", "weight": 2.0, "score": srp_score, "domains": [
                    {"id": "eng.solid-principles", "title": "SOLID Principles", "categories": [
                        {"id": "eng.solid.cat", "criteria": [
                            {"id": "eng.solid.srp.file-cohesion", "title": "SRP File Cohesion", "score": srp_score, "isGatekeeper": True,
                             "evidence": ["Checked 12 files"], "detractors": [{"issue": "Oversized file src/app.py"}],
                             "nextSteps": [{"action": "Split src/app.py into focused modules"}]},
                        ]},
                    ]},
                ]},
            ],
        },
        "componentAudit": {"componentCount": 1, "components": [{"id": "src", "path": "src"}]},
        "structuralLint": {"violations": {}},
    }


class TestPolicyCriterionDetailAndOverrides(unittest.TestCase):
    def test_criterion_overrides_cascade_reset_and_apply_to_pack(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_path = Path(tmp) / "portal-state.json"
            store = GovernancePolicyStore(state_path)
            cid = "eng.solid.srp.file-cohesion"
            store.update_org({"criterionOverrides": {cid: {"weight": 2.5, "minRequiredScore": 7.0, "isGatekeeper": True, "notes": "Org bar"}}})
            store.upsert_group({"name": "Apps", "repos": ["alpha"], "criterionOverrides": {cid: {"minRequiredScore": 7.5, "severity": "critical"}}})
            store.update_repo_policy("alpha", {"criterionOverrides": {cid: {"weight": 3.2, "isGatekeeper": False}}})

            eff = store.resolve_effective_policy("alpha")
            ov = eff["criterionOverrides"][cid]
            self.assertEqual(ov["weight"], 3.2)
            self.assertEqual(ov["minRequiredScore"], 7.5)
            self.assertEqual(ov["isGatekeeper"], False)
            self.assertEqual(ov["severity"], "critical")
            self.assertEqual(ov["notes"], "Org bar")

            cfg = apply_runtime_policy_overlay({}, eff)
            pack = RubricStore(ROOT).load_tier_pack("comprehensive", use_disk_cache=True)
            updated, _ = apply_local_rubric_overrides(tmp, pack, cfg)
            hit = None
            for d in updated["disciplines"]:
                for dm in d["domains"]:
                    for c in dm["categories"]:
                        for cr in c["criteria"]:
                            if cr["id"] == cid:
                                hit = cr
            self.assertIsNotNone(hit)
            self.assertEqual(hit["weight"], 3.2)
            self.assertEqual(hit["minRequiredScore"], 7.5)
            self.assertEqual(hit["isGatekeeper"], False)

            # Reset repo override cleanly
            store.update_repo_policy("alpha", {"criterionOverrides": {cid: None}})
            eff2 = store.resolve_effective_policy("alpha")
            self.assertEqual(eff2["criterionOverrides"][cid]["weight"], 2.5)
            self.assertEqual(eff2["criterionOverrides"][cid]["isGatekeeper"], True)

    def test_policy_criterion_and_custom_policy_endpoints(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            ra, rb = base / "alpha", base / "beta"
            (ra / ".repo-scoring").mkdir(parents=True)
            (rb / ".repo-scoring").mkdir(parents=True)
            (ra / ".github").mkdir(parents=True)
            (ra / ".github" / "CODEOWNERS").write_text("* @team\n", encoding="utf-8")

            reg = WorkspaceRegistry([ra, rb])
            gov = GovernancePolicyStore(base / "portal-state.json")
            gov.update_org({"criterionOverrides": {"eng.solid.srp.file-cohesion": {"minRequiredScore": 7.0}}})
            pol = gov.add_custom_policy({"title": "Require CODEOWNERS", "scope": "org", "severity": "high", "rulePattern": ".github/CODEOWNERS"})

            dossiers = {ra.resolve(): _make_dossier("alpha", 5.2), rb.resolve(): _make_dossier("beta", 8.4)}
            def _load(paths):
                return [{"root": Path(p), "reportsDir": Path(p) / ".repo-scoring" / "reports", "dossier": dossiers[Path(p).resolve()]} for p in paths]
            router = ApiV1Router(reg, PortalScanManager(reg, None), _load, governance_store=gov)

            code, _, raw = router.handle_get("/api/v1/policy/criteria/eng.solid.srp.file-cohesion", {})
            self.assertEqual(code, 200)
            payload = json.loads(raw)
            self.assertEqual(payload["disciplineId"], "engineering-design")
            self.assertEqual(payload["actionSpace"]["actionSubId"], "action:architecture/split-oversized-modules")
            self.assertEqual(payload["scoringSummary"]["reposTotal"], 2)
            self.assertEqual(payload["scoringSummary"]["reposPassing"], 1)
            self.assertEqual(payload["scoringSummary"]["reposFailing"], 1)
            self.assertEqual(len(payload["scoringSummary"]["histogram"]), 4)
            self.assertEqual(len(payload["usageByRepo"]), 2)
            self.assertGreaterEqual(len(payload["violations"]), 1)
            self.assertEqual(payload["policyConfig"]["org"]["override"]["minRequiredScore"], 7.0)

            code, _, raw = router.handle_get(f"/api/v1/policy/custom/{pol['id']}", {})
            self.assertEqual(code, 200)
            cp = json.loads(raw)
            self.assertEqual(cp["summary"]["reposApplicable"], 2)
            self.assertEqual(cp["summary"]["reposPassing"], 1)
            self.assertEqual(cp["summary"]["reposViolating"], 1)
            by_repo = {r["repo"]: r for r in cp["usageByRepo"]}
            self.assertEqual(by_repo["alpha"]["checkStatus"], "pass")
            self.assertEqual(by_repo["beta"]["checkStatus"], "violation")

    def test_collector_aggregation_not_clamped_at_200(self) -> None:
        items = [
            {
                "id": f"fnd-{i:04d}", "repo": f"repo-{i % 5}", "type": "criterion_gap",
                "severity": "medium", "status": "open", "ruleId": "eng.solid.srp.file-cohesion",
                "criterionId": "eng.solid.srp.file-cohesion", "title": f"Gap {i}",
                "actionGroupId": "action:architecture", "actionGroupTitle": "Architecture & Reliability",
                "actionSubId": "action:architecture/split-oversized-modules", "actionSubTitle": "Split oversized modules & SRP bounds",
                "estimatedGain": 0.3, "scoreDelta": 1.2, "priorityIndex": 5.0,
                "effortTier": "simple", "effortLabel": "Simple fix", "valueBand": "high", "valueLabel": "High value",
            }
            for i in range(260)
        ]
        res = aggregate_findings_into_collectors(items, mode="by_action_area", scope="org", hide_trivial=False)
        self.assertEqual(res["rawFindingCount"], 260)
        self.assertEqual(res["items"][0]["memberCount"], 260)


if __name__ == "__main__":
    unittest.main()
