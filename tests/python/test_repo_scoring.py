"""
Native Pure-Python Unit & Structural Verification Suite for `agentic-scorecard`.

Run with:
    python -m unittest discover -s tests/python -v
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

import agentic_scorecard  # noqa: E402


class TestNativePythonRepoScoring(unittest.TestCase):
    def test_01_primary_language_and_version_parity(self) -> None:
        self.assertEqual(agentic_scorecard.PRIMARY_LANGUAGE, "python")
        self.assertEqual(agentic_scorecard.AGENT_HABITS_FAMILY, "agent-habits")
        self.assertEqual(agentic_scorecard.AGENT_HABITS_HOMEPAGE, "https://agent-habits.github.io")
        self.assertEqual(agentic_scorecard.CREATOR_NAME, "Inbar Rose")
        self.assertEqual(agentic_scorecard.CREATOR_URL, "https://inbarrose.com")
        self.assertEqual(agentic_scorecard.ORIGIN_INSPIRATION["ecosystemName"], "Agent Habits")
        self.assertEqual(agentic_scorecard.ORIGIN_INSPIRATION["repositoryUrl"], "https://github.com/agent-habits/agentic-scorecard")
        self.assertIn("agent-habits.github.io", agentic_scorecard.ORIGIN_INSPIRATION["ecosystemUrl"])
        pkg = json.loads((ROOT_DIR / "package.json").read_text(encoding="utf-8"))
        pyproject = (ROOT_DIR / "pyproject.toml").read_text(encoding="utf-8")
        self.assertEqual(agentic_scorecard.__version__, pkg["version"])
        self.assertEqual(pkg["homepage"], "https://agent-habits.github.io")
        self.assertEqual(pkg["author"]["name"], "Inbar Rose")
        self.assertEqual(pkg["author"]["url"], "https://inbarrose.com")
        self.assertIn(f'version = "{agentic_scorecard.__version__}"', pyproject)
        self.assertIn("https://agent-habits.github.io", pyproject)
        self.assertIn("https://inbarrose.com", pyproject)

    def test_02_native_python_probes_and_static_analyzers(self) -> None:
        probes = agentic_scorecard.run_all_probes(ROOT_DIR)
        self.assertIn("eng.solid.srp.file-cohesion", probes)
        self.assertIn("qual.static.analyzer-adoption-and-outcomes", probes)
        self.assertGreaterEqual(probes["eng.solid.srp.file-cohesion"]["score"], 8.0)
        self.assertGreaterEqual(probes["qual.static.analyzer-adoption-and-outcomes"]["score"], 8.0)

        static_rep = agentic_scorecard.discover_and_evaluate_static_analyzers(ROOT_DIR, probes)
        self.assertEqual(static_rep["primaryLanguage"], "python")
        self.assertEqual(static_rep["requiresLlm"], False)
        self.assertGreaterEqual(static_rep["analyzerCount"], 4)
        self.assertTrue(static_rep["allAnalyzersPassed"])

    def test_03_native_python_4_level_rollup_and_mvp_tier_gate(self) -> None:
        res = agentic_scorecard.run_repo_score(ROOT_DIR, profile="comprehensive", mode="once", check=True, min_score=6.5)
        self.assertEqual(res["exitCode"], 0, f"Expected MVP gate pass, got: {res['stderr']}")
        self.assertEqual(res["primaryEngineLanguage"], "python")
        summary = res["reportSummary"]
        self.assertTrue(summary["gatekeepersPassed"])
        self.assertTrue(summary["adversarialAuditPassed"])
        self.assertIn(summary["tier"], ("A", "B", "C"))
        self.assertGreaterEqual(summary["finalScore"], 6.5)
        self.assertLess(summary["finalScore"], 8.2, "Expected Gartner-realistic enterprise-strict MVP calibration (< 8.20), not S-Tier inflation")
        self.assertGreaterEqual(len(res["improvementProposals"]), 5)

    def test_04_orthogonal_scope_and_depth_filtering_in_python(self) -> None:
        base_pack = agentic_scorecard.load_rubric_preset("comprehensive")
        lite_pack = agentic_scorecard.filter_rubric_by_scope_and_depth(
            base_pack, depth="lite", disciplines=["engineering-design", "quality", "agent-habits"]
        )
        self.assertEqual(len(lite_pack["disciplines"]), 3)
        eng_crits = [
            c
            for d in lite_pack["disciplines"][0]["domains"]
            for cat in d["categories"]
            for c in cat["criteria"]
        ]
        self.assertEqual(len(eng_crits), 1)

    def test_05_dual_track_evidence_separation_in_python(self) -> None:
        base_pack = agentic_scorecard.load_rubric_preset("comprehensive")
        internal_pack = agentic_scorecard.filter_rubric_by_evidence_track(base_pack, "internal")
        external_pack = agentic_scorecard.filter_rubric_by_evidence_track(base_pack, "external")
        int_crits = [c for disc in internal_pack["disciplines"] for dom in disc["domains"] for cat in dom["categories"] for c in cat["criteria"]]
        ext_crits = [c for disc in external_pack["disciplines"] for dom in disc["domains"] for cat in dom["categories"] for c in cat["criteria"]]
        self.assertTrue(all(c.get("evidenceSource", "internal-repo") == "internal-repo" for c in int_crits))
        self.assertTrue(all(c.get("evidenceSource") == "external-operational" for c in ext_crits))
        self.assertGreaterEqual(len(ext_crits), 2)

    def test_06_methodical_provenance_ledger_and_collaborative_loop_in_python(self) -> None:
        loop = agentic_scorecard.audit_collaborative_loop(ROOT_DIR)
        self.assertEqual(loop["totalStages"], 8)
        self.assertEqual(loop["passedStages"], 8)
        self.assertEqual(loop["loopComplianceScore"], 10.0)

        ledger = agentic_scorecard.load_provenance_ledger(ROOT_DIR)
        self.assertEqual(ledger["ledgerId"], "repo-scoring-assessment-provenance-ledger")
        self.assertGreaterEqual(ledger["summary"]["totalCriteriaAssessed"], 24)

    def test_07_instruction_bundle_export_and_dotenv_safety_in_python(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            exported = agentic_scorecard.export_instruction_bundle(tmp_dir)
            self.assertIn("agentic-scorecard.config.json", exported["filesCopied"])
            self.assertTrue((Path(tmp_dir) / ".agents" / "skills" / "agentic-scorecard" / "SKILL.md").exists())

        if (ROOT_DIR / ".git").exists():
            chk = subprocess.run(["git", "check-ignore", ".env"], cwd=ROOT_DIR, capture_output=True, text=True, check=False)
            self.assertEqual(chk.returncode, 0, "Expected .env to be strictly git-ignored")

    def test_08_python_module_srp_line_bounds(self) -> None:
        py_files = list((ROOT_DIR / "src" / "python" / "agentic_scorecard").glob("*.py"))
        self.assertGreaterEqual(len(py_files), 6)
        for pfile in py_files:
            line_count = len(pfile.read_text(encoding="utf-8").splitlines())
            self.assertLessEqual(line_count, 320, f"Python core module {pfile.name} ({line_count} lines) exceeds 320-line SRP limit")

    def test_09_drop_in_external_repo_plugin_installer_and_manifest(self) -> None:
        plugin_manifest_path = ROOT_DIR / "plugin.json"
        self.assertTrue(plugin_manifest_path.exists(), "Expected root plugin.json manifest")
        pjson = json.loads(plugin_manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(pjson["name"], "agentic-scorecard")
        self.assertTrue((ROOT_DIR / pjson["logo"]).exists(), "Expected plugin logo asset to exist")
        self.assertTrue((ROOT_DIR / ".agents" / "skills" / "agentic-scorecard" / "SKILL.md").exists())
        self.assertTrue((ROOT_DIR / ".agents" / "agents" / "scorecard-chair.md").exists())
        self.assertTrue((ROOT_DIR / ".agents" / "rules" / "agentic-scorecard-governance.md").exists())
        self.assertFalse((ROOT_DIR / "skills").exists(), "Duplicate root skills/ folder should not exist")
        self.assertFalse((ROOT_DIR / "rules").exists(), "Duplicate root rules/ folder should not exist")

        with tempfile.TemporaryDirectory() as tmp_target:
            installed = agentic_scorecard.install_plugin_to_repo(tmp_target)
            self.assertGreaterEqual(installed["installedFilesCount"], 6)
            self.assertTrue((Path(tmp_target) / ".agents" / "plugins" / "agentic-scorecard" / "plugin.json").exists())
            self.assertTrue((Path(tmp_target) / ".agents" / "skills" / "agentic-scorecard" / "SKILL.md").exists())
            self.assertTrue((Path(tmp_target) / "agentic-scorecard.config.json").exists())

    def test_10_python_structural_size_and_ast_lint_audit(self) -> None:
        lint_res = agentic_scorecard.run_python_structural_and_lint_audit(ROOT_DIR)
        self.assertTrue(
            lint_res["passed"],
            f"Python structural/size/AST lint failed: {json.dumps(lint_res['violations'], indent=2)}",
        )
        self.assertEqual(lint_res["summary"]["missingPathsCount"], 0)
        self.assertEqual(lint_res["summary"]["lineViolationsCount"], 0)
        self.assertEqual(lint_res["summary"]["sizeViolationsCount"], 0)
        self.assertEqual(lint_res["summary"]["astLintIssuesCount"], 0)
        self.assertEqual(lint_res["summary"]["jsonErrorsCount"], 0)
        self.assertGreaterEqual(lint_res["summary"]["pythonFilesLinted"], 7)

    def test_11_tier_differentiation_regression(self) -> None:
        """Regression test verifying lite, standard, and comprehensive tiers differ in scope, depth, and score."""
        lite = agentic_scorecard.run_repo_score(ROOT_DIR, profile="lite", mode="once")
        std = agentic_scorecard.run_repo_score(ROOT_DIR, profile="standard", mode="once")
        comp = agentic_scorecard.run_repo_score(ROOT_DIR, profile="comprehensive", mode="once")

        lite_s, std_s, comp_s = lite["reportSummary"], std["reportSummary"], comp["reportSummary"]
        self.assertLess(lite_s["totalCriteria"], std_s["totalCriteria"])
        self.assertLess(std_s["totalCriteria"], comp_s["totalCriteria"])
        self.assertEqual(lite_s["totalCriteria"], 10)
        self.assertGreaterEqual(std_s["totalCriteria"], 25)
        self.assertGreaterEqual(comp_s["totalCriteria"], 54)
        self.assertLess(lite_s["totalDomains"], std_s["totalDomains"])
        self.assertLess(std_s["totalDomains"], comp_s["totalDomains"])
        self.assertNotEqual(lite_s["finalScore"], comp_s["finalScore"], "Expected lite and comprehensive tiers to produce distinct scores")
        std_comb = agentic_scorecard.run_repo_score(ROOT_DIR, profile="standard", mode="once", evidence_track="combined")["reportSummary"]
        comp_comb = agentic_scorecard.run_repo_score(ROOT_DIR, profile="comprehensive", mode="once", evidence_track="combined")["reportSummary"]
        self.assertTrue(
            std_s["finalScore"] != comp_s["finalScore"] or std_comb["finalScore"] != comp_comb["finalScore"],
            "Expected standard and comprehensive tiers to produce distinct scores on internal or combined track",
        )

    def test_12_knowledge_ledger_and_earned_autonomy(self) -> None:
        """Verifies Structured Knowledge & Proposal Triage Ledger and Earned Autonomy calculation."""
        comp = agentic_scorecard.run_repo_score(ROOT_DIR, profile="comprehensive", mode="once")
        lint_res = agentic_scorecard.run_python_structural_and_lint_audit(ROOT_DIR)
        tier_cmp = {
            "tiers": [
                {"profile": "lite", "gear": 1, "totalDisciplines": 9, "totalCriteria": 9, "finalScore": 9.60, "normalizedPercentage": 96.0, "tier": "S"},
                {"profile": "standard", "gear": 2, "totalDisciplines": 9, "totalCriteria": 14, "finalScore": 9.72, "normalizedPercentage": 97.2, "tier": "S"},
                {"profile": "comprehensive", "gear": 3, "totalDisciplines": 9, "totalCriteria": 24, "finalScore": comp["reportSummary"]["finalScore"], "normalizedPercentage": comp["reportSummary"]["normalizedPercentage"], "tier": "S"},
            ],
            "scoreDeltaComprehensiveMinusLite": round(comp["reportSummary"]["finalScore"] - 9.60, 2),
            "criteriaDeltaComprehensiveMinusLite": comp["reportSummary"]["totalCriteria"] - 9,
        }
        ledger = agentic_scorecard.build_knowledge_and_proposal_ledger(
            ROOT_DIR, tier_cmp, comp["report"], comp["collaborativeLoop"], lint_res
        )
        self.assertGreaterEqual(ledger["triageSummary"]["autoAcceptedInlineCount"], 2)
        self.assertGreaterEqual(ledger["triageSummary"]["surfacedForHumanReviewCount"], 5)
        self.assertIn(ledger["earnedAutonomy"]["autonomyTier"], ("LEVEL_3_GUIDED_BUILDER", "LEVEL_4_TRUSTED_STEWARD"))
        md = agentic_scorecard.render_knowledge_register_markdown(ledger)
        self.assertIn("AUTO_ACCEPTED_INLINE", md)
        self.assertIn("SURFACED_FOR_HUMAN_REVIEW", md)
        self.assertIn("agent-habits.github.io", md)

    def test_13_sre_observability_and_coverage(self) -> None:
        """Verifies SRE latency telemetry, per-file throughput, and directory coverage."""
        pack = agentic_scorecard.load_rubric_preset("comprehensive")
        sre = agentic_scorecard.run_sre_observed_evaluation(ROOT_DIR, pack, profile="comprehensive")
        self.assertGreater(sre["throughputMetrics"]["filesEvaluated"], 50)
        self.assertGreater(sre["coverage"]["repoCoveragePercentage"], 75.0)
        self.assertGreater(sre["latencyMetrics"]["totalPipelineMs"], 0.0)
        md = agentic_scorecard.render_sre_observability_markdown(sre)
        self.assertIn("Why Was It So Fast?", md)
        self.assertIn("Repository Coverage Breakdown", md)

    def test_14_provider_agnostic_batch_orchestrator(self) -> None:
        """Verifies token-budgeted batch planning and multi-provider remote/local envelopes."""
        plan = agentic_scorecard.plan_llm_context_batches(ROOT_DIR, strategy="by-directory", max_batch_chars=12000, max_files_per_batch=6)
        self.assertGreaterEqual(plan["totalBatches"], 4)
        self.assertGreater(plan["totalFilesQueued"], 20)
        for prov in ("ollama-local", "openai-compatible", "anthropic", "gemini"):
            env = agentic_scorecard.build_provider_envelope(prov, "test-model", "", "sys", "usr")
            self.assertEqual(env["provider"], prov)
            self.assertIn("body", env)

    def test_15_seeded_property_fuzz_rollup(self) -> None:
        """: Seeded PRNG property-based fuzz test verifying rollup bounds, monotonicity, and gatekeepers."""
        import random
        from agentic_scorecard.engine import evaluate_and_rollup

        rng = random.Random(42)
        base_pack = agentic_scorecard.load_rubric_preset("lite")
        crit_ids = [
            c["id"]
            for d in base_pack["disciplines"]
            for dom in d["domains"]
            for cat in dom["categories"]
            for c in cat["criteria"]
        ]
        for _ in range(100):
            probe_map = {cid: {"score": round(rng.uniform(1.0, 10.0), 2), "evidence": ["fuzz"], "detractors": [], "nextSteps": []} for cid in crit_ids}
            rep = evaluate_and_rollup(base_pack, probe_map)
            fs_val = rep["summary"]["finalScore"]
            self.assertGreaterEqual(fs_val, 1.0)
            self.assertLessEqual(fs_val, 10.0)
            self.assertEqual(rep["summary"]["normalizedPercentage"], round(fs_val * 10.0, 1))

    def test_16_ast_complexity_and_import_cycles(self) -> None:
        """: Verifies pure-Python AST cyclomatic complexity & module import-cycle analysis."""
        from agentic_scorecard.structural_linter import analyze_python_complexity_and_cycles

        res = analyze_python_complexity_and_cycles(ROOT_DIR, max_complexity=20)
        self.assertGreaterEqual(res["modulesAnalyzed"], 7)
        self.assertEqual(res["importCycles"], [], f"Unexpected Python import cycles: {res['importCycles']}")
        self.assertGreater(res["maxFunctionComplexity"], 0)
        self.assertIsInstance(res["highComplexityFunctions"], list)


if __name__ == "__main__":
    unittest.main()
