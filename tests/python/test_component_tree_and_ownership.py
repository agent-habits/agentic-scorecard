"""Unit & Cross-Runtime Parity Tests for Hierarchical Component Trees & Ownership."""
from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from agentic_scorecard import (
    assign_files_to_components,
    build_component_tree,
    evaluate_components_and_anomalies,
    resolve_file_owner,
    validate_component_tree,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


def _make_monorepo(root: Path) -> None:
    for rel in (
        "services/billing/api/webhooks",
        "services/billing/worker",
        "services/auth",
        "docs/guides",
    ):
        (root / rel).mkdir(parents=True, exist_ok=True)
    (root / "services/billing/api/webhooks/stripe.py").write_text("def handle():\n    return True\n", encoding="utf-8")
    (root / "services/billing/api/server.py").write_text("def serve():\n    return 200\n", encoding="utf-8")
    (root / "services/billing/shared.py").write_text("def money():\n    return 0\n", encoding="utf-8")
    (root / "services/billing/worker/job.py").write_text("def run():\n    return None\n", encoding="utf-8")
    (root / "services/auth/login.py").write_text("def login():\n    return True\n", encoding="utf-8")
    (root / "docs/guides/index.md").write_text("# Guide\n", encoding="utf-8")
    (root / "README.md").write_text("# Monorepo\n", encoding="utf-8")
    (root / "scorecard.yaml").write_text(
        "\n".join([
            "preset: team-production",
            "components:",
            "  - id: services",
            "    path: services",
            "    maturity: production",
            "    children:",
            "      - id: billing",
            "        path: billing",
            "        maturity: production",
            "        weight: 2.0",
            "        children:",
            "          - id: billing-api",
            "            path: api",
            "            weight: 2.0",
            "            children:",
            "              - id: billing-webhooks",
            "                path: webhooks",
            "                maturity: experimental",
            "      - id: auth",
            "        path: auth",
            "        maturity: beta",
            "  - id: docs",
            "    path: docs",
            "    weight: 0.5",
        ]) + "\n",
        encoding="utf-8",
    )
    (root / "services/billing/scorecard.yaml").write_text(
        "\n".join([
            "preset: enterprise-governed",
            "weight: 3.0",
            "sizing:",
            "  idealLines: 300",
            "children:",
            "  - id: billing-worker",
            "    path: worker",
            "    maturity: beta",
        ]) + "\n",
        encoding="utf-8",
    )


class TestComponentTreeAndOwnership(unittest.TestCase):
    def test_four_level_tree_colocated_override_and_isolation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_monorepo(root)
            res = build_component_tree(root)
            self.assertTrue(res["valid"], msg=res["validationErrors"])
            self.assertEqual(res["maxDepth"], 3)
            self.assertEqual(res["colocatedConfigCount"], 1)

            by_id = res["byId"]
            self.assertEqual(by_id["services"]["depth"], 0)
            self.assertEqual(by_id["billing"]["parentId"], "services")
            self.assertEqual(by_id["billing"]["source"], "colocated-yaml")
            self.assertEqual(by_id["billing"]["configPath"], "services/billing/scorecard.yaml")
            self.assertEqual(by_id["billing"]["preset"], "enterprise-governed")
            self.assertEqual(by_id["billing"]["weight"], 3.0)
            self.assertEqual(by_id["billing"]["standards"]["idealFileLines"], 300)
            self.assertIn("billing-worker", by_id["billing"]["childrenIds"])
            self.assertEqual(by_id["billing-worker"]["path"], "services/billing/worker")
            self.assertEqual(by_id["billing-webhooks"]["ancestors"], ["services", "billing", "billing-api"])
            self.assertEqual(by_id["billing-webhooks"]["depth"], 3)
            self.assertTrue(by_id["billing-webhooks"]["allowScoreDip"])
            self.assertEqual(by_id["billing-webhooks"]["rollupMode"], "isolated")
            self.assertEqual(by_id["docs"]["weight"], 0.5)
            self.assertEqual(by_id["auth"]["weight"], 1.0)

    def test_longest_prefix_ownership_zero_double_counting(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_monorepo(root)
            res = build_component_tree(root)
            files = [
                "README.md",
                "services/billing/shared.py",
                "services/billing/api/server.py",
                "services/billing/api/webhooks/stripe.py",
                "services/billing/worker/job.py",
                "services/auth/login.py",
                "docs/guides/index.md",
            ]
            assign = assign_files_to_components(files, res["nodes"])
            self.assertEqual(assign["fileToComponent"]["services/billing/api/webhooks/stripe.py"], "billing-webhooks")
            self.assertEqual(assign["fileToComponent"]["services/billing/api/server.py"], "billing-api")
            self.assertEqual(assign["fileToComponent"]["services/billing/shared.py"], "billing")
            self.assertEqual(assign["unownedFiles"], ["README.md"])
            total_owned = sum(len(v) for v in assign["ownedFilesByComponent"].values())
            self.assertEqual(total_owned + len(assign["unownedFiles"]), len(files))
            self.assertEqual(
                sorted(assign["subtreeFilesByComponent"]["billing"]),
                sorted([
                    "services/billing/shared.py",
                    "services/billing/api/server.py",
                    "services/billing/api/webhooks/stripe.py",
                    "services/billing/worker/job.py",
                ]),
            )
            self.assertEqual(resolve_file_owner("../outside.py", res["nodes"]), None)

    def test_validation_rejects_cycles_duplicates_dangling_and_bad_values(self) -> None:
        bad = [
            {"id": "a", "path": "a", "_explicitParentId": "b", "weight": 1.0},
            {"id": "b", "path": "b", "_explicitParentId": "a", "weight": -2.0, "rollupMode": "bogus"},
            {"id": "c", "path": "c", "_explicitParentId": "missing", "weight": 1.0},
            {"id": "a", "path": "dup-a", "weight": 1.0},
            {"id": "esc", "path": "../escape", "_pathEscaped": True, "weight": 1.0},
        ]
        codes = {e["code"] for e in validate_component_tree(bad)}
        self.assertTrue({
            "COMPONENT_CYCLE", "INVALID_WEIGHT", "INVALID_ROLLUP_MODE",
            "DANGLING_PARENT_ID", "DUPLICATE_COMPONENT_ID", "PATH_OUTSIDE_REPO",
        }.issubset(codes), msg=codes)

    def test_python_node_parity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_monorepo(root)
            py_tree = build_component_tree(root)
            files = [
                "README.md",
                "services/billing/shared.py",
                "services/billing/api/server.py",
                "services/billing/api/webhooks/stripe.py",
                "services/billing/worker/job.py",
                "services/auth/login.py",
                "docs/guides/index.md",
            ]
            py_assign = assign_files_to_components(files, py_tree["nodes"])
            node_mod = (REPO_ROOT / "src/node/core/component-tree.mjs").as_uri()
            js = (
                f"import {{ buildComponentTree, assignFilesToComponents }} from {json.dumps(node_mod)};"
                f"const t = buildComponentTree({json.dumps(str(root))});"
                f"const a = assignFilesToComponents({json.dumps(files)}, t.nodes);"
                "console.log(JSON.stringify({ nodes: t.nodes.map(n => [n.id, n.path, n.parentId, n.depth, n.weight, n.source, n.rollupMode]), errors: t.validationErrors, map: a.fileToComponent }));"
            )
            proc = subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, check=True)
            nj = json.loads(proc.stdout)
            py_rows = [[n["id"], n["path"], n["parentId"], n["depth"], n["weight"], n["source"], n["rollupMode"]] for n in py_tree["nodes"]]
            self.assertEqual(py_rows, nj["nodes"])
            self.assertEqual(py_tree["validationErrors"], nj["errors"])
            self.assertEqual(py_assign["fileToComponent"], nj["map"])

    def test_flat_v1_config_and_self_repo_smoke(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src/python/core").mkdir(parents=True)
            (root / "src/python/core/a.py").write_text("x = 1\n", encoding="utf-8")
            (root / "agentic-scorecard.config.json").write_text(json.dumps({
                "components": [
                    {"id": "src/python", "path": "src/python", "maturity": "production"},
                    {"id": "src/python/core", "path": "src/python/core", "maturity": "production"},
                ]
            }), encoding="utf-8")
            res = build_component_tree(root)
            self.assertTrue(res["valid"])
            self.assertEqual(res["byId"]["src/python/core"]["parentId"], "src/python")

        self_tree = build_component_tree(REPO_ROOT)
        self.assertTrue(self_tree["valid"], msg=self_tree["validationErrors"])
        self.assertGreaterEqual(self_tree["colocatedConfigCount"], 1)
        self.assertEqual(self_tree["byPath"]["src/node/core"]["configPath"], "src/node/core/.repo-score.json")

        comp_audit = evaluate_components_and_anomalies(REPO_ROOT)
        self.assertIn("componentTree", comp_audit)
        self.assertTrue(comp_audit["componentTree"]["valid"])
        sample = next(c for c in comp_audit["components"] if c["path"] == "src/python/agentic_scorecard")
        self.assertEqual(sample["parentId"], "src/python")


if __name__ == "__main__":
    unittest.main()
