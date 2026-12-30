"""Tests for persistent Org/Group/Repo GovernancePolicyStore, API v1 routes, and runtime overlay."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

_SRC_PY = str(Path(__file__).resolve().parents[2] / "src" / "python")
if _SRC_PY not in sys.path:
    sys.path.insert(0, _SRC_PY)

from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.governance_store import GovernancePolicyStore, apply_runtime_policy_overlay
from agentic_scorecard.scan_manager import PortalScanManager, WorkspaceRegistry


class TestGovernancePoliciesAndOrgStore(unittest.TestCase):
    def test_persistence_precedence_and_custom_policy_lifecycle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state_path = root / ".repo-scoring" / "portal-state.json"
            repo_a = root / "repo-a"
            repo_a.mkdir()
            (repo_a / "agentic-scorecard.config.json").write_text(
                json.dumps({"minimumPassScore": 6.0, "rubricOverrides": {"disabledDisciplines": ["financial"]}}),
                encoding="utf-8",
            )

            s1 = GovernancePolicyStore(state_path)
            s1.update_org({"name": "Acme Platform", "minimumPassScore": 7.0, "disabledDisciplines": ["product", "customer-success"]})
            s1.upsert_group({"name": "Web Apps", "repos": ["repo-a"], "disabledCriteria": ["ux.a11y.contrast"]})
            s1.update_repo_policy("repo-a", {"enabledDisciplines": ["product"], "minimumPassScore": 7.5})
            org_pol = s1.add_custom_policy({"title": "Require CODEOWNERS", "scope": "org", "disciplineId": "reliability", "severity": "high"})
            grp_pol = s1.add_custom_policy({"title": "Check CSP headers", "scope": "group", "scopeTarget": "web-apps", "disciplineId": "security-compliance", "severity": "critical"})
            s1.update_custom_policy(grp_pol["id"], {"enabled": False})

            # Reload from disk to prove persistence.
            s2 = GovernancePolicyStore(state_path)
            eff = s2.resolve_effective_policy("repo-a", repo_a)
            self.assertEqual(eff["orgName"], "Acme Platform")
            self.assertEqual(eff["minimumPassScore"], 7.5)
            self.assertEqual(eff["groups"], ["web-apps"])
            # product was disabled at org but re-enabled at repo-a!
            self.assertNotIn("product", eff["disabledDisciplines"])
            self.assertIn("customer-success", eff["disabledDisciplines"])
            self.assertIn("financial", eff["disabledDisciplines"])
            self.assertEqual(eff["disciplineSources"]["customer-success"], "org")
            self.assertEqual(eff["disciplineSources"]["financial"], "repo-config")
            self.assertIn("ux.a11y.contrast", eff["disabledCriteria"])
            self.assertEqual(eff["criterionSources"]["ux.a11y.contrast"], "group:web-apps")

            by_id = {p["id"]: p for p in eff["customPolicies"]}
            self.assertTrue(by_id[org_pol["id"]]["effectiveEnabled"])
            self.assertFalse(by_id[grp_pol["id"]]["effectiveEnabled"])

            # Runtime overlay merges cleanly without mutating target repo file.
            base_cfg = {"rubricOverrides": {"disabledDisciplines": ["financial"]}, "minimumPassScore": 6.0}
            ov_cfg = apply_runtime_policy_overlay(base_cfg, eff)
            self.assertEqual(ov_cfg["minimumPassScore"], 7.5)
            self.assertIn("customer-success", ov_cfg["rubricOverrides"]["disabledDisciplines"])
            self.assertEqual(len(ov_cfg["runtimeCustomPolicies"]), 1)

            # Repo-level disable of inherited org custom policy.
            s2.update_repo_policy("repo-a", {"disabledCustomPolicies": [org_pol["id"]]})
            eff2 = s2.resolve_effective_policy("repo-a", repo_a)
            self.assertFalse(next(p for p in eff2["customPolicies"] if p["id"] == org_pol["id"])["effectiveEnabled"])

            # Delete custom policy and group.
            self.assertTrue(s2.delete_custom_policy(org_pol["id"]))
            self.assertTrue(s2.delete_group("web-apps"))

    def test_governance_api_v1_and_single_repo_habits_routes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "demo"
            rep_dir = repo / ".repo-scoring" / "reports"
            rep_dir.mkdir(parents=True)
            dossier = {
                "repoName": "demo",
                "comprehensiveReport": {
                    "summary": {"finalScore": 7.0, "tier": "B", "gateAction": "PASS"},
                    "disciplines": [{"id": "agent-habits", "title": "Agent Habits", "score": 7.2, "domains": [{"id": "habits.h1-clearly-bounded-role", "score": 7.2, "categories": [{"criteria": [{"id": "c1"}]}]}]}],
                },
            }
            (rep_dir / "demo-feedback-report.json").write_text(json.dumps(dossier), encoding="utf-8")
            gov = GovernancePolicyStore(None)
            reg = WorkspaceRegistry([repo])
            mgr = PortalScanManager(reg, governance_store=gov)
            v1 = ApiV1Router(reg, mgr, lambda ps: [{"root": p, "reportsDir": p / ".repo-scoring" / "reports", "dossier": dossier} for p in ps], governance_store=gov)

            code, _, _ = v1.handle_put("/api/v1/governance/org", {"name": "Test Org", "minimumPassScore": 7.2})
            self.assertEqual(code, 200)
            code, _, body = v1.handle_post("/api/v1/governance/groups", {"name": "Core Apps", "repos": ["demo"]})
            self.assertEqual(code, 201)
            code, _, body = v1.handle_post("/api/v1/governance/policies", {"title": "No secrets", "scope": "org", "severity": "critical"})
            self.assertEqual(code, 201)
            pid = json.loads(body.decode("utf-8"))["policy"]["id"]
            code, _, body = v1.handle_get("/api/v1/governance/effective", {"repo": ["demo"]})
            self.assertEqual(code, 200)
            eff = json.loads(body.decode("utf-8"))
            self.assertEqual(eff["orgName"], "Test Org")
            self.assertEqual(eff["groups"], ["core-apps"])
            self.assertEqual(len(eff["customPolicies"]), 1)
            code, _, _ = v1.handle_delete(f"/api/v1/governance/policies/{pid}")
            self.assertEqual(code, 200)

            code, _, hbody = v1.handle_get("/api/v1/repos/demo/habits", {})
            self.assertEqual(code, 200)
            hab = json.loads(hbody.decode("utf-8"))
            self.assertEqual(hab["repoCount"], 1)
            self.assertEqual(hab["habits"][0]["repos"]["demo"], 7.2)


if __name__ == "__main__":
    unittest.main()
