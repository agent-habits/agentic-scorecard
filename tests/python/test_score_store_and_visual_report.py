"""Unit Tests for SQLite ScoreStore, Full-Content Chunk Scanner, Model Advisor & Visual HTML Report."""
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
    generate_target_repo_feedback_report,
    render_feedback_report_markdown,
    render_interactive_html_report,
    run_multipass_full_content_scan,
)
from agentic_scorecard.model_advisor import advise_models_from_catalog  # noqa: E402


class TestScoreStoreAndVisualReport(unittest.TestCase):
    def test_01_sqlite_score_store_persistence_resume_and_pr_delta(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "scores.db"
            store = SQLiteScoreStore(db)
            store.put_cached_chunk("abc123", 0, 1, "m1", "file-first", "app.py", 1, 10, 120, {"score": 8.0})
            self.assertEqual(store.get_cached_chunk("abc123", 0, "m1", "file-first"), {"score": 8.0})

            d1 = {"comprehensiveReport": {"summary": {"finalScore": 8.1, "tier": "A", "gateAction": "PASS"}, "disciplines": [{"id": "quality", "title": "Quality", "score": 8.1}]}}
            r1 = store.save_full_run(tmp, d1, scan_strategy="dual-cross")
            d2 = {"comprehensiveReport": {"summary": {"finalScore": 7.7, "tier": "B", "gateAction": "PASS"}, "disciplines": [{"id": "quality", "title": "Quality", "score": 7.7}]}}
            r2 = store.save_full_run(tmp, d2, scan_strategy="dual-cross")

            hist = store.get_repo_history(Path(tmp).name)
            self.assertEqual(len(hist), 2)
            self.assertEqual([h["runId"] for h in hist], [r1, r2])
            delta = store.compare_against_baseline(Path(tmp).name, 7.7, exclude_run_id=r2)
            self.assertTrue(delta["regressionDetected"])
            self.assertEqual(delta["status"], "REGRESSION_BLOCKED")
            self.assertEqual(delta["delta"], -0.4)

    def test_02_full_content_chunk_scanner_zero_lines_dropped_and_strategies(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "cache.db"
            (root / "big.py").write_text("\n".join(f"def fn_{i}():\n    return {i}" for i in range(250)), encoding="utf-8")
            plan = build_full_repo_chunks(root, chunk_lines=220, max_chunk_chars=10000)
            self.assertEqual(plan["linesDroppedCount"], 0)
            self.assertEqual(plan["totalLinesScanned"], 500)
            self.assertGreaterEqual(plan["totalChunks"], 3)
            covered = sum(c["endLine"] - c["startLine"] + 1 for c in plan["chunks"])
            self.assertEqual(covered, 500)

            s1 = run_multipass_full_content_scan(root, profile="lite", scan_strategy="file-first", db_path=db)
            self.assertEqual(s1["passesExecuted"], ["file-first"])
            self.assertEqual(s1["chunksFreshlyScanned"], plan["totalChunks"])

            s2 = run_multipass_full_content_scan(root, profile="comprehensive", scan_strategy="dual-cross", db_path=db)
            self.assertEqual(s2["chunksCachedReused"], plan["totalChunks"])
            self.assertEqual(s2["chunksFreshlyScanned"], 0)
            self.assertIn("engineering-design", s2["disciplineCrossFileSynthesis"])

            s3 = run_multipass_full_content_scan(root, profile="standard", scan_strategy="discipline-first", db_path=db)
            self.assertEqual(s3["passesExecuted"], ["discipline-first"])

    def test_03_model_advisor_role_diversity(self) -> None:
        sample = [
            {"name": "llama3.2:latest", "family": "llama", "parameterSize": "3.2B", "paramBillions": 3.2, "sizeGB": 2.0, "quantization": "Q4_K_M"},
            {"name": "qwen3-coder:30b", "family": "qwen3moe", "parameterSize": "30.5B", "paramBillions": 30.5, "sizeGB": 18.5, "quantization": "Q4_K_M"},
            {"name": "gemma4:latest", "family": "gemma4", "parameterSize": "8.0B", "paramBillions": 8.0, "sizeGB": 9.6, "quantization": "Q4_K_M"},
        ]
        adv = advise_models_from_catalog(sample, reachable=True)
        self.assertTrue(adv["crossFamilyAdversarialPair"])
        self.assertEqual(adv["recommendedRoleAssignments"]["fastFileFirstTriage"], "llama3.2:latest")
        self.assertEqual(adv["recommendedRoleAssignments"]["codeDisciplineChair"], "qwen3-coder:30b")
        self.assertEqual(adv["recommendedRoleAssignments"]["adversarialProsecutor"], "gemma4:latest")
        self.assertTrue(any(p["command"].startswith("ollama pull ") for p in adv["pullRecommendations"]))

    def test_04_interactive_html_report_tabs_svg_and_print_pdf(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "scores.db"
            (root / "README.md").write_text("# Sample Repo\n", encoding="utf-8")
            (root / ".gitignore").write_text(".env\n", encoding="utf-8")
            (root / "src").mkdir()
            (root / "src/app.py").write_text("def run():\n    return 1\n", encoding="utf-8")

            dossier = generate_target_repo_feedback_report(root, profile="comprehensive", include_live_llm=False, scan_strategy="dual-cross", db_path=db)
            md = render_feedback_report_markdown(dossier)
            html_out = render_interactive_html_report(dossier, markdown_text=md)
            for token in ("<svg", "1. Overview &amp; Trends", "2. Discipline &amp; Domain Breakdown", "3. Full-Content Scan &amp; Hotspots", "4. Live LLM &amp; Model Advisor", "5. Improvements, Backlog Export &amp; Config", "@media print", "window.print()", "Download Markdown", "Download JSON"):
                self.assertIn(token, html_out)


if __name__ == "__main__":
    unittest.main()
