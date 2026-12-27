"""Regression tests for PLAN-37 Phase 3: JS/TS ESM analyzer, external Python AST & zero-CDN scan."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC_PY = str(ROOT / "src" / "python")
if SRC_PY not in sys.path:
    sys.path.insert(0, SRC_PY)

from agentic_scorecard.js_static_analyzer import (  # noqa: E402
    analyze_js_esm_complexity_and_cycles,
    scan_static_external_cdn_links,
)
from agentic_scorecard.structural_linter import (  # noqa: E402
    analyze_polyglot_complexity_and_cycles,
    analyze_python_complexity_and_cycles,
)


class TestJsEsmAndZeroCdn(unittest.TestCase):
    def test_01_esm_acyclic_and_complexity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "js").mkdir()
            (root / "js" / "math.js").write_text("export function add(a, b) { return a + b; }\n", encoding="utf-8")
            (root / "js" / "app.js").write_text(
                "import { add } from './math.js';\n"
                "export function decide(x) {\n"
                "  if (x > 0 && x < 10) { return add(x, 1); }\n"
                "  for (let i = 0; i < x; i++) { if (i === 3 || i === 5) return i; }\n"
                "  return x > 20 ? 1 : 0;\n"
                "}\n",
                encoding="utf-8",
            )
            res = analyze_js_esm_complexity_and_cycles(root)
            self.assertTrue(res["passed"], msg=res)
            self.assertEqual(res["modulesAnalyzed"], 2)
            self.assertEqual(res["importCycles"], [])
            self.assertGreaterEqual(res["maxFunctionComplexity"], 6)
            self.assertEqual(res["maxFunctionName"], "js/app.js:decide")

    def test_02_esm_cycle_detection_and_comment_stripping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src" / "a.js").write_text("import { b } from './b.js';\nexport const a = b;\n", encoding="utf-8")
            (root / "src" / "b.js").write_text("import { c } from './c';\nexport const b = c;\n", encoding="utf-8")
            (root / "src" / "c.js").write_text("// import { nope } from './nope.js';\nimport { a } from './a.js';\nexport const c = a;\n", encoding="utf-8")
            res = analyze_js_esm_complexity_and_cycles(root)
            self.assertFalse(res["passed"])
            self.assertEqual(res["modulesAnalyzed"], 3)
            self.assertGreaterEqual(len(res["importCycles"]), 1)

    def test_03_external_python_ast_and_polyglot_merge(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pkg").mkdir()
            (root / "pkg" / "worker.py").write_text(
                "def compute(n):\n    if n > 0:\n        return n\n    return 0\n",
                encoding="utf-8",
            )
            (root / "web").mkdir()
            (root / "web" / "ui.mjs").write_text("export const render = (v) => { return v ? 1 : 0; };\n", encoding="utf-8")
            py_res = analyze_python_complexity_and_cycles(root)
            self.assertEqual(py_res["modulesAnalyzed"], 1)
            self.assertEqual(py_res["maxFunctionComplexity"], 2)
            poly = analyze_polyglot_complexity_and_cycles(root)
            self.assertEqual(poly["pythonModules"], 1)
            self.assertEqual(poly["jsModules"], 1)
            self.assertEqual(poly["modulesAnalyzed"], 2)
            self.assertTrue(poly["passed"])

    def test_04_zero_cdn_scan_flags_runtime_links_and_ignores_prose(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "clean.html").write_text(
                '<!doctype html><html><head>'
                '<meta property="og:url" content="https://example.invalid"/>'
                '<link rel="canonical" href="https://example.invalid/"/>'
                '<!-- <script src="https://cdn.example.invalid/old.js"></script> -->'
                '<link rel="stylesheet" href="css/app.css"/>'
                '</head><body><a href="https://example.invalid">Docs</a></body></html>\n',
                encoding="utf-8",
            )
            clean_res = scan_static_external_cdn_links(root)
            self.assertTrue(clean_res["passed"], msg=clean_res)
            self.assertEqual(clean_res["externalLinksCount"], 0)

            (root / "dirty.html").write_text(
                '<script src="https://cdn.jsdelivr.net/npm/x.js"></script>'
                '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter"/>\n',
                encoding="utf-8",
            )
            (root / "style.css").write_text('@import url("https://unpkg.com/reset.css");\n', encoding="utf-8")
            dirty_res = scan_static_external_cdn_links(root)
            self.assertFalse(dirty_res["passed"])
            self.assertEqual(dirty_res["externalLinksCount"], 3)


if __name__ == "__main__":
    unittest.main()
