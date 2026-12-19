"""Unit Tests for Per-Repo `.repo-scoring/` Isolation, 3-Agent Debate & Multi-Repo Portal."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard import (  # noqa: E402
    SQLiteScoreStore,
    build_full_repo_chunks,
    ensure_repo_scoring_workspace,
    generate_target_repo_feedback_report,
    load_repo_config,
    render_feedback_report_markdown,
    render_interactive_html_report,
    render_portfolio_portal_html,
    resolve_db_path,
    run_three_agent_debate_batch,
    write_feedback_report_bundle,
)


class TestWorkspaceDebateAndPortal(unittest.TestCase):
    def test_01_per_repo_workspace_isolation_and_config_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            default_db = resolve_db_path(target_dir=root)
            self.assertEqual(default_db, (root / ".repo-scoring" / "scores.db").resolve())
            self.assertNotIn(str(Path.home() / ".repo-scoring"), str(default_db))

            ws = ensure_repo_scoring_workspace(root, update_gitignore=True)
            self.assertTrue((root / ".repo-scoring" / "reports").is_dir())
            self.assertTrue((root / ".repo-scoring" / "tmp").is_dir())
            self.assertEqual(ws["gitignoreStatus"], "root_gitignore")
            self.assertIn(".repo-scoring/", (root / ".gitignore").read_text(encoding="utf-8"))

            (root / ".repo-scoring" / "config.json").write_text(json.dumps({"standards": {"idealFileLines": 280}}), encoding="utf-8")
            cfg = load_repo_config(root)
            self.assertTrue(cfg["configFound"])
            self.assertEqual(cfg["configPath"], ".repo-scoring/config.json")
            self.assertEqual(cfg["standards"]["idealFileLines"], 280)

    def test_02_chunk_scanner_skips_lockfiles_and_workspace_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src" / "main.py").write_text("def ok():\n    return True\n", encoding="utf-8")
            (root / "package-lock.json").write_text('{"name": "huge-lock", "lockfileVersion": 3}', encoding="utf-8")
            (root / ".repo-scoring").mkdir()
            (root / ".repo-scoring" / "temp.json").write_text("{}", encoding="utf-8")

            plan = build_full_repo_chunks(root)
            files = {c["filePath"] for c in plan["chunks"]}
            self.assertIn("src/main.py", files)
            self.assertNotIn("package-lock.json", files)
            self.assertFalse(any(f.startswith(".repo-scoring/") for f in files))

    def test_03_three_agent_debate_and_sqlite_batch_cache(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.py").write_text("def hello():\n    return 'world'\n", encoding="utf-8")
            store = SQLiteScoreStore(target_dir=root)
            cfg = {"provider": "ollama-local", "baseUrl": "http://127.0.0.1:11434/api/chat", "model": "chair-m", "adversarialModel": "pros-m"}
            knobs = {"temperature": 0.0, "maxTokens": 400, "numCtx": 8192}
            batch = {"batchId": "batch-01", "group": "(root)", "filePaths": ["app.py"], "totalChars": 30}

            responses = [
                {"message": {"content": json.dumps({"group": "(root)", "batchScore": 8.4, "strengths": ["clean"], "detractors": ["none"], "proposedChange": "Add docstring"})}, "prompt_eval_count": 120, "eval_count": 40, "done_reason": "stop"},
                {"message": {"content": json.dumps({"verdict": "CHALLENGED", "adversarialNote": "Needs unit tests", "calibratedScore": 7.6})}, "prompt_eval_count": 140, "eval_count": 35, "done_reason": "stop"},
                {"message": {"content": json.dumps({"verdict": "ADJUSTED", "arbiterScore": 7.9, "consensusRationale": "Balanced clean code vs missing tests.", "concreteAction": "Add unit tests in tests/"})}, "prompt_eval_count": 160, "eval_count": 45, "done_reason": "stop"},
            ]
            calls = []

            def fake_post(url: str, body: dict, api_key: str, timeout_sec: int = 120) -> dict:
                calls.append(body.get("model"))
                return responses[len(calls) - 1]

            r1 = run_three_agent_debate_batch(root, batch, cfg, knobs, "", 90, 7.5, store=store, arbiter_model="arb-m", poster=fake_post)
            self.assertEqual(calls, ["chair-m", "pros-m", "arb-m"])
            self.assertEqual(r1["calibratedBatchScore"], 7.9)
            self.assertEqual(r1["chiefArbiter"]["verdict"], "ADJUSTED")
            self.assertFalse(r1["telemetry"]["cacheHit"])

            # Second run with same unchanged batch hits SQLite cache cleanly with 0 HTTP calls
            r2 = run_three_agent_debate_batch(root, batch, cfg, knobs, "", 90, 7.5, store=store, arbiter_model="arb-m", poster=fake_post)
            self.assertEqual(len(calls), 3)
            self.assertTrue(r2["telemetry"]["cacheHit"])
            self.assertEqual(r2["calibratedBatchScore"], 7.9)

    def test_04_write_bundle_inside_workspace_and_render_portal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo_a = Path(tmp) / "repo-alpha"
            (repo_a / "src").mkdir(parents=True)
            (repo_a / "README.md").write_text("# Alpha\n", encoding="utf-8")
            (repo_a / "src" / "core.py").write_text("def x():\n    return 1\n", encoding="utf-8")

            dossier = generate_target_repo_feedback_report(repo_a, profile="comprehensive", include_live_llm=False)
            md = render_feedback_report_markdown(dossier)
            html_rep = render_interactive_html_report(dossier, markdown_text=md)
            written = write_feedback_report_bundle(dossier, md, html_rep)
            self.assertIn(".repo-scoring/reports", written["htmlReport"])
            self.assertTrue(Path(written["htmlReport"]).is_file())
            self.assertTrue((repo_a / ".repo-scoring" / "scores.db").is_file())

            portal_html = render_portfolio_portal_html([{"root": repo_a, "reportsDir": repo_a / ".repo-scoring" / "reports", "dossier": dossier}])
            self.assertIn("Agent Habits Governance Workspace Portal", portal_html)
            self.assertIn("<svg", portal_html)
            self.assertIn("Cross-Repo Discipline Heatmap", portal_html)
            self.assertIn("/repos/repo-alpha/repo-alpha-feedback-report.html", portal_html)


if __name__ == "__main__":
    unittest.main()
