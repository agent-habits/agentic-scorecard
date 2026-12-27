"""Regression tests for PLAN-37 Phase 1: external-repo probe coverage, CI drift & static web roots."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC_PY = str(ROOT / "src" / "python")
if SRC_PY not in sys.path:
    sys.path.insert(0, SRC_PY)

from agentic_scorecard import (  # noqa: E402
    RubricStore,
    audit_repo_organization,
    run_all_probes,
)
from agentic_scorecard.repo_hygiene import detect_static_web_root  # noqa: E402


class TestExternalRepoGeneralization(unittest.TestCase):
    def test_01_full_catalog_probe_coverage_on_external_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ext = Path(tmp) / "ext-sample"
            (ext / "src").mkdir(parents=True)
            (ext / "tests").mkdir()
            (ext / "README.md").write_text("# Ext\n", encoding="utf-8")
            (ext / ".gitignore").write_text(".env\n", encoding="utf-8")
            (ext / "src" / "app.py").write_text("def ok():\n    return 1\n", encoding="utf-8")
            (ext / "tests" / "test_app.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")

            pack = RubricStore(ROOT).load_tier_pack("full-catalog")
            all_cids = {
                cr["id"]
                for d in pack["disciplines"]
                for dom in d["domains"]
                for cat in dom["categories"]
                for cr in cat["criteria"]
            }
            probes = run_all_probes(ext)
            missing = sorted(all_cids - set(probes.keys()))
            self.assertEqual(missing, [], msg=f"Missing external probes: {missing}")

    def test_02_static_web_root_exempt_from_root_dir_penalty(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp) / "static-pages-app"
            site.mkdir()
            (site / "index.html").write_text("<!doctype html><html><body>hi</body></html>\n", encoding="utf-8")
            (site / "CNAME").write_text("example.invalid\n", encoding="utf-8")
            (site / ".gitignore").write_text(".env\n", encoding="utf-8")
            (site / "README.md").write_text("# Static App\n", encoding="utf-8")
            for d in ("css", "js", "assets", "levels", "images", "fonts", "docs", "tests", "scripts", "tools", "schemas", "examples", "data", "config"):
                (site / d).mkdir()

            sw = detect_static_web_root(site)
            self.assertTrue(sw["isStaticWebRoot"], msg=sw)
            org = audit_repo_organization(site)
            self.assertTrue(org["passed"], msg=org)
            self.assertTrue(org["isStaticWebRoot"])
            self.assertEqual(org["effectiveRootDirCount"], 8)

            probes = run_all_probes(site)
            eng_org = probes["eng.org.repo-organization-and-hygiene"]
            self.assertGreaterEqual(eng_org["score"], 8.5, msg=eng_org)
            self.assertNotIn("Consolidate non-static", str(eng_org["nextSteps"]))

    def test_03_ci_drift_check_and_permission_boundaries_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ext = Path(tmp) / "ci-drift-app"
            (ext / ".github" / "workflows").mkdir(parents=True)
            (ext / ".agents" / "rules").mkdir(parents=True)
            (ext / ".gitignore").write_text(".env\n", encoding="utf-8")
            (ext / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
            (ext / "SECURITY.md").write_text("# Security\n", encoding="utf-8")
            (ext / "README.md").write_text("# App\n", encoding="utf-8")
            (ext / "package.json").write_text(
                json.dumps({"name": "drift-app", "version": "0.1.0", "scripts": {"validate:drift": "node check.mjs"}}),
                encoding="utf-8",
            )
            (ext / ".github" / "workflows" / "ci.yml").write_text(
                "name: CI\npermissions:\n  contents: read\non: [push]\njobs:\n  t:\n    runs-on: ubuntu-latest\n    steps:\n      - run: npm run validate:drift\n",
                encoding="utf-8",
            )
            probes = run_all_probes(ext)
            drift = probes["qual.drift.version-and-artifact-sync"]
            self.assertGreaterEqual(drift["score"], 8.5, msg=drift)
            self.assertNotIn("Add a single-command version/doc consistency script", str(drift["nextSteps"]))

            h3 = probes["habits.h3.explicit-permission-boundaries"]
            self.assertGreaterEqual(h3["score"], 8.5, msg=h3)
            self.assertIn("workflowPermissions=True", h3["evidence"][0])


if __name__ == "__main__":
    unittest.main()
