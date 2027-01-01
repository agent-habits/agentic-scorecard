"""Tests for rubric-backed Finding/Collector guidance, effort calibration & Copilot live status/retry."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "python"))

from agentic_scorecard.assistant_api import handle_assistant_get, handle_assistant_post
from agentic_scorecard.assistant_engine import DEFAULT_TIMEOUT_SEC, chat_with_assistant
from agentic_scorecard.assistant_store import AssistantStore
from agentic_scorecard.finding_aggregator import aggregate_findings_into_collectors
from agentic_scorecard.findings_query import enrich_repo_findings


def _env(payload, source="live"):
    return {"source": source, **payload}


class _FakeRouter:
    def __init__(self, state_dir: Path) -> None:
        self._providers = {"provider": "ollama", "primaryModel": "qwen2.5-coder:7b", "baseUrl": "http://127.0.0.1:11434"}
        self.state_store = type("S", (), {"path": state_dir / "state.json"})()
        self._assistant_store = AssistantStore(state_dir)
        self.registry = type("R", (), {"paths": lambda self: [], "list_workspaces": lambda self: []})()

    def load_entries(self, _paths):
        return []


class TestCopilotStatusAndFindingsGuidance(unittest.TestCase):
    def test_saved_guardrail_finding_hydrates_all_5_signals_and_moderate_effort(self) -> None:
        dossier = {
            "comprehensiveReport": {
                "disciplines": [{
                    "id": "ai-agent-development",
                    "title": "AI & Agentic Development Governance",
                    "weight": 1.2,
                    "domains": [{
                        "id": "ai.agent-management-and-governance",
                        "title": "Agent Instructions, Skills & Human-Led Traceability",
                        "categories": [{
                            "id": "ai.gov.instructions-skills-and-traceability",
                            "criteria": [{
                                "id": "ai.gov.agent-instructions-and-skills",
                                "title": "AI Operating Instructions, Skills & Rules",
                                "score": 1.69,
                                "minRequiredScore": 7.25,
                                "isGatekeeper": True,
                            }],
                        }],
                    }],
                }],
            },
        }
        findings = [{
            "id": "fnd-test-1",
            "repo": "agent-management-platform",
            "type": "required_check",
            "severity": "critical",
            "status": "open",
            "ruleId": "ai.gov.agent-instructions-and-skills",
            "title": "AI Operating Instructions, Skills & Rules",
            "score": 1.69,
            "targetScore": 7.25,
            "estimatedGain": 0.78,
            "priorityIndex": 8.5,
            "evidence": ["Verified 0/5 guardrail signals.", "Missing root AI entrypoint file."],
            "remediation": "",
        }]
        enrich_repo_findings(findings, dossier)
        f = findings[0]
        # Never mislabel missing AGENTS.md / docs as "Complete rewrite"
        self.assertEqual(f["effortTier"], "moderate")
        self.assertEqual(f["effortLabel"], "Moderate fix")

        g = f["guidance"]
        self.assertEqual(len(g["checkedSignals"]), 5)
        self.assertTrue(all(s["status"] == "missing" for s in g["checkedSignals"]))
        self.assertIn("Root AI entrypoint file", [s["label"] for s in g["checkedSignals"]])
        self.assertIn("1.69/10", g["howItIsScored"])
        self.assertIsNotNone(g["rankMilestones"])
        self.assertGreaterEqual(len(g["improvementPlan"]), 3)
        self.assertEqual(g["rubricUrl"], "/policy/criteria/ai.gov.agent-instructions-and-skills")

        # Collector floats full guidance up and carries repo score range + member missingSignals
        findings2 = [{**f, "id": "fnd-test-2", "repo": "away-team-game", "score": 4.48}]
        col_res = aggregate_findings_into_collectors([f, findings2[0]], mode="by_rule", scope="org", hide_trivial=False)
        col = col_res["items"][0]
        cg = col["guidance"]
        self.assertEqual(len(cg["checkedSignals"]), 5)
        self.assertIn("1.69–4.48/10", cg["howItIsScored"])
        self.assertGreaterEqual(len(cg["improvementPlan"]), 3)
        self.assertEqual(len(col["members"][0]["missingSignals"]), 5)

    def test_copilot_timeout_stages_fallback_and_retry_api(self) -> None:
        self.assertEqual(DEFAULT_TIMEOUT_SEC, 180)
        with tempfile.TemporaryDirectory() as tmp:
            router = _FakeRouter(Path(tmp))
            st = router._assistant_store
            cfg = st.update_config({"requestTimeoutSec": 240})
            self.assertEqual(cfg["requestTimeoutSec"], 240)
            self.assertEqual(st.update_config({"requestTimeoutSec": 9999})["requestTimeoutSec"], 600)
            st.update_config({"requestTimeoutSec": 240})

            # Empty prose when LLM emits only ACCESS_REQUESTS should produce helpful text
            with mock.patch("agentic_scorecard.assistant_engine.inspect_ollama_status", return_value={"reachable": True, "models": ["qwen2.5-coder:7b"]}):
                stages = []
                res = chat_with_assistant(
                    router,
                    message="Show top findings",
                    allow_actions=True,
                    config_override=cfg,
                    llm_fn=lambda _u, _m, _msgs: 'ACCESS_REQUESTS: [{"action": "request_context_access", "label": "Unlock top findings", "params": {"scopes": ["topFindings"]}}]',
                    on_stage=lambda k, lb: stages.append((k, lb)),
                )
            self.assertTrue(res["reply"])
            self.assertIn("approval request", res["reply"].lower())
            self.assertEqual([s[0] for s in stages], ["building_context", "waiting_for_llm", "finalizing"])

            # Enqueue failing task -> verify status exposes stage & retry re-queues it
            t = st.enqueue_task(router, prompt="Analyze finding fnd-1", title="Finding: test", item_kind="finding", auto_run=False)
            with mock.patch("agentic_scorecard.assistant_engine.inspect_ollama_status", return_value={"reachable": True, "models": ["qwen2.5-coder:7b"]}):
                failed = st.process_task(t["queueId"], router, llm_fn=lambda _u, _m, _msgs: (_ for _ in ()).throw(TimeoutError("timed out")))
            self.assertEqual(failed["status"], "failed")
            self.assertIn("timed out after 240s", failed["error"])

            code, _ct, body = handle_assistant_post(["assistant", "queue", t["queueId"], "retry"], {"runNow": False}, router, _env)
            self.assertEqual(code, 202)
            retried = json.loads(body.decode("utf-8"))["task"]
            self.assertEqual(retried["status"], "queued")
            self.assertEqual(retried["stageLabel"], "Queued for retry")

            with mock.patch("agentic_scorecard.assistant_engine.inspect_ollama_status", return_value={"reachable": True, "models": ["qwen2.5-coder:7b"]}):
                scode, _sct, sbody = handle_assistant_get(["assistant", "status"], router, _env)
            self.assertEqual(scode, 200)
            sdata = json.loads(sbody.decode("utf-8"))
            self.assertEqual(len(sdata["runningTasks"]), 1)
            self.assertEqual(sdata["runningTasks"][0]["queueId"], t["queueId"])


if __name__ == "__main__":
    unittest.main()
