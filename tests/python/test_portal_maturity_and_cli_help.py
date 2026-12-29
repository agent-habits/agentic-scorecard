"""Regression tests for portal CSS/asset integrity, fail-loud loader, maturity gates & CLI help."""

from __future__ import annotations

import json
import re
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
    audit_css_variables,
    audit_portal_component,
    create_portal_server,
    evaluate_components_and_anomalies,
    generate_target_repo_feedback_report,
    render_feedback_report_markdown,
    render_interactive_html_report,
    write_feedback_report_bundle,
)
from agentic_scorecard import portal_ui  # noqa: E402


class TestPortalMaturityAndCliHelp(unittest.TestCase):
    def test_01_css_variable_audit_catches_undefined_and_passes_real_css(self) -> None:
        bad = audit_css_variables(":root{--elev:#151a22;}.chip{background:var(--bg-elev);}")
        self.assertFalse(bad["passed"])
        self.assertEqual(bad["undefinedVars"], ["--bg-elev"])
        real_css = (ROOT / "src" / "portal" / "assets" / "command-center.css").read_text(encoding="utf-8")
        good = audit_css_variables(real_css)
        self.assertTrue(good["passed"], msg=f"Undefined CSS vars: {good['undefinedVars']}")
        self.assertEqual(good["undefinedVars"], [])

    def test_02_portal_asset_loader_fails_loud_on_missing_file(self) -> None:
        with self.assertRaises(FileNotFoundError):
            portal_ui._read_portal_asset("does-not-exist-asset.css")

    def test_03_portal_component_audit_passes_on_repo(self) -> None:
        res = audit_portal_component(ROOT)
        self.assertEqual(res["missingAssets"], [])
        self.assertEqual(res["undefinedCssVars"], [])
        self.assertEqual(res["cdnHits"], [])
        self.assertGreaterEqual(res["apiSchemaCount"], 8)
        static_checks = [c for c in res["checks"] if c["id"] != "portal-playwright-axe"]
        self.assertTrue(all(c["passed"] for c in static_checks), msg=json.dumps(res, indent=2))
        if "playwright-axe-report" in res["missingEvidence"]:
            self.assertLessEqual(res["score"], 8.5)
        else:
            self.assertGreaterEqual(res["score"], 8.5)

    def test_04_portal_server_health_and_full_styled_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "sample-repo"
            (repo / "src").mkdir(parents=True)
            (repo / "README.md").write_text("# Sample\n", encoding="utf-8")
            (repo / "src" / "app.py").write_text("def hi():\n    return 1\n", encoding="utf-8")
            dossier = generate_target_repo_feedback_report(repo, save_to_db=False, include_ops_live=False)
            md_txt = render_feedback_report_markdown(dossier)
            write_feedback_report_bundle(dossier, md_txt, render_interactive_html_report(dossier, markdown_text=md_txt))

            httpd = create_portal_server([repo], port=0, portal_mode="legacy")
            port = httpd.server_address[1]
            th = threading.Thread(target=httpd.serve_forever, daemon=True)
            th.start()
            try:
                health = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=10).read().decode("utf-8"))
                self.assertEqual(health["status"], "ok")
                self.assertEqual(health["portalViews"], 8)
                self.assertGreater(health["assets"]["command-center.css"], 5000)

                css = urllib.request.urlopen(f"http://127.0.0.1:{port}/portal-assets/command-center.css", timeout=10).read().decode("utf-8")
                self.assertGreater(len(css), 5000)
                self.assertNotIn("var(--bg-elev)", css)

                html_txt = urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=10).read().decode("utf-8")
                self.assertIn("data-portal-version=", html_txt)
                style_m = re.search(r"<style>([\s\S]*?)</style>", html_txt)
                self.assertIsNotNone(style_m)
                self.assertGreater(len(style_m.group(1)), 5000)
            finally:
                httpd.shutdown()
                httpd.server_close()
                th.join(timeout=5)

            # Default portal mode serves the built Governance Console SPA (`next`)
            next_srv = create_portal_server([repo], port=0)
            nport = next_srv.server_address[1]
            nth = threading.Thread(target=next_srv.serve_forever, daemon=True)
            nth.start()
            try:
                v1_health = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{nport}/api/v1/health", timeout=10).read().decode("utf-8"))
                self.assertEqual(v1_health["portalMode"], "next")
                spa_html = urllib.request.urlopen(f"http://127.0.0.1:{nport}/", timeout=10).read().decode("utf-8")
                self.assertIn("/assets/", spa_html)
            finally:
                next_srv.shutdown()
                next_srv.server_close()
                nth.join(timeout=5)

    def test_05_symmetric_maturity_anomalies(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Underperforming production component (no tests, no docs)
            (root / "weak").mkdir()
            (root / "weak" / "a.py").write_text("x = 1\n", encoding="utf-8")
            (root / "weak" / "b.py").write_text("y = 2\n", encoding="utf-8")
            # Strong beta component (has docs, syntax OK, matching test)
            (root / "strong").mkdir()
            (root / "strong" / "README.md").write_text("# Strong\n", encoding="utf-8")
            (root / "strong" / "mod.py").write_text("def ok():\n    return 1\n", encoding="utf-8")
            (root / "tests").mkdir()
            (root / "tests" / "test_mod.py").write_text("def test_mod():\n    assert True\n", encoding="utf-8")
            cfg = {
                "isSelfRepo": False,
                "ignoreDirs": [],
                "excludePaths": [],
                "components": [
                    {"id": "weak", "path": "weak", "maturity": "production", "tags": ["core"], "scoreIndependently": True, "allowScoreDip": False},
                    {"id": "strong", "path": "strong", "maturity": "beta", "tags": ["core"], "scoreIndependently": True, "allowScoreDip": True},
                ],
            }
            audit = evaluate_components_and_anomalies(root, cfg)
            codes = {(a["componentId"], a["code"]) for a in audit["anomalies"]}
            self.assertIn(("weak", "MATURITY_MISMATCH"), codes)
            self.assertIn(("strong", "MATURITY_READY_TO_PROMOTE"), codes)

    def test_06_grouped_cli_help_modes_and_readme_script_paths(self) -> None:
        hp = subprocess.run([sys.executable, str(ROOT / "scorecard.py"), "--help"], capture_output=True, text=True, check=False)
        self.assertEqual(hp.returncode, 0, msg=hp.stderr)
        for grp in ("1. Quickstart & Core Scoring", "2. Rubric Compilation", "3. Web Command Center Portal", "4. Air-Gapped Exports", "5. Operational PR Gates", "6. Calibration"):
            self.assertIn(grp, hp.stdout)

        mp = subprocess.run([sys.executable, str(ROOT / "scorecard.py"), "modes"], capture_output=True, text=True, check=False)
        self.assertEqual(mp.returncode, 0, msg=mp.stderr)
        self.assertIn("docker --target . --mode byo-host", mp.stdout)

        pat = re.compile(r"python\s+([^\s`]+\.py)")
        for doc in (ROOT / "README.md", ROOT / "src" / "scripts" / "README.md"):
            text = doc.read_text(encoding="utf-8")
            for m in pat.finditer(text):
                rel = m.group(1)
                if "<" in rel or "*" in rel:
                    continue
                self.assertTrue((ROOT / rel).is_file(), f"{doc} references missing script: {rel}")


if __name__ == "__main__":
    unittest.main()
