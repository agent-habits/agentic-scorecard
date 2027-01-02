"""Unit tests for N-layer component config/policy cascade, GovernancePolicyStore v2, CLI & API v1."""
from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.cli import main as cli_main
from agentic_scorecard.component_policy import (
    explain_component_config,
    export_component_config_yaml_with_diff,
    resolve_component_effective_policy,
)
from agentic_scorecard.governance_store import GovernancePolicyStore
from agentic_scorecard.scan_manager import PortalScanManager, WorkspaceRegistry


def _make_cascade_repo(root: Path) -> None:
    for rel in ("services/billing/api", "services/billing/worker"):
        (root / rel).mkdir(parents=True, exist_ok=True)
    (root / "services/billing/api/app.py").write_text("def ok():\n    return 1\n", encoding="utf-8")
    (root / "services/billing/worker/job.py").write_text("def run():\n    return 1\n", encoding="utf-8")
    (root / "scorecard.yaml").write_text(
        "\n".join([
            "preset: team-production",
            "referenceScore: 6.8",
            "components:",
            "  - id: services",
            "    path: services",
            "    maturity: production",
            "    weight: 1.5",
            "    children:",
            "      - id: billing",
            "        path: billing",
            "        maturity: production",
            "        weight: 2.0",
            "        children:",
            "          - id: billing-api",
            "            path: api",
            "          - id: billing-worker",
            "            path: worker",
            "            maturity: experimental",
        ]) + "\n",
        encoding="utf-8",
    )
    (root / "services/billing/scorecard.yaml").write_text(
        "\n".join([
            "preset: enterprise-governed",
            "sizing:",
            "  idealLines: 280",
            "disabledDisciplines:",
            "  - artistic-audiovisual",
        ]) + "\n",
        encoding="utf-8",
    )


class TestComponentPolicyCascade(unittest.TestCase):
    def test_n_layer_inheritance_and_reset_to_parent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "mono"
            _make_cascade_repo(root)
            gov_path = Path(tmp) / "governance-policies.json"
            # Seed legacy v1 file without `components` key
            gov_path.write_text(json.dumps({
                "version": 1,
                "org": {"name": "Acme", "minimumPassScore": 6.2, "disabledDisciplines": ["financial"]},
                "groups": {"core": {"id": "core", "name": "Core", "repos": ["mono"], "disabledCriteria": ["ux.a11y.wcag-semantics-and-contrast"]}},
                "repos": {"mono": {"strictness": "balanced"}},
            }), encoding="utf-8")
            store = GovernancePolicyStore(gov_path)
            self.assertEqual(store.get_component_policy("mono", "billing-api"), {})

            # Ancestor inherits co-located billing preset + sizing + org/group disables
            exp = explain_component_config(root, "billing-api", gov_store=store, repo_slug="mono")
            km = {k["key"]: k for k in exp["knobs"]}
            self.assertEqual(km["preset"]["value"], "enterprise-governed")
            self.assertEqual(km["preset"]["source"], "component-file:billing")
            self.assertEqual(km["idealFileLines"]["value"], 280)
            self.assertIn("financial", km["disabledDisciplines"]["value"])
            self.assertIn("artistic-audiovisual", km["disabledDisciplines"]["value"])
            self.assertFalse(km["idealFileLines"]["overriddenAtComponent"])
            self.assertFalse(exp["hasAppOverride"])

            # Apply component-level app override on billing-api
            store.update_component_policy("mono", "billing-api", {
                "weight": 3.5, "standards": {"idealFileLines": 220},
                "disabledDisciplines": ["narrative-writing"],
                "enabledDisciplines": ["artistic-audiovisual"],
            })
            pol = resolve_component_effective_policy(root, "billing-api", gov_store=store, repo_slug="mono")
            self.assertTrue(pol["hasAppOverride"])
            self.assertEqual(pol["weight"], 3.5)
            self.assertEqual(pol["standards"]["idealFileLines"], 220)
            self.assertIn("narrative-writing", pol["disabledDisciplines"])
            self.assertNotIn("artistic-audiovisual", pol["disabledDisciplines"])
            km2 = {k["key"]: k for k in pol["knobs"]}
            self.assertTrue(km2["weight"]["overriddenAtComponent"])
            self.assertEqual(km2["weight"]["source"], "component-app:billing-api")

            # Export co-located YAML includes only component-level overrides
            yd = export_component_config_yaml_with_diff(root, "billing-api", gov_store=store, repo_slug="mono")
            self.assertEqual(yd["targetConfigPath"], "services/billing/api/scorecard.yaml")
            self.assertIn("weight: 3.5", yd["yamlContent"])
            self.assertIn("idealLines: 220", yd["yamlContent"])

            # 1-click Reset to Parent reverts cleanly
            self.assertTrue(store.reset_component_policy("mono", "billing-api"))
            pol_after = resolve_component_effective_policy(root, "billing-api", gov_store=store, repo_slug="mono")
            self.assertFalse(pol_after["hasAppOverride"])
            self.assertEqual(pol_after["standards"]["idealFileLines"], 280)
            self.assertIn("artistic-audiovisual", pol_after["disabledDisciplines"])

    def test_cli_explain_and_export_component(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "mono"
            _make_cascade_repo(root)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cli_main(["--target", str(root), "--config", "explain", "--component", "billing-api"])
            self.assertEqual(rc, 0)
            data = json.loads(buf.getvalue())
            self.assertEqual(data["componentId"], "billing-api")
            self.assertEqual(data["ancestors"], ["services", "billing"])

            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                rc2 = cli_main(["--target", str(root), "--config", "export-yaml", "--component", "billing"])
            self.assertEqual(rc2, 0)
            yd = json.loads(buf2.getvalue())
            self.assertEqual(yd["targetConfigPath"], "services/billing/scorecard.yaml")

    def test_api_v1_component_config_and_policy_routes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "mono"
            _make_cascade_repo(root)
            reg = WorkspaceRegistry([root])
            mgr = PortalScanManager(reg)
            store = GovernancePolicyStore(Path(tmp) / "gov.json")
            router = ApiV1Router(reg, mgr, lambda paths: [{"slug": "mono", "root": root, "dossier": {"componentAudit": {"components": []}}}], governance_store=store)

            c, _, raw = router.handle_get("/api/v1/repos/mono/components/billing-api/config", {})
            self.assertEqual(c, 200)
            self.assertIn("yamlExport", json.loads(raw))

            c, _, raw = router.handle_put("/api/v1/repos/mono/components/billing-api/policy", {"weight": 2.5, "maturity": "beta"})
            self.assertEqual(c, 200)
            self.assertEqual(json.loads(raw)["weight"], 2.5)

            c, _, raw = router.handle_get("/api/v1/repos/mono/components/billing-api/policy", {})
            self.assertEqual(c, 200)
            self.assertTrue(json.loads(raw)["hasAppOverride"])

            c, _, raw = router.handle_delete("/api/v1/repos/mono/components/billing-api/policy")
            self.assertEqual(c, 200)
            self.assertTrue(json.loads(raw)["reset"])

            c, _, _ = router.handle_get("/api/v1/repos/mono/components/no-such-comp/policy", {})
            self.assertEqual(c, 404)


if __name__ == "__main__":
    unittest.main()
