"""Unit Tests for Self-Provisioned Docker Compose LLM Stack & Hardware Auto-Detect."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard import build_compose_command, detect_host_hardware_profile, validate_docker_stack_files  # noqa: E402


class TestDockerStack(unittest.TestCase):
    def test_01_docker_stack_files_and_contracts_pass(self) -> None:
        check = validate_docker_stack_files(ROOT_DIR)
        self.assertTrue(check["passed"], msg=check)
        self.assertEqual(check["missingFiles"], [])
        self.assertEqual(check["contractErrors"], [])

    def test_02_hardware_auto_detect_apple_silicon_vs_linux_nvidia(self) -> None:
        mac = detect_host_hardware_profile(probe_subprocesses=False, os_name="Darwin", arch="arm64")
        self.assertTrue(mac["isAppleSilicon"])
        self.assertEqual(mac["recommendedMode"], "byo-host")
        self.assertFalse(mac["gpuOverrideEnabled"])

        lin_gpu = detect_host_hardware_profile(probe_subprocesses=False, os_name="Linux", arch="x86_64", has_nvidia=True)
        self.assertFalse(lin_gpu["isAppleSilicon"])
        self.assertEqual(lin_gpu["recommendedMode"], "bundled-llm")
        self.assertTrue(lin_gpu["gpuOverrideEnabled"])

        with tempfile.TemporaryDirectory() as tmp:
            p_gpu = build_compose_command(ROOT_DIR, tmp, mode="auto", gpu="auto", hw_profile=lin_gpu)
            self.assertEqual(p_gpu["mode"], "bundled-llm")
            self.assertEqual(p_gpu["gpuMode"], "nvidia")
            self.assertTrue(any(f.endswith("docker-compose.gpu.yml") for f in p_gpu["composeFiles"]))
            self.assertEqual(p_gpu["env"]["REPO_SCORE_LLM_BASE_URL"], "http://llm-runtime:11434/api/chat")

            p_cpu = build_compose_command(ROOT_DIR, tmp, mode="bundled-llm", gpu="cpu", primary_model="hf.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF:Q4_K_M", hw_profile=lin_gpu)
            self.assertEqual(p_cpu["gpuMode"], "cpu")
            self.assertFalse(any(f.endswith("docker-compose.gpu.yml") for f in p_cpu["composeFiles"]))
            self.assertIn("--profile", p_cpu["command"])
            self.assertIn("hf.co/Qwen/", p_cpu["env"]["REPO_SCORE_PRIMARY_MODEL"])

            p_mac = build_compose_command(ROOT_DIR, tmp, mode="auto", gpu="auto", hw_profile=mac)
            self.assertEqual(p_mac["mode"], "byo-host")
            self.assertEqual(p_mac["env"]["REPO_SCORE_LLM_BASE_URL"], "http://host.docker.internal:11434/api/chat")

    def test_03_deploy_local_stack_cli_dry_run_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.run(
                [sys.executable, str(ROOT_DIR / "src/scripts" / "deploy_local_stack.py"), "--target", tmp, "--mode", "bundled-llm", "--gpu", "cpu", "--dry-run", "--json"],
                cwd=str(ROOT_DIR), capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            parsed = json.loads(proc.stdout)
            self.assertEqual(parsed["mode"], "bundled-llm")
            self.assertEqual(parsed["gpuMode"], "cpu")


if __name__ == "__main__":
    unittest.main()
