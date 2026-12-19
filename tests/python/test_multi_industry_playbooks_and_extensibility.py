"""Tests for 20-Discipline Industry Probes, Action Playbooks & Local Extensibility."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "python"))

from agentic_scorecard import (  # noqa: E402
    audit_criterion_evaluation,
    compile_rubrics_from_source,
    detect_repo_archetypes,
    enrich_improvement_items_with_playbooks,
    evaluate_declarative_probe_hooks,
    generate_target_repo_feedback_report,
    render_interactive_html_report,
    run_industry_discipline_probes,
    scaffold_custom_rubric_stub,
    apply_local_rubric_overrides,
)


class TestMultiIndustryPlaybooksAndExtensibility(unittest.TestCase):
    def test_01_all_20_disciplines_have_playbooks_and_industry_probes_pass_audit(self) -> None:
        compiled = compile_rubrics_from_source(ROOT, write_presets=False)
        full = compiled["fullCatalogPack"]
        self.assertEqual(len(full["disciplines"]), 20)
        for d in full["disciplines"]:
            self.assertTrue(d.get("industryStandards"), f"{d['id']} missing industryStandards")
            self.assertTrue(d.get("improvementPlaybook"), f"{d['id']} missing improvementPlaybook")
            self.assertTrue(d.get("actionItemTemplates"), f"{d['id']} missing actionItemTemplates")
            self.assertTrue(d.get("agentInstructions"), f"{d['id']} missing agentInstructions")

        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "SECURITY.md").write_text("# Security\n", encoding="utf-8")
            (t / "Dockerfile").write_text("FROM python:3.12\n", encoding="utf-8")
            (t / "backend" / "app.py").parent.mkdir(parents=True)
            (t / "backend" / "app.py").write_text("def ok():\n    return 1\n", encoding="utf-8")
            (t / "package.json").write_text('{"name":"demo-sdk"}\n', encoding="utf-8")
            (t / "bin" / "cli.mjs").parent.mkdir(parents=True)
            (t / "bin" / "cli.mjs").write_text("console.log(1);\n", encoding="utf-8")
            (t / "manifest.webmanifest").write_text("{}\n", encoding="utf-8")
            (t / "audio" / "theme.wav").parent.mkdir(parents=True)
            (t / "audio" / "theme.wav").write_bytes(b"RIFF")
            (t / "evals" / "bench.ipynb").parent.mkdir(parents=True)
            (t / "evals" / "bench.ipynb").write_text("{}\n", encoding="utf-8")

            arch = detect_repo_archetypes(t)
            for exp in ("security-compliance", "saas-cloud-platform", "developer-tools-sdk", "mobile-client-apps", "music-audio-engineering", "data-ml-engineering"):
                self.assertIn(exp, arch["recommendedExtendedDisciplines"])

            ind_probes = run_industry_discipline_probes(t)
            self.assertEqual(len(ind_probes), 18)
            for cid, res in ind_probes.items():
                audit = audit_criterion_evaluation(cid, res)
                self.assertEqual(audit["challenges"], [], f"{cid} triggered adversarial challenge: {audit}")

    def test_02_local_rubric_overrides_and_empty_category_pruning(self) -> None:
        compiled = compile_rubrics_from_source(ROOT, write_presets=False)
        comp = compiled["comprehensivePack"]
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            scaffold_custom_rubric_stub(t, "quantum-audio")
            cfg = {
                "customRubricPaths": [],
                "rubricOverrides": {
                    "disabledCriteria": ["fin.econ.lightweight-profile-availability", "fin.econ.artifact-and-bundle-footprint", "fin.econ.llm-token-budget-and-batching", "fin.econ.ci-compute-and-fast-feedback"],
                    "weights": {"qual.testing.suite-completeness": 2.5},
                    "minRequiredScores": {"qual.testing.suite-completeness": 8.0},
                    "gatekeepers": {"cs.examples.pioneer-case-studies": True},
                },
            }
            updated, summary = apply_local_rubric_overrides(t, comp, cfg)
            self.assertEqual(len(summary["loadedCustomFiles"]), 1)
            self.assertIn("quantum-audio", summary["addedDisciplineIds"])
            disc_ids = {d["id"] for d in updated["disciplines"]}
            self.assertIn("quantum-audio", disc_ids)
            for d in updated["disciplines"]:
                for dom in d["domains"]:
                    self.assertTrue(all(len(c["criteria"]) > 0 for c in dom["categories"]))
            flat = {c["id"]: c for d in updated["disciplines"] for dom in d["domains"] for cat in dom["categories"] for c in cat["criteria"]}
            self.assertEqual(flat["qual.testing.suite-completeness"]["weight"], 2.5)
            self.assertEqual(flat["qual.testing.suite-completeness"]["minRequiredScore"], 8.0)
            self.assertTrue(flat["cs.examples.pioneer-case-studies"]["isGatekeeper"])
            self.assertNotIn("fin.econ.lightweight-profile-availability", flat)

    def test_03_declarative_hooks_and_opt_in_command_execution(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "README.md").write_text("# Demo\nSLO_TARGET=99.9\n", encoding="utf-8")
            (t / "src").mkdir()
            (t / "src" / "main.py").write_text("print('ok')\n", encoding="utf-8")
            cfg = {
                "customProbeHooks": [
                    {"criterionId": "h.exists", "type": "file-exists", "paths": ["README.md"], "passScore": 9.1},
                    {"criterionId": "h.glob", "type": "glob-count", "pattern": "src/*.py", "minCount": 1, "passScore": 8.8},
                    {"criterionId": "h.regex", "type": "regex-match", "pattern": "README.md", "regex": r"SLO_TARGET=\d+", "passScore": 9.3},
                ],
                "customTests": [
                    {"name": "echo-ok", "criterionId": "h.cmd", "command": f'"{sys.executable}" -c "print(123)"', "passScore": 9.4},
                ],
            }
            safe_res = evaluate_declarative_probe_hooks(t, cfg, run_commands=False)
            self.assertEqual(safe_res["commandsExecuted"], 0)
            self.assertEqual(safe_res["commandsDeferred"], 1)
            self.assertEqual(safe_res["probeOverrides"]["h.exists"]["score"], 9.1)
            self.assertEqual(safe_res["probeOverrides"]["h.glob"]["score"], 8.8)
            self.assertEqual(safe_res["probeOverrides"]["h.regex"]["score"], 9.3)
            self.assertNotIn("h.cmd", safe_res["probeOverrides"])

            live_res = evaluate_declarative_probe_hooks(t, cfg, run_commands=True)
            self.assertEqual(live_res["commandsExecuted"], 1)
            self.assertEqual(live_res["probeOverrides"]["h.cmd"]["score"], 9.4)

    def test_04_scaffold_playbook_enrichment_and_html_tab5(self) -> None:
        compiled = compile_rubrics_from_source(ROOT, write_presets=False)
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "README.md").write_text("# Synthetic Sample\n", encoding="utf-8")
            (t / "src" / "app.py").parent.mkdir(parents=True)
            (t / "src" / "app.py").write_text("def run():\n    return 1\n", encoding="utf-8")
            scaff = scaffold_custom_rubric_stub(t, "fintech-ledger")
            self.assertTrue(Path(scaff["rubricStubPath"]).is_file())
            self.assertTrue(Path(scaff["configPath"]).is_file())
            self.assertTrue(scaff["configCreated"])

            items = [{"itemId": "IMP-01", "priority": "P1", "area": "engineering", "title": "[eng.solid.srp.file-cohesion] Fix oversize module", "issue": "Too big", "recommendedAction": "Split module."}]
            enrich_improvement_items_with_playbooks(items, compiled["fullCatalogPack"])
            self.assertTrue(items[0].get("industryStandards"))
            self.assertTrue(items[0].get("improvementPlaybook"))

            dossier = generate_target_repo_feedback_report(t, save_to_db=False, include_ops_live=False)
            html_out = render_interactive_html_report(dossier)
            self.assertIn("How-to-Improve Playbook", html_out)
            self.assertIn("appliedOverridesCount", json.dumps(dossier["extensibility"]))


if __name__ == "__main__":
    unittest.main()
