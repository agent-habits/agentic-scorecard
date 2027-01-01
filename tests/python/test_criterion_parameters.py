"""Unit tests for explainable & configurable criterion parameters across catalog, governance & probes."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from agentic_scorecard.criterion_params import (
    explain_scoring_defaults,
    infer_criterion_parameters,
    normalize_param_overrides,
    resolve_effective_parameters,
)
from agentic_scorecard.criterion_policy_view import build_policy_criterion_detail_v1
from agentic_scorecard.governance_store import GovernancePolicyStore, apply_runtime_policy_overlay
from agentic_scorecard.probes import run_all_probes
from agentic_scorecard.repo_config import load_repo_config
from agentic_scorecard.rubric_store import RubricStore

ROOT_DIR = Path(__file__).resolve().parents[2]


class TestCriterionParameters(unittest.TestCase):
    def test_catalog_parameters_and_universal_scoring_rationale(self) -> None:
        store = RubricStore(ROOT_DIR)
        full = store.load_tier_pack("full-catalog", use_disk_cache=False)
        crits = [
            cr for d in full["disciplines"] for dm in d["domains"] for cat in dm["categories"] for cr in cat["criteria"]
        ]
        by_id = {cr["id"]: cr for cr in crits}

        srp = by_id["eng.solid.srp.file-cohesion"]
        keys = [p["key"] for p in srp["parameters"]]
        self.assertEqual(keys, ["idealFileLines", "hardCeilingLines", "maxCyclomaticComplexity"])
        ideal = srp["parameters"][0]
        self.assertEqual(ideal["default"], 500)
        self.assertIn("320–350", ideal["rationale"])

        # Every single one of the 179 criteria gets plain-English scoringRationale
        self.assertGreaterEqual(len(crits), 179)
        for cr in crits:
            rat = cr.get("scoringRationale") or explain_scoring_defaults(cr)
            self.assertTrue(rat.get("minRequiredScore"))
            self.assertTrue(rat.get("weight"))

        # Check multi-signal & prefix-inferred params
        self.assertEqual(len(infer_criterion_parameters({"id": "eng.solid.minimal-footprint-and-parsimony"})), 4)
        self.assertEqual(len(infer_criterion_parameters({"id": "ai.gov.blind-replay-and-atomic-change-clarity"})), 3)
        self.assertTrue(infer_criterion_parameters({"id": "eng.perf.bundle-size"}))

    def test_org_group_repo_cascade_and_clamping(self) -> None:
        # Clamping checks
        clamped = normalize_param_overrides({"idealFileLines": 99999, "hardCeilingLines": 50}, "eng.solid.srp.file-cohesion")
        self.assertEqual(clamped["idealFileLines"], 2500)
        self.assertEqual(clamped["hardCeilingLines"], 300)

        gov = GovernancePolicyStore(state_path=None)
        gov.update_org({"criterionOverrides": {"eng.solid.srp.file-cohesion": {"parameters": {"idealFileLines": 650, "hardCeilingLines": 1200}}}})
        gov.upsert_group({"id": "ui", "name": "UI Apps", "repos": ["web-app"], "criterionOverrides": {"eng.solid.srp.file-cohesion": {"parameters": {"idealFileLines": 750}}}})
        gov.update_repo_policy("web-app", {"criterionOverrides": {"eng.solid.srp.file-cohesion": {"parameters": {"maxCyclomaticComplexity": 25}}}})

        eff = gov.resolve_effective_policy("web-app")
        p_ov = eff["criterionOverrides"]["eng.solid.srp.file-cohesion"]["parameters"]
        self.assertEqual(p_ov["idealFileLines"], 750)  # group overrides org
        self.assertEqual(p_ov["hardCeilingLines"], 1200)  # inherited from org
        self.assertEqual(p_ov["maxCyclomaticComplexity"], 25)  # repo override

        # Overlay syncs into cfg["criterionParameters"] and standards
        cfg = apply_runtime_policy_overlay({"sourceDirs": [], "ignoreDirs": [], "excludePaths": [], "standards": {}}, eff)
        self.assertEqual(cfg["standards"]["idealFileLines"], 750)
        self.assertEqual(cfg["standards"]["hardCeilingLines"], 1200)
        self.assertEqual(cfg["criterionParameters"]["eng.solid.srp.file-cohesion"]["maxCyclomaticComplexity"], 25)

        resolved = resolve_effective_parameters(
            {"id": "eng.solid.srp.file-cohesion"},
            {"parameters": {"idealFileLines": 650}},
            [("ui", {"parameters": {"idealFileLines": 750}})],
            {"parameters": {"maxCyclomaticComplexity": 25}},
        )
        by_k = {r["key"]: r for r in resolved}
        self.assertEqual(by_k["idealFileLines"]["source"], "group:ui")
        self.assertEqual(by_k["hardCeilingLines"]["source"], "default")
        self.assertEqual(by_k["maxCyclomaticComplexity"]["source"], "repo")

        # API builder includes parameters & scoringRationale
        detail = build_policy_criterion_detail_v1("eng.solid.srp.file-cohesion", [], gov, None)
        self.assertIsNotNone(detail)
        self.assertEqual(len(detail["policyConfig"]["parameters"]), 3)
        self.assertIn("minRequiredScore", detail["policyConfig"]["scoringRationale"])

    def test_srp_probe_honors_runtime_parameter_overrides(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "src"
            src.mkdir()
            # 550-line file exceeds default ideal (500) but passes relaxed ideal (800)
            (src / "big_module.py").write_text("\n".join(f"x_{i} = {i}" for i in range(550)) + "\n", encoding="utf-8")

            base_cfg = load_repo_config(root)
            base_cfg["sourceDirs"] = ["src"]
            res_default = run_all_probes(root, cfg_override=base_cfg)["eng.solid.srp.file-cohesion"]

            relaxed_cfg = {
                **base_cfg,
                "criterionParameters": {"eng.solid.srp.file-cohesion": {"idealFileLines": 800, "hardCeilingLines": 1200}},
            }
            res_relaxed = run_all_probes(root, cfg_override=relaxed_cfg)["eng.solid.srp.file-cohesion"]
            self.assertGreaterEqual(res_relaxed["score"], res_default["score"])
            self.assertIn("ideal <= 800", res_relaxed["evidence"][1])
            self.assertIn("ceiling <= 1200", res_relaxed["evidence"][1])


if __name__ == "__main__":
    unittest.main()
