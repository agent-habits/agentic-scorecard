"""Unit & API integration tests for full-page AI Copilot config, sessions, memory, queue & approvals."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.assistant_store import AssistantStore
from agentic_scorecard.portal_state import PortalStateStore
from agentic_scorecard.scan_manager import PortalScanManager, WorkspaceRegistry


class TestAssistantCopilotWorkspace(unittest.TestCase):
    def _make_router(self, tmp: Path):
        store = PortalStateStore(tmp / "portal-state.json")
        repo_dir = tmp / "alpha"
        repo_dir.mkdir(parents=True, exist_ok=True)
        reg = WorkspaceRegistry([repo_dir], state_store=store)
        mgr = PortalScanManager(reg, state_store=store)
        router = ApiV1Router(reg, mgr, lambda paths: [], state_store=store)
        return router, store, repo_dir

    def test_config_sessions_memory_persist_across_reload(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            st = AssistantStore(td)
            cfg = st.update_config({"model": "llama3.2:latest", "temperature": 0.4, "maxContextTokens": 16384, "systemInstructions": "Be terse."})
            self.assertEqual(cfg["model"], "llama3.2:latest")
            self.assertEqual(cfg["maxContextTokens"], 16384)
            sess = st.create_session(title="Sprint triage", active_repo="alpha")
            mem = st.add_memory(sess["sessionId"], "Always prioritize quick wins first.")
            st.append_message(sess["sessionId"], "user", "What should I fix?")
            st.append_message(sess["sessionId"], "assistant", "Fix guardrails first.", meta="llama3.2:latest")

            reloaded = AssistantStore(td)
            self.assertEqual(reloaded.get_config()["model"], "llama3.2:latest")
            got = reloaded.get_session(sess["sessionId"])
            self.assertIsNotNone(got)
            self.assertEqual(len(got["messages"]), 2)
            self.assertEqual(got["memory"][0]["text"], "Always prioritize quick wins first.")
            self.assertTrue(reloaded.remove_memory(sess["sessionId"], mem["id"]))
            self.assertEqual(len(reloaded.get_session(sess["sessionId"])["memory"]), 0)

    def test_queue_processing_memory_injection_and_approvals(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            router, _, _ = self._make_router(td)
            st = AssistantStore(td)
            sess = st.create_session(title="Queue test", active_repo="alpha", scopes={"agentHabits": True, "governance": False, "topFindings": False})
            st.add_memory(sess["sessionId"], "Remember: user prefers small atomic PRs.")

            seen_sys = []

            def fake_llm(url, model, msgs):
                seen_sys.append(msgs[0]["content"])
                return (
                    "I recommend checking governance and scanning alpha.\n"
                    'PROPOSED_ACTIONS: [{"action":"start_scan","label":"Scan alpha","params":{"repo":"alpha","mode":"static"}}]\n'
                    'ACCESS_REQUESTS: [{"action":"request_context_access","label":"Unlock governance & findings","params":{"scopes":["governance","topFindings"]}}]'
                )

            task = st.enqueue_task(router, prompt="Triage this finding", title="Collector: guardrails", session_id=sess["sessionId"], item_kind="collector", item_ref={"collectorId": "col-1"}, active_repo="alpha", auto_run=False)
            self.assertEqual(task["status"], "queued")
            done = st.process_task(task["queueId"], router, llm_fn=fake_llm)
            self.assertEqual(done["status"], "awaiting_approval")
            self.assertIn("Remember: user prefers small atomic PRs.", seen_sys[0])
            self.assertEqual(len(done["approvalIds"]), 2)

            pending = st.list_approvals(status="pending", session_id=sess["sessionId"])
            self.assertEqual({p["kind"] for p in pending}, {"action", "access"})
            access_ap = next(p for p in pending if p["kind"] == "access")
            action_ap = next(p for p in pending if p["kind"] == "action")

            # Deny action -> never executes
            denied = st.decide_approval(action_ap["approvalId"], router, approved=False, decision_reason="Not right now")
            self.assertEqual(denied["status"], "denied")

            # Approve access -> unlocks requested scopes on session
            granted = st.decide_approval(access_ap["approvalId"], router, approved=True)
            self.assertEqual(granted["status"], "executed")
            updated_sess = st.get_session(sess["sessionId"])
            self.assertTrue(updated_sess["scopes"]["governance"])
            self.assertTrue(updated_sess["scopes"]["topFindings"])

            # Cancel second queued task
            t2 = st.enqueue_task(router, prompt="Follow up", session_id=sess["sessionId"], auto_run=False)
            cancelled = st.cancel_task(t2["queueId"])
            self.assertEqual(cancelled["status"], "cancelled")

    def test_api_v1_copilot_routes_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            router, _, _ = self._make_router(Path(tmp))
            c, _, raw = router.handle_put("/api/v1/assistant/config", {"model": "llama3.2:latest", "temperature": 0.3, "maxContextTokens": 4096})
            self.assertEqual(c, 200)
            self.assertEqual(json.loads(raw)["config"]["model"], "llama3.2:latest")

            c, _, raw = router.handle_post("/api/v1/assistant/sessions", {"title": "API session", "activeRepo": "alpha"})
            self.assertEqual(c, 201)
            sid = json.loads(raw)["session"]["sessionId"]

            c, _, raw = router.handle_post(f"/api/v1/assistant/sessions/{sid}/memory", {"text": "Keep diffs minimal."})
            self.assertEqual(c, 201)
            mem_id = json.loads(raw)["memory"]["id"]

            c, _, raw = router.handle_post("/api/v1/assistant/approvals", {"sessionId": sid, "kind": "access", "action": "request_context_access", "label": "Read findings", "params": {"scopes": ["topFindings"]}})
            self.assertEqual(c, 201)
            apr_id = json.loads(raw)["approval"]["approvalId"]

            c, _, raw = router.handle_get("/api/v1/assistant/status", {})
            self.assertEqual(c, 200)
            st_body = json.loads(raw)
            self.assertEqual(st_body["pendingApprovalsCount"], 1)
            self.assertEqual(st_body["model"], "llama3.2:latest")

            c, _, raw = router.handle_post(f"/api/v1/assistant/approvals/{apr_id}/decide", {"approved": True})
            self.assertEqual(c, 200)
            self.assertEqual(json.loads(raw)["approval"]["status"], "executed")
            self.assertTrue(json.loads(raw)["session"]["scopes"]["topFindings"])

            c, _, raw = router.handle_delete(f"/api/v1/assistant/sessions/{sid}/memory/{mem_id}")
            self.assertEqual(c, 200)
            c, _, raw = router.handle_delete(f"/api/v1/assistant/sessions/{sid}")
            self.assertEqual(c, 200)


if __name__ == "__main__":
    unittest.main()
