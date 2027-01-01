"""Unit tests for configurable Integrations/SIEM, OpenAPI docs, MCP server & AI Assistant."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agentic_scorecard.api_docs import build_openapi_spec
from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.assistant_engine import build_assistant_context, chat_with_assistant, execute_assistant_action
from agentic_scorecard.governance_store import GovernancePolicyStore
from agentic_scorecard.integrations_store import IntegrationsStore, format_siem_payload
from agentic_scorecard.mcp_server import McpServerAdapter
from agentic_scorecard.portal_state import PortalStateStore
from agentic_scorecard.scan_manager import PortalScanManager, WorkspaceRegistry


def _make_router(tmp: Path) -> ApiV1Router:
    repo = tmp / "demo-app"
    repo.mkdir(exist_ok=True)
    fake_dossier = {
        "repoName": "demo-app",
        "targetRepo": str(repo),
        "comprehensiveReport": {
            "summary": {"finalScore": 7.1, "tier": "B", "gatekeepersPassed": True, "failedGatekeepers": []},
            "disciplines": [{"id": "engineering-design", "title": "Engineering", "score": 7.1, "weight": 1.0, "tier": "B", "domains": []}],
        },
        "historyRuns": [],
    }
    st = PortalStateStore(tmp / "portal-state.json")
    gov = GovernancePolicyStore(tmp / "portal-state.json")
    reg = WorkspaceRegistry([repo], state_store=st)
    mgr = PortalScanManager(reg, state_store=st, governance_store=gov)
    return ApiV1Router(reg, mgr, lambda paths: [{"root": repo, "reportsDir": repo, "dossier": fake_dossier}], state_store=st, governance_store=gov)


class PlatformIntegrationsMcpAssistantTests(unittest.TestCase):
    def test_integrations_store_siem_masking_and_formats(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = IntegrationsStore(Path(tmp))
            res = store.update_integration("siem", {"enabled": True, "driver": "webhook-json", "format": "cef", "endpointUrl": "", "authHeader": "Bearer super-secret-xyz", "minSeverity": "info"})
            self.assertTrue(res["config"]["secretConfigured"])
            self.assertNotIn("super-secret-xyz", json.dumps(res))

            # Preserves secret when blank authHeader is sent
            res2 = store.update_integration("siem", {"format": "cef", "authHeader": ""})
            self.assertTrue(res2["config"]["secretConfigured"])

            ev = store.emit_siem_event("scan.completed", severity="high", repo="demo-app", detail={"score": 7.1})
            self.assertTrue(ev["emitted"])
            self.assertEqual(ev["format"], "cef")
            self.assertIn("CEF:0|AgentHabits|AgenticScorecard", ev["event"]["payload"]["raw"])

            ecs = format_siem_payload({"timestamp": "2026-12-30T00:00:00Z", "eventType": "gate.run", "severity": "medium", "repo": "demo", "actor": "portal", "detail": {}}, fmt="ecs")
            self.assertEqual(ecs["service"]["name"], "agentic-scorecard")

    def test_openapi_spec_and_mcp_server_guards(self) -> None:
        spec = build_openapi_spec("0.3.0-alpha.12")
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertIn("/api/v1/mcp", spec["paths"])
        self.assertIn("/api/v1/assistant/chat", spec["paths"])
        self.assertIn("/api/v1/settings/integrations/{id}", spec["paths"])

        with tempfile.TemporaryDirectory() as tmp:
            router = _make_router(Path(tmp))
            mcp = McpServerAdapter(router)
            init = mcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
            self.assertEqual(init["result"]["protocolVersion"], "2024-11-05")

            tools_res = mcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
            names = {t["name"] for t in tools_res["result"]["tools"]}
            self.assertIn("get_portfolio_posture", names)
            self.assertIn("ask_ollama_advisor", names)

            pf = mcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "get_portfolio_posture", "arguments": {}}})
            self.assertFalse(pf["result"]["isError"])
            self.assertIn("demo-app", pf["result"]["content"][0]["text"])

            # Mutating tool blocked by default
            blk = mcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "run_branch_delta_gate", "arguments": {"repo": "demo-app", "branch": "main", "confirm": True}}})
            self.assertTrue(blk["result"]["isError"])
            self.assertIn("disabled", blk["result"]["content"][0]["text"].lower())

            # Resource read
            res_read = mcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 5, "method": "resources/read", "params": {"uri": "scorecard://openapi"}})
            self.assertIn("3.1.0", res_read["result"]["contents"][0]["text"])

    def test_assistant_context_toggles_disabled_llm_and_approval_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            router = _make_router(Path(tmp))
            ctx_small = build_assistant_context(router, {"agentHabits": False, "appDocs": False, "portfolio": True, "activeRepo": False, "topFindings": False, "governance": False})
            ctx_large = build_assistant_context(router, {"agentHabits": True, "appDocs": True, "portfolio": True, "activeRepo": False, "topFindings": True, "governance": True})
            self.assertGreater(ctx_large["estimatedTokens"], ctx_small["estimatedTokens"])
            self.assertEqual(ctx_small["scopeTokens"]["agentHabits"], 0)

            # Disabled cleanly when LLM unreachable
            with patch("agentic_scorecard.assistant_engine.inspect_ollama_status", return_value={"reachable": False, "error": "offline"}):
                dis = chat_with_assistant(router, message="hi", scopes={"portfolio": True})
                self.assertEqual(dis["statusCode"], 503)

            # Mocked Q&A with action proposal
            def fake_llm(_url: str, _model: str, _msgs: list) -> str:
                return 'Your repo demo-app scores 7.10.\nPROPOSED_ACTIONS: [{"action": "update_org_policy", "label": "Rename org", "params": {"name": "Updated Org"}}]'

            ans = chat_with_assistant(router, message="rename org", allow_actions=True, llm_fn=fake_llm)
            self.assertIn("7.10", ans["reply"])
            self.assertEqual(len(ans["proposedActions"]), 1)
            self.assertEqual(ans["proposedActions"][0]["action"], "update_org_policy")

            # Must reject execution without explicit approval
            with self.assertRaises(PermissionError):
                execute_assistant_action(router, action="update_org_policy", params={"name": "Nope"}, approved=False)

            # Executes cleanly when explicitly approved and logs SIEM event
            done = execute_assistant_action(router, action="update_org_policy", params={"name": "Updated Org"}, approved=True)
            self.assertTrue(done["ok"])
            self.assertEqual(router.gov_store.snapshot()["org"]["name"], "Updated Org")
            self.assertTrue(any(e["eventType"] == "assistant.action.update_org_policy" for e in router.integrations_store.recent_siem_events()))


if __name__ == "__main__":
    unittest.main()
