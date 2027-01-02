"""Unit tests for `assistant_policy_coauthor.py`: validated Policy Diff Cards & approval gate."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.assistant_engine import chat_with_assistant, execute_assistant_action
from agentic_scorecard.assistant_policy_coauthor import (
    apply_approved_policy_diff, enrich_policy_diff_proposal, validate_policy_diff_params,
)
from agentic_scorecard.assistant_store import AssistantStore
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
                "disciplines": [{
                    "id": "engineering-design", "weight": 1.0, "score": 6.8,
                    "domains": [{"id": "eng.solid-principles", "score": 6.8, "categories": [{"id": "c1", "criteria": [{"id": "eng.solid.srp.file-cohesion", "score": 6.8, "weight": 1.0, "minRequiredScore": 6.5, "isGatekeeper": True, "evidence": [], "detractors": []}]}]}],
                }],
            },
        },
    }]


class TestAssistantPolicyCoauthor(unittest.TestCase):
    def _make_router(self, troot: Path) -> tuple[ApiV1Router, GovernancePolicyStore]:
        reg = WorkspaceRegistry([troot])
        mgr = PortalScanManager(reg)
        gs = GovernancePolicyStore(None)
        return ApiV1Router(reg, mgr, lambda _p: _fake_entries(troot), governance_store=gs), gs

    def test_validate_policy_diff_params_strictness(self) -> None:
        valid = validate_policy_diff_params({
            "scope": "org", "preset": "observe-only", "enforcement": "observe-only",
            "minimumPassScore": 6.5, "strictness": "balanced", "reasoning": "Baseline safely.",
        })
        self.assertEqual(valid["preset"], "observe-only")
        with self.assertRaises(ValueError):
            validate_policy_diff_params({"scope": "org", "preset": "nonexistent-preset"})
        with self.assertRaises(ValueError):
            validate_policy_diff_params({"scope": "org", "minimumPassScore": 12.0})
        with self.assertRaises(ValueError):
            validate_policy_diff_params({"scope": "repo"})
        with self.assertRaises(ValueError):
            validate_policy_diff_params({"scope": "org", "evilKey": True})

    def test_cannot_apply_without_explicit_human_approval(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            router, gs = self._make_router(Path(tmp))
            before = gs.snapshot()
            with self.assertRaises(PermissionError):
                apply_approved_policy_diff(router, {"scope": "org", "minimumPassScore": 7.5}, approved=False)
            with self.assertRaises(PermissionError):
                execute_assistant_action(router, action="propose_policy_diff", params={"scope": "org", "minimumPassScore": 7.5}, approved=False)
            self.assertEqual(gs.snapshot(), before)

    def test_chat_emits_enriched_policy_diff_and_applies_only_after_approval(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            router, gs = self._make_router(Path(tmp))
            st = AssistantStore(None)
            sess = st.create_session(title="Tune org policy", scopes={"governance": True, "portfolio": True})

            proposal = json.dumps([{
                "action": "propose_policy_diff",
                "label": "Switch to Observe Only",
                "reason": "Avoid blocking while baselining.",
                "params": {"scope": "org", "preset": "observe-only", "minimumPassScore": 7.2, "enforcement": "observe-only", "reasoning": "Match onboarding posture."},
            }])
            res = chat_with_assistant(
                router,
                message="Please propose a safer onboarding preset with target 7.2",
                scopes={"governance": True, "portfolio": True},
                allow_actions=True,
                llm_fn=lambda _u, _m, _msgs: f"Here is a proposal.\nPROPOSED_ACTIONS: {proposal}",
            )
            self.assertEqual(len(res["proposedActions"]), 1)
            p = res["proposedActions"][0]["params"]
            self.assertIn("diffRows", p)
            self.assertIn("impactPreview", p)
            self.assertEqual(p["impactPreview"]["newlyBelowThresholdRepos"], 1)
            # Not applied yet!
            self.assertEqual(gs.snapshot()["org"]["minimumPassScore"], 6.5)

            apr = st.create_approval(sess["sessionId"], kind="action", action="propose_policy_diff", label="Switch to Observe Only", params=p)
            decided = st.decide_approval(apr["approvalId"], router, approved=True, decision_reason="Looks good")
            self.assertEqual(decided["status"], "executed")
            self.assertEqual(gs.snapshot()["org"]["minimumPassScore"], 7.2)
            self.assertEqual(gs.snapshot()["org"]["preset"], "observe-only")

    def test_component_scoped_policy_diff_validation_enrichment_and_approval(self) -> None:
        v1 = validate_policy_diff_params({
            "scope": "component", "scopeTarget": "alpha-service::src/api",
            "weight": 2.5, "rollupMode": "isolated", "allowScoreDip": True,
            "maturity": "experimental", "standards": {"idealFileLines": 300, "hardCeilingLines": 600},
        })
        self.assertEqual(v1["scopeTarget"], "alpha-service")
        self.assertEqual(v1["componentId"], "src/api")
        self.assertEqual(v1["weight"], 2.5)
        v2 = validate_policy_diff_params({
            "scope": "component", "scopeTarget": "alpha-service", "componentId": "src/api",
            "maturity": "beta", "allowScoreDip": False,
        })
        self.assertEqual(v2["componentId"], "src/api")
        for bad in (
            {"scope": "component", "scopeTarget": "alpha-service"},
            {"scope": "component", "scopeTarget": "alpha-service::src/api", "weight": -1.0},
            {"scope": "component", "scopeTarget": "alpha-service::src/api", "rollupMode": "bogus"},
            {"scope": "component", "scopeTarget": "alpha-service::src/api", "maturity": "unknown"},
            {"scope": "component", "scopeTarget": "alpha-service::src/api", "allowScoreDip": "yes"},
            {"scope": "component", "scopeTarget": "alpha-service::src/api", "standards": {"idealFileLines": 700, "hardCeilingLines": 400}},
        ):
            with self.assertRaises(ValueError):
                validate_policy_diff_params(bad)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src" / "api").mkdir(parents=True)
            (root / "src" / "api" / "app.py").write_text("x = 1\n", encoding="utf-8")
            (root / "scorecard.yaml").write_text(
                "components:\n  - id: src/api\n    path: src/api\n    weight: 1.0\n", encoding="utf-8",
            )
            router, gs = self._make_router(root)
            enriched = enrich_policy_diff_proposal(router, {
                "scope": "component", "scopeTarget": "alpha-service::src/api",
                "weight": 2.0, "rollupMode": "isolated", "allowScoreDip": True, "maturity": "experimental",
            })
            fields = {r["field"] for r in enriched["diffRows"]}
            self.assertTrue({"weight", "rollupMode", "allowScoreDip", "maturity"}.issubset(fields))
            self.assertIn("impactPreview", enriched)
            with self.assertRaises(PermissionError):
                apply_approved_policy_diff(router, enriched, approved=False)
            self.assertEqual(gs.get_component_policy("alpha-service", "src/api"), {})

            res = apply_approved_policy_diff(router, enriched, approved=True)
            self.assertTrue(res["ok"])
            stored = gs.get_component_policy("alpha-service", "src/api")
            self.assertEqual(stored["weight"], 2.0)
            self.assertEqual(stored["rollupMode"], "isolated")
            self.assertTrue(stored["allowScoreDip"])
            self.assertEqual(stored["maturity"], "experimental")


if __name__ == "__main__":
    unittest.main()
