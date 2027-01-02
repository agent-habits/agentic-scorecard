"""Unit tests for `config_presets.py`: commented `scorecard.yaml`, 4 presets & `--config explain`."""
from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.cli import main as cli_main
from agentic_scorecard.config_presets import (
    GOVERNANCE_PRESETS,
    explain_effective_config,
    export_repo_config_yaml_with_diff,
    list_governance_presets,
    render_commented_scorecard_yaml,
)
from agentic_scorecard.governance_store import GovernancePolicyStore
from agentic_scorecard.repo_config import load_repo_config
from agentic_scorecard.scan_manager import PortalScanManager, WorkspaceRegistry
from agentic_scorecard.yaml_codec import loads_yaml

ROOT_DIR = Path(__file__).resolve().parents[2]


class TestConfigPresetsAndExplain(unittest.TestCase):
    def test_commented_scorecard_yaml_and_shorthand_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            yaml_cfg = "\n".join([
                "# Compact repo governance config",
                "preset: team-production  # balanced defaults",
                "depth: comprehensive  # override depth",
                "enforcement: observe-only  # never block CI",
                "referenceScore: 7.2  # target posture",
                "sizing:",
                "  idealLines: 450  # soft target",
                "  hardCeiling: 900  # hard ceiling",
                "ignore:",
                "  - generated/**",
                "",
            ])
            (troot / "scorecard.yaml").write_text(yaml_cfg, encoding="utf-8", newline="\n")
            cfg = load_repo_config(troot)
            self.assertTrue(cfg["configFound"])
            self.assertEqual(cfg["configPath"], "scorecard.yaml")
            self.assertEqual(cfg["preset"], "team-production")
            self.assertEqual(cfg["extends"], "comprehensive")
            self.assertEqual(cfg["enforcement"], "observe-only")
            self.assertFalse(cfg["blockOnRegression"])
            self.assertEqual(cfg["minimumPassScore"], 7.2)
            self.assertEqual(cfg["standards"]["idealFileLines"], 450)
            self.assertEqual(cfg["standards"]["hardCeilingLines"], 900)
            self.assertEqual(cfg["excludePaths"], ["generated/**"])

    def test_json_backward_compatibility(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            (troot / "agentic-scorecard.config.json").write_text(
                json.dumps({"extends": "standard", "minimumPassScore": 6.8, "standards": {"idealFileLines": 380}}),
                encoding="utf-8",
            )
            cfg = load_repo_config(troot)
            self.assertTrue(cfg["configFound"])
            self.assertEqual(cfg["configPath"], "agentic-scorecard.config.json")
            self.assertEqual(cfg["extends"], "standard")
            self.assertEqual(cfg["minimumPassScore"], 6.8)
            self.assertEqual(cfg["standards"]["idealFileLines"], 380)

    def test_all_four_presets_defined(self) -> None:
        presets = list_governance_presets()
        ids = {p["id"] for p in presets}
        self.assertEqual(ids, {"prototype-solo", "team-production", "enterprise-governed", "observe-only"})
        for p in presets:
            self.assertIn("summary", p)
            self.assertIn("standards", p)
            self.assertIn(p["enforcement"], ("observe-only", "advisory", "enforced"))

    def test_six_layer_precedence_and_provenance(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            (troot / "scorecard.yaml").write_text(
                "preset: team-production\nreferenceScore: 6.9\nexclude:\n  - dist/**\n",
                encoding="utf-8", newline="\n",
            )
            gs = GovernancePolicyStore(None)
            gs.update_org({"name": "Acme Org", "minimumPassScore": 6.2, "disabledDisciplines": ["narrative-writing"]})
            gs.upsert_group({"id": "web-apps", "name": "Web Apps", "repos": [troot.name], "disabledCriteria": ["ux.legacy.old"]})
            gs.update_repo_policy(troot.name, {"minimumPassScore": 7.5, "strictness": "lenient", "enabledDisciplines": ["narrative-writing"]})

            exp = explain_effective_config(troot, gov_store=gs, repo_slug=troot.name)
            self.assertEqual(exp["layers"], ["default", "preset", "org", "group", "repo-file", "app-override"])
            km = {k["key"]: k for k in exp["knobs"]}
            self.assertEqual(km["preset"]["source"], "repo-file")
            self.assertEqual(km["preset"]["value"], "team-production")
            self.assertEqual(km["profile"]["source"], "preset")
            self.assertEqual(km["profile"]["value"], "standard")
            self.assertEqual(km["minimumPassScore"]["source"], "app-override")
            self.assertEqual(km["minimumPassScore"]["value"], 7.5)
            self.assertEqual(km["minimumPassScore"]["inheritedValue"], 6.9)
            self.assertTrue(km["minimumPassScore"]["overridden"])
            self.assertEqual(km["scoringStrictness"]["source"], "app-override")
            self.assertEqual(km["scoringStrictness"]["value"], "lenient")
            self.assertEqual(km["excludePaths"]["source"], "repo-file")
            self.assertEqual(km["disabledDisciplines"]["source"], "app-override")
            self.assertEqual(km["disabledDisciplines"]["value"], [])
            self.assertEqual(km["disabledCriteria"]["source"], "group")
            self.assertEqual(km["disabledCriteria"]["value"], ["ux.legacy.old"])
            for k in exp["knobs"]:
                self.assertTrue(k["rationale"])
                self.assertIn(k["source"], exp["layers"])

    def test_compact_yaml_export_under_15_lines_and_parses(self) -> None:
        text = render_commented_scorecard_yaml({"preset": "team-production"}, compact=True)
        lines = text.strip().splitlines()
        self.assertLessEqual(len(lines), 15)
        self.assertIn("#", text)
        parsed = loads_yaml(text)
        self.assertEqual(parsed["preset"], "team-production")

        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            (troot / "agentic-scorecard.config.json").write_text(json.dumps({"extends": "standard", "minimumPassScore": 6.5}), encoding="utf-8")
            exp_yaml = export_repo_config_yaml_with_diff(troot)
            self.assertLessEqual(exp_yaml["lineCount"], 15)
            self.assertTrue(exp_yaml["diffLines"])
            self.assertEqual(exp_yaml["existingFormat"], "json")

    def test_cli_and_api_v1_endpoints(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli_main(["--target", str(ROOT_DIR), "--config", "presets"])
        self.assertEqual(rc, 0)
        self.assertEqual(len(json.loads(buf.getvalue())["presets"]), 4)

        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            rc2 = cli_main(["--target", str(ROOT_DIR), "--config", "explain"])
        self.assertEqual(rc2, 0)
        self.assertGreaterEqual(len(json.loads(buf2.getvalue())["knobs"]), 10)

        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            (troot / "scorecard.yaml").write_text("preset: observe-only\n", encoding="utf-8", newline="\n")
            reg = WorkspaceRegistry([troot])
            mgr = PortalScanManager(reg)
            router = ApiV1Router(reg, mgr, lambda _p: [], governance_store=GovernancePolicyStore(None))

            c1, _, b1 = router.handle_get("/api/v1/policy/presets", {})
            self.assertEqual(c1, 200)
            self.assertEqual(len(json.loads(b1)["presets"]), 4)

            c2, _, b2 = router.handle_get(f"/api/v1/repos/{troot.name}/config/explain", {})
            self.assertEqual(c2, 200)
            self.assertEqual(json.loads(b2)["preset"], "observe-only")

            c3, _, b3 = router.handle_get(f"/api/v1/repos/{troot.name}/config/export-yaml", {})
            self.assertEqual(c3, 200)
            self.assertLessEqual(json.loads(b3)["lineCount"], 15)


if __name__ == "__main__":
    unittest.main()
