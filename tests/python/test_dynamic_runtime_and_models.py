"""Unit tests for VRAM-aware model discovery, multi-provider queries & dynamic Docker Compose orchestrator."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.docker_stack import detect_host_hardware_profile
from agentic_scorecard.model_advisor import _is_embedding_model, advise_models_from_catalog, query_openai_compat_models
from agentic_scorecard.portal_state import PortalStateStore
from agentic_scorecard.runtime_orchestrator import execute_compose_action, generate_dynamic_compose, normalize_runtime_config, parse_compose_ps_output
from agentic_scorecard.scan_manager import PortalScanManager, WorkspaceRegistry

ROOT_DIR = Path(__file__).resolve().parents[2]


class TestDynamicRuntimeAndModels(unittest.TestCase):
    def test_vram_aware_advisor_excludes_embeddings_and_oversized_models(self) -> None:
        self.assertTrue(_is_embedding_model("nomic-embed-text:latest", "nomic-bert"))
        self.assertFalse(_is_embedding_model("qwen2.5-coder:7b", "qwen2"))
        models = [
            {"name": "nomic-embed-text:latest", "sizeGB": 0.27, "family": "nomic-bert", "paramBillions": 0.14},
            {"name": "llama3.2:latest", "sizeGB": 2.02, "family": "llama", "paramBillions": 3.2},
            {"name": "qwen2.5-coder:7b", "sizeGB": 4.68, "family": "qwen2", "paramBillions": 7.6},
            {"name": "deepseek-r1:8b", "sizeGB": 5.23, "family": "deepseek2", "paramBillions": 8.2},
            {"name": "qwen3-coder:30b", "sizeGB": 18.56, "family": "qwen3moe", "paramBillions": 30.5},
        ]
        advice = advise_models_from_catalog(models, reachable=True, host_vram_gb=8.0)
        roles = advice["recommendedRoleAssignments"]
        self.assertNotIn("embed", roles["fastFileFirstTriage"])
        self.assertNotIn("30b", roles["codeDisciplineChair"])
        self.assertNotIn("30b", roles["adversarialProsecutor"])
        self.assertIn("chiefArbiter", roles)
        self.assertTrue(advice["crossFamilyAdversarialPair"])
        by_name = {m["name"]: m for m in advice["installedModels"]}
        self.assertFalse(by_name["qwen3-coder:30b"]["fitsVram"])
        self.assertTrue(by_name["qwen2.5-coder:7b"]["fitsVram"])

    def test_openai_compat_model_discovery(self) -> None:
        class _Resp:
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def read(self): return json.dumps({"data": [{"id": "gpt-4o-mini", "owned_by": "openai"}]}).encode("utf-8")
        with patch("urllib.request.urlopen", return_value=_Resp()):
            res = query_openai_compat_models("https://example.test/v1", api_key="sk-test")
        self.assertTrue(res["reachable"])
        self.assertEqual(res["models"][0]["name"], "gpt-4o-mini")

    def test_dynamic_compose_generation_and_warnings(self) -> None:
        hw_gpu = detect_host_hardware_profile(probe_subprocesses=False, os_name="Linux", arch="x86_64", has_nvidia=True, vram_gb=8.0)
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            ws = td / "sample-repo"
            ws.mkdir()
            gen = generate_dynamic_compose(
                ROOT_DIR,
                {"services": {"llmRuntime": True, "scoringDb": True, "scoringService": True}, "gpuMode": "nvidia", "ollamaPort": 11434, "portalPort": 8765, "extraModels": ["deepseek-r1:8b"]},
                {"primaryModel": "qwen2.5-coder:7b", "adversarialModel": "llama3.2:latest", "arbiterModel": "qwen3.5:latest"},
                [ws],
                state_dir=td,
                hw_profile=hw_gpu,
                host_ollama_reachable=True,
                active_portal_port=8765,
                write_files=True,
            )
            self.assertEqual(set(gen["enabledServices"]), {"llm-runtime", "scoring-db", "scoring-service"})
            self.assertIn("driver: nvidia", gen["composeYaml"])
            self.assertIn('REPO_SCORE_ARBITER_MODEL: "qwen3.5:latest"', gen["composeYaml"])
            self.assertIn('REPO_SCORE_EXTRA_MODELS: "deepseek-r1:8b"', gen["composeYaml"])
            self.assertIn("/workspace/repos/sample-repo:ro", gen["composeYaml"])
            self.assertTrue(any("11434" in w for w in gen["warnings"]))
            self.assertTrue(any("8765" in w for w in gen["warnings"]))
            self.assertTrue(Path(gen["composePath"]).is_file())
            self.assertTrue(Path(gen["envPath"]).is_file())

            with self.assertRaises(ValueError):
                generate_dynamic_compose(ROOT_DIR, {"services": {"llmRuntime": True}}, {"primaryModel": "bad;rm -rf /"}, [])

    def test_compose_ps_parsing_and_action_guards(self) -> None:
        arr = parse_compose_ps_output(json.dumps([{"Service": "llm-runtime", "Name": "a", "State": "running", "Ports": "11434->11434"}]))
        self.assertEqual(arr[0]["service"], "llm-runtime")
        ndjson = parse_compose_ps_output('{"Service":"scoring-db","State":"exited"}\n{"Service":"scoring-service","State":"running"}\n')
        self.assertEqual(len(ndjson), 2)
        with tempfile.TemporaryDirectory() as tmp:
            code, res = execute_compose_action(ROOT_DIR, Path(tmp), {"services": {"llmRuntime": True}}, {}, [], "up", confirm=False)
            self.assertEqual(code, 400)
            self.assertIn("confirm=true", res["error"])
            code2, res2 = execute_compose_action(ROOT_DIR, Path(tmp), {"services": {"llmRuntime": True}}, {}, [], "invalid")
            self.assertEqual(code2, 400)
            self.assertIn("Unsupported", res2["error"])

    def test_api_v1_runtime_and_provider_arbiter_masking(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = PortalStateStore(Path(tmp) / "portal-state.json")
            reg = WorkspaceRegistry([], state_store=store)
            mgr = PortalScanManager(reg, state_store=store)
            router = ApiV1Router(reg, mgr, lambda paths: [], state_store=store)

            code, _, raw = router.handle_put("/api/v1/settings/providers", {"provider": "openai-compatible", "baseUrl": "https://api.example/v1", "primaryModel": "m1", "adversarialModel": "m2", "arbiterModel": "m3", "apiKey": "secret-123"})
            self.assertEqual(code, 200)
            body = json.loads(raw)
            self.assertEqual(body["arbiterModel"], "m3")
            self.assertTrue(body["apiKeySet"])
            self.assertNotIn("apiKey", body)

            code, _, raw = router.handle_put("/api/v1/settings/runtime", {"services": {"llmRuntime": True, "scoringDb": True}, "ollamaPort": 11435})
            self.assertEqual(code, 200)
            rt = json.loads(raw)
            self.assertEqual(rt["config"]["ollamaPort"], 11435)
            self.assertEqual(rt["generated"]["enabledServices"], ["llm-runtime", "scoring-db"])
            self.assertTrue(Path(rt["generated"]["composePath"]).is_file())


if __name__ == "__main__":
    unittest.main()
