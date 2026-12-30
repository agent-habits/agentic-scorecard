"""Tests for canonical out-of-the-box repository discovery & initialization setup."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC_PY = str(ROOT / "src" / "python")
if SRC_PY not in sys.path:
    sys.path.insert(0, SRC_PY)

from agentic_scorecard import (  # noqa: E402
    create_portal_server,
    discover_repository_setup,
    generate_target_repo_feedback_report,
    render_discovery_agent_playbook,
    resolve_or_run_discovery,
    run_repo_score,
    write_discovered_config,
)


class TestDiscoveryInitialization(unittest.TestCase):
    def test_01_headless_cli_excludes_ux_and_ai_with_reasons(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "tiny-cli"
            (repo / "src").mkdir(parents=True)
            (repo / "README.md").write_text("# Tiny CLI\n", encoding="utf-8")
            (repo / "pyproject.toml").write_text('[project]\nname = "tiny-cli"\n', encoding="utf-8")
            (repo / "src" / "main.py").write_text("def cli():\n    return 0\n", encoding="utf-8")
            plan = discover_repository_setup(repo)
            self.assertEqual(plan["repoType"], "cli-or-library")
            inc = {d["id"] for d in plan["includedDisciplines"]}
            exc = {d["id"] for d in plan["excludedDisciplines"]}
            self.assertIn("engineering-design", inc)
            self.assertIn("agent-habits", inc)
            self.assertIn("user-experience", exc)
            self.assertIn("ai-agent-development", exc)
            self.assertTrue(any(d["id"] == "ux.accessibility-and-inclusivity" for d in plan["excludedDomains"]))
            md = render_discovery_agent_playbook(plan)
            self.assertIn("cli-or-library", md)
            self.assertIn("user-experience", md)
            self.assertIn("Agent / Script Orchestration Steps", md)

    def test_02_web_and_ai_repo_includes_ux_and_ai(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "web-ai"
            (repo / "src").mkdir(parents=True)
            (repo / "README.md").write_text("# Web AI\n", encoding="utf-8")
            (repo / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
            (repo / "package.json").write_text('{"name":"web-ai","dependencies":{"openai":"^4.0.0"}}\n', encoding="utf-8")
            (repo / "src" / "index.html").write_text("<!doctype html><html><body>hi</body></html>\n", encoding="utf-8")
            plan = discover_repository_setup(repo)
            self.assertEqual(plan["repoType"], "web-application-ai")
            inc = {d["id"] for d in plan["includedDisciplines"]}
            self.assertIn("user-experience", inc)
            self.assertIn("ai-agent-development", inc)

    def test_03_game_repo_activates_game_disciplines(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "maze-demo"
            (repo / "levels").mkdir(parents=True)
            (repo / "README.md").write_text("# Maze\n", encoding="utf-8")
            (repo / "editor.html").write_text("<html><body>editor</body></html>\n", encoding="utf-8")
            (repo / "levels" / "level1.json").write_text("{}\n", encoding="utf-8")
            plan = discover_repository_setup(repo)
            self.assertEqual(plan["repoType"], "game-interactive")
            inc = {d["id"] for d in plan["includedDisciplines"]}
            self.assertIn("game-development", inc)
            self.assertIn("gameplay-mechanics", inc)

    def test_04_first_run_auto_saves_reuses_rediscovers_and_bypasses(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "auto-cli"
            (repo / "src").mkdir(parents=True)
            (repo / "README.md").write_text("# Auto CLI\n", encoding="utf-8")
            (repo / "src" / "lib.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")

            first = run_repo_score(repo, profile="comprehensive", mode="once")
            ds1 = first["discoverySetup"]
            self.assertEqual(ds1["configSource"], "auto-discovered")
            self.assertFalse(ds1["reusedSavedDiscovery"])
            self.assertTrue((repo / ".repo-scoring" / "config.json").is_file())
            self.assertFalse((repo / "agentic-scorecard.config.json").exists())
            disc_ids = {d["id"] for d in first["report"]["disciplines"]}
            self.assertNotIn("user-experience", disc_ids)

            second = generate_target_repo_feedback_report(repo, profile="comprehensive", save_to_db=False, include_ops_live=False)
            ds2 = second["discoverySetup"]
            self.assertEqual(ds2["configSource"], "workspace-config")
            self.assertTrue(ds2["reusedSavedDiscovery"])

            # Add UI file -> rediscover detects web-application
            (repo / "src" / "app.html").write_text("<html></html>\n", encoding="utf-8")
            fresh = resolve_or_run_discovery(repo, rediscover=True, persist_workspace=True)
            self.assertEqual(fresh["configSource"], "auto-discovered")
            self.assertEqual(fresh["repoType"], "web-application")

            disabled = resolve_or_run_discovery(repo, auto_discover=False, rediscover=False)
            self.assertEqual(disabled["configSource"], "disabled")
            self.assertFalse(disabled["discoveryApplied"])

    def test_05_init_config_overwrite_guard_and_cli_discover_md(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "cli-init"
            (repo / "src").mkdir(parents=True)
            (repo / "README.md").write_text("# Init\n", encoding="utf-8")
            (repo / "src" / "tool.py").write_text("def main():\n    pass\n", encoding="utf-8")

            p_md = subprocess.run([sys.executable, str(ROOT / "scorecard.py"), "--discover", "--target", str(repo), "--format", "md"], capture_output=True, text=True, check=False)
            self.assertEqual(p_md.returncode, 0, msg=p_md.stderr)
            self.assertIn("# Discovery & Initialization Plan", p_md.stdout)
            self.assertFalse((repo / "agentic-scorecard.config.json").exists())

            plan = discover_repository_setup(repo)
            w1 = write_discovered_config(repo, plan, target_scope="root", overwrite=False)
            self.assertTrue(w1["written"])
            w2 = write_discovered_config(repo, plan, target_scope="root", overwrite=False)
            self.assertFalse(w2["written"])
            self.assertEqual(w2["reason"], "exists-pass-force-to-overwrite")
            w3 = write_discovered_config(repo, plan, target_scope="root", overwrite=True)
            self.assertTrue(w3["written"])

    def test_06_api_v1_discover_endpoint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "api-disc"
            (repo / "src").mkdir(parents=True)
            (repo / "README.md").write_text("# API Disc\n", encoding="utf-8")
            (repo / "src" / "app.py").write_text("def run():\n    return 1\n", encoding="utf-8")
            srv = create_portal_server([repo], port=0)
            port = srv.server_address[1]
            th = threading.Thread(target=srv.serve_forever, daemon=True)
            th.start()
            try:
                req = urllib.request.Request(
                    f"http://127.0.0.1:{port}/api/v1/repos/api-disc/discover",
                    data=json.dumps({"persistWorkspace": True}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=10) as r:
                    self.assertEqual(r.status, 200)
                    data = json.loads(r.read().decode("utf-8"))
                    self.assertEqual(data["repoType"], "cli-or-library")
                    self.assertTrue(data["persisted"]["written"])
            finally:
                srv.shutdown()
                srv.server_close()

    def test_07_node_cli_honors_saved_discovery_exclusions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "node-disc"
            (repo / "src").mkdir(parents=True)
            (repo / "README.md").write_text("# Node Disc\n", encoding="utf-8")
            (repo / "src" / "mod.py").write_text("x = 1\n", encoding="utf-8")
            plan = discover_repository_setup(repo)
            write_discovered_config(repo, plan, target_scope="root", overwrite=True)
            cmd = [
                "node", "--input-type=module", "-e",
                f"import {{ applyRepoOwnerCustomizations }} from './src/node/core/scoped-config-resolver.mjs';"
                f"import fs from 'node:fs';"
                f"const cfg = JSON.parse(fs.readFileSync({json.dumps(str(repo / 'agentic-scorecard.config.json'))}, 'utf8'));"
                f"const pack = {{ disciplines: [{{ id: 'engineering-design', domains: [{{ id: 'd1', categories: [] }}] }}, {{ id: 'user-experience', domains: [{{ id: 'ux.accessibility-and-inclusivity', categories: [] }}] }}] }};"
                f"const out = applyRepoOwnerCustomizations(pack, cfg, {json.dumps(str(repo))});"
                f"console.log(JSON.stringify(out.disciplines.map(d => d.id)));",
            ]
            proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, check=False)
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            ids = json.loads(proc.stdout.strip())
            self.assertEqual(ids, ["engineering-design"])

    def test_08_non_game_and_web_experiments_do_not_false_positive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "finance-and-web"
            (repo / "wiki" / "campaign-finance").mkdir(parents=True)
            (repo / "agent").mkdir(parents=True)
            (repo / "crates" / "core" / "src" / "engine").mkdir(parents=True)
            (repo / "app" / "experiments").mkdir(parents=True)
            (repo / "README.md").write_text("# Finance Tool\n", encoding="utf-8")
            (repo / "wiki" / "campaign-finance" / "fec.md").write_text("# FEC\n", encoding="utf-8")
            (repo / "agent" / "replay_log.py").write_text("def replay():\n    pass\n", encoding="utf-8")
            (repo / "crates" / "core" / "src" / "engine" / "context.rs").write_text("pub struct Ctx;\n", encoding="utf-8")
            (repo / "app" / "experiments" / "page.tsx").write_text("export default function Page() { return null; }\n", encoding="utf-8")
            (repo / "app" / "experiments" / "block-game.html").write_text("<html></html>\n", encoding="utf-8")
            plan = discover_repository_setup(repo)
            inc = {d["id"] for d in plan["includedDisciplines"]}
            self.assertNotIn("gameplay-mechanics", inc)
            self.assertNotIn("game-development", inc)
            self.assertNotIn("scientific-methodology", inc)
            self.assertEqual(plan["repoType"], "web-application-ai")


if __name__ == "__main__":
    unittest.main()
