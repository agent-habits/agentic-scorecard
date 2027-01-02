"""End-to-End Integration Matrix across Modes, Tiers, Runtimes, Mock LLMs, Docker & Delivery Channels."""

from __future__ import annotations

import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
import zipfile
from pathlib import Path
from typing import Any, Dict

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

import agentic_scorecard  # noqa: E402
from agentic_scorecard.live_pipeline import run_unified_live_model_scoring  # noqa: E402
from agentic_scorecard.llm import dogfood_with_live_llm  # noqa: E402


def _make_sample_repo(dest: Path) -> None:
    (dest / "src").mkdir(parents=True, exist_ok=True)
    (dest / "tests").mkdir(parents=True, exist_ok=True)
    (dest / "docs").mkdir(parents=True, exist_ok=True)
    (dest / ".gitignore").write_text(".repo-scoring/\n.env\n", encoding="utf-8", newline="\n")
    (dest / "README.md").write_text("# Sample E2E App\n\nMinimal verifiable repository.\n", encoding="utf-8", newline="\n")
    (dest / "docs" / "BACKLOG.md").write_text("# Backlog\n\n- TASK-01: Starter Governance\n", encoding="utf-8", newline="\n")
    (dest / "src" / "app.py").write_text('"""Sample module."""\n\n\ndef add(a: int, b: int) -> int:\n    return a + b\n', encoding="utf-8", newline="\n")
    (dest / "tests" / "test_app.py").write_text(
        '"""Sample test."""\n\nimport unittest\n\n\nclass AppTest(unittest.TestCase):\n    def test_add(self) -> None:\n        self.assertEqual(1 + 1, 2)\n',
        encoding="utf-8",
        newline="\n",
    )


def _run_py(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "PYTHONPATH": str(ROOT_DIR / "src" / "python"), "PYTHONIOENCODING": "utf-8"}
    return subprocess.run([sys.executable, "-m", "agentic_scorecard", *args], cwd=cwd or ROOT_DIR, env=env, capture_output=True, text=True, check=False)


def _run_node(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["node", str(ROOT_DIR / "src" / "node" / "bin" / "agentic-scorecard.mjs"), *args], cwd=cwd or ROOT_DIR, capture_output=True, text=True, check=False)


class _MockLlmHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length") or 0)
        _ = self.rfile.read(length)
        payload = {
            "score": 7.6,
            "verdict": "CONFIRMED",
            "rationale": "Deterministic files and tests verified in mock E2E endpoint.",
            "proposedChange": "Add boundary assertions in tests/test_app.py.",
            "adversarialNote": "Confirmed non-inflated evaluation.",
            "llmVerifiedScore": 7.5,
            "nextStep": "Expand negative test assertions.",
        }
        content = json.dumps(payload)
        if "/api/chat" in self.path:
            resp = {"model": "qwen2.5-coder:7b", "message": {"role": "assistant", "content": content}}
        else:
            resp = {"choices": [{"message": {"role": "assistant", "content": content}}]}
        raw = json.dumps(resp).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


class AllModesAndChannelsE2ETests(unittest.TestCase):
    def test_01_all_4_tiers_monotonic_criteria_and_profiles(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "tier-demo"
            _make_sample_repo(repo)
            counts: Dict[str, int] = {}
            for tier in ("lite", "standard", "comprehensive", "full-catalog"):
                res = agentic_scorecard.run_repo_score(repo, profile=tier, mode="once", evidence_track="combined", min_score=1.0, auto_discover=False)
                counts[tier] = int(res["reportSummary"]["totalCriteria"])
            self.assertEqual(counts, {"lite": 10, "standard": 62, "comprehensive": 105, "full-catalog": 217})
            self.assertTrue(counts["lite"] < counts["standard"] < counts["comprehensive"] < counts["full-catalog"])
            disc_counts = {t: int(agentic_scorecard.run_repo_score(repo, profile=t, mode="once", evidence_track="combined", min_score=1.0)["reportSummary"]["totalCriteria"]) for t in ("lite", "standard", "comprehensive", "full-catalog")}
            self.assertEqual(disc_counts["full-catalog"], 217)
            self.assertTrue(disc_counts["lite"] < disc_counts["standard"] < disc_counts["comprehensive"] < disc_counts["full-catalog"])

    def test_02_all_4_modes_once_periodic_pr_diff_and_ticket_intent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "modes-demo"
            _make_sample_repo(repo)
            brief = Path(tmp) / "ticket.json"
            brief.write_text(json.dumps({"ticketId": "TASK-01", "title": "Starter", "expectedDeliverables": ["src/app.py"]}), encoding="utf-8")

            for target, extra in (
                (repo, ["--mode", "once", "--profile", "lite", "--no-write"]),
                (repo, ["--mode", "periodic", "--cadence", "weekly", "--profile", "lite", "--no-write"]),
                (repo, ["--mode", "pr-diff", "--profile", "lite", "--no-write"]),
                (repo, ["--mode", "ticket-intent", "--ticket", "TASK-01", "--ticket-file", str(brief), "--profile", "lite", "--no-write"]),
            ):
                p = _run_node("--target", str(target), *extra)
                self.assertEqual(p.returncode, 0, msg=f"{extra} failed: {p.stdout}\n{p.stderr}")
            pr_gate = _run_py("--target", str(ROOT_DIR), "--pr-gate", "--check", "--min-score", "6.5")
            self.assertEqual(pr_gate.returncode, 0, msg=pr_gate.stdout + "\n" + pr_gate.stderr)

    def test_03_standalone_python_and_node_clis_isolated_temp_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "cli-demo"
            _make_sample_repo(repo)
            py_tmp = _run_py("--target", str(repo), "--profile", "standard")
            self.assertEqual(py_tmp.returncode, 0, msg=py_tmp.stdout + "\n" + py_tmp.stderr)
            self.assertIn("Score:", py_tmp.stdout)
            js_tmp = _run_node("--target", str(repo), "--profile", "standard", "--no-write")
            self.assertEqual(js_tmp.returncode, 0, msg=js_tmp.stdout + "\n" + js_tmp.stderr)
            self.assertIn("Score:", js_tmp.stdout)

            py_self = _run_py("--target", str(ROOT_DIR), "--profile", "standard", "--check", "--min-score", "6.5")
            self.assertEqual(py_self.returncode, 0, msg=py_self.stdout + "\n" + py_self.stderr)

    def test_04_mock_http_ollama_and_openai_live_llm_pipeline(self) -> None:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _MockLlmHandler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                repo = Path(tmp) / "llm-demo"
                _make_sample_repo(repo)
                lite_pack = agentic_scorecard.load_rubric_preset("lite")
                live = run_unified_live_model_scoring(
                    repo,
                    lite_pack,
                    profile="lite",
                    max_batches=1,
                    write_report=False,
                    use_cache=False,
                    primary_model="qwen2.5-coder:7b",
                    adversarial_model="qwen2.5-coder:7b",
                    arbiter_model="qwen2.5-coder:7b",
                    base_url=f"http://127.0.0.1:{port}/api/chat",
                )
                self.assertTrue(live["batchReviews"])
                self.assertGreater(live["scores"]["hybridCompositeScore"], 5.0)

                (repo / ".env").write_text(
                    f"REPO_SCORE_LLM_PROVIDER=openai-compatible\n"
                    f"REPO_SCORE_LLM_OPENAI_COMPAT_URL=http://127.0.0.1:{port}/v1/chat/completions\n"
                    f"REPO_SCORE_LLM_API_KEY=sk-test-e2e-mock-token\n",
                    encoding="utf-8",
                    newline="\n",
                )
                ledger = {"criteriaProvenance": [{"criterionId": "eng.solid.srp.file-cohesion", "title": "SRP", "disciplineId": "engineering-design", "computedScore": 8.0, "assessedComponent": "src", "assessedFiles": ["src/app.py"], "staticAnalyzersConsulted": ["ast"]}]}
                oai = dogfood_with_live_llm(repo, provenance_ledger=ledger)
                self.assertGreaterEqual(oai["criteriaEvaluatedCount"], 1)
        finally:
            server.shutdown()
            server.server_close()

    def test_05_docker_dry_run_install_plugin_and_export_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "channels-demo"
            bundle = Path(tmp) / "bundle-out"
            _make_sample_repo(repo)

            for mode in ("bundled-llm", "byo-host"):
                dr = subprocess.run(
                    [sys.executable, str(ROOT_DIR / "src" / "scripts" / "deploy_local_stack.py"), "--target", str(repo), "--mode", mode, "--dry-run", "--json"],
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(dr.returncode, 0, msg=dr.stderr)
                parsed = json.loads(dr.stdout)
                self.assertEqual(parsed["mode"], mode)
                self.assertIn("command", parsed)
                self.assertTrue(parsed["env"]["TARGET_REPO_PATH"])

            inst = _run_py("--install-plugin", str(repo))
            self.assertEqual(inst.returncode, 0, msg=inst.stdout + "\n" + inst.stderr)
            self.assertTrue((repo / ".agents" / "skills" / "agentic-scorecard" / "SKILL.md").is_file())

            exp = _run_node("--export-bundle", str(bundle))
            self.assertEqual(exp.returncode, 0, msg=exp.stdout + "\n" + exp.stderr)
            self.assertTrue((bundle / "agentic-scorecard.config.json").is_file())

    def test_06_offline_airgapped_markdown_zip_bundle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_zip = Path(tmp) / "offline-kit.zip"
            res = _run_py("--export-zip", str(out_zip))
            self.assertEqual(res.returncode, 0, msg=res.stdout + "\n" + res.stderr)
            self.assertTrue(out_zip.is_file())
            with zipfile.ZipFile(out_zip, "r") as zf:
                names = set(zf.namelist())
                self.assertIn("MANIFEST.json", names)
                self.assertIn("OFFLINE_QUICKSTART.md", names)
                self.assertIn(".agents/skills/agentic-scorecard/SKILL.md", names)
                self.assertFalse(any(n.startswith("private/") for n in names))
                self.assertEqual(len([n for n in names if n.startswith("rubrics/disciplines/") and n.endswith(("/discipline.md", "/discipline.yaml"))]), 30)

            filtered_zip = Path(tmp) / "filtered-kit.zip"
            res_f = _run_py("--export-zip", str(filtered_zip), "--zip-tier", "lite", "--zip-disciplines", "agent-habits", "--zip-no-agents", "--zip-no-docs")
            self.assertEqual(res_f.returncode, 0, msg=res_f.stdout + "\n" + res_f.stderr)
            with zipfile.ZipFile(filtered_zip, "r") as zf:
                names_f = set(zf.namelist())
                manifest_f = json.loads(zf.read("MANIFEST.json").decode("utf-8"))
                self.assertEqual(manifest_f["bundleOptions"]["disciplines"], ["agent-habits"])
                self.assertFalse(any(n.startswith(".agents/") for n in names_f))
                self.assertEqual(len([n for n in names_f if n.startswith("rubrics/disciplines/") and n.endswith(("/discipline.md", "/discipline.yaml"))]), 1)


if __name__ == "__main__":
    unittest.main()
