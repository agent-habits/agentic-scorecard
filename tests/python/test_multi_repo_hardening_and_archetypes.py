"""Unit Tests for Nested Roots, JSONC/BOM Validation, Polyglot Coverage & Extended Archetypes."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard import (  # noqa: E402
    build_full_repo_chunks,
    detect_repo_archetypes,
    evaluate_and_rollup,
    filter_rubric_by_evidence_track,
    filter_rubric_by_scope_and_depth,
    load_rubric_preset,
    run_all_probes,
    run_python_structural_and_lint_audit,
)
from agentic_scorecard.repo_config import detect_repo_profile  # noqa: E402
from agentic_scorecard.sre_observability import run_sre_observed_evaluation  # noqa: E402


class TestMultiRepoHardeningAndArchetypes(unittest.TestCase):
    def test_01_jsonc_comments_and_utf8_bom_zero_false_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# Sample TS Repo\n", encoding="utf-8")
            (root / ".gitignore").write_text("node_modules/\n", encoding="utf-8")
            (root / "tsconfig.json").write_text(
                '{\n  "compilerOptions": {\n    // allow TS comments + trailing comma\n    "target": "ES2022",\n    "strict": true,\n  },\n}\n',
                encoding="utf-8",
            )
            (root / "package.json").write_bytes("\ufeff{\"name\": \"bom-pkg\", \"version\": \"1.0.0\"}\n".encode("utf-8"))

            audit = run_python_structural_and_lint_audit(root)
            self.assertTrue(audit["passed"], msg=audit["violations"])
            self.assertEqual(audit["summary"]["jsonErrorsCount"], 0)

    def test_02_nested_project_root_detection_and_zero_false_challenges(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            outer = Path(tmp) / "world-sample"
            inner = outer / "world-sample"
            (inner / ".github" / "workflows").mkdir(parents=True)
            (inner / "frontend" / "src").mkdir(parents=True)
            (inner / "docs").mkdir()
            (inner / "README.md").write_text("# Nested Project\n", encoding="utf-8")
            (inner / "AGENTS.md").write_text("# Agent Rules\n", encoding="utf-8")
            (inner / ".gitignore").write_text("node_modules/\n", encoding="utf-8")
            (inner / ".github" / "workflows" / "ci.yml").write_text("name: CI\n", encoding="utf-8")
            (inner / "frontend" / "src" / "App.tsx").write_text("export const App = () => null;\n", encoding="utf-8")

            prof = detect_repo_profile(outer)
            self.assertEqual(prof["effectiveRoot"], str(inner.resolve()).replace("\\", "/"))
            self.assertIn("world-sample/AGENTS.md", prof["agentDocs"])
            self.assertIn("world-sample/frontend/src", prof["sourceDirs"])
            self.assertTrue(prof["hasCiWorkflow"])

            comp = load_rubric_preset("comprehensive")
            scoped = filter_rubric_by_evidence_track(filter_rubric_by_scope_and_depth(comp, depth="comprehensive"), "internal")
            rep = evaluate_and_rollup(scoped, run_all_probes(outer), {"targetRepo": {"name": outer.name, "path": str(outer)}})
            self.assertEqual(rep["summary"]["adversarialChallengesCount"], 0)

    def test_03_polyglot_extensions_and_archetype_activation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# Game & World\n", encoding="utf-8")
            (root / ".gitignore").write_text(".repo-scoring/\n", encoding="utf-8")
            (root / "policies").mkdir()
            (root / "policies" / "guard.rego").write_text("package guard\nallow = true\n", encoding="utf-8")
            (root / "ui").mkdir()
            (root / "ui" / "Panel.jsx").write_text("export default function Panel(){ return null; }\n", encoding="utf-8")
            (root / "ui" / "Page.astro").write_text("---\n---\n<div>hi</div>\n", encoding="utf-8")
            (root / "levels").mkdir()
            (root / "levels" / "ch01.json").write_text('{"id": 1}\n', encoding="utf-8")
            (root / "lore").mkdir()
            (root / "lore" / "world.md").write_text("# Lore\n", encoding="utf-8")
            (root / "assets").mkdir()
            for i in range(10):
                (root / "assets" / f"icon_{i}.svg").write_text("<svg></svg>", encoding="utf-8")

            plan = build_full_repo_chunks(root)
            scanned_files = {c["filePath"] for c in plan["chunks"]}
            for rel in ("policies/guard.rego", "ui/Panel.jsx", "ui/Page.astro"):
                self.assertIn(rel, scanned_files)

            sre = run_sre_observed_evaluation(root, load_rubric_preset("comprehensive"))
            self.assertGreaterEqual(sre["coverage"]["authoredCoveragePercentage"], 95.0)

            arch = detect_repo_archetypes(root)
            self.assertIn("gameplay-mechanics", arch["recommendedExtendedDisciplines"])
            self.assertIn("narrative-writing", arch["recommendedExtendedDisciplines"])
            self.assertIn("artistic-audiovisual", arch["recommendedExtendedDisciplines"])


if __name__ == "__main__":
    unittest.main()
