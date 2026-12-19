"""Unit tests for dynamic model routing,/ HTTP API & PR gate, sync planner & self-repo cleanup."""

from __future__ import annotations

import json
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

from agentic_scorecard import (
    build_feedback_sync_plan,
    create_scoring_api_server,
    evaluate_components_and_anomalies,
    evaluate_pr_non_regression_gate,
    get_repo_root,
    select_dynamic_model_route,
)


def _sample_dossier(repo_name: str, score: float, crit_score: float, experimental_dip: bool = False, schema_ver: str = "1.3.0", fp: str = "fp-v1") -> dict:
    crit = {"id": "c-core", "score": crit_score}
    disc = {"id": "engineering-design", "score": score, "domains": [{"id": "d1", "categories": [{"id": "k1", "criteria": [crit]}]}]}
    comps = [{"id": "exp-lab", "path": "exp", "maturity": "experimental", "allowScoreDip": True, "score": 4.5, "tags": ["experimental"]}] if experimental_dip else []
    return {
        "repoName": repo_name,
        "targetRepo": f"/tmp/{repo_name}",
        "versionMetadata": {"schemaVersion": schema_ver, "rubricVersion": "2.0.0", "rubricFingerprint": fp},
        "comprehensiveReport": {
            "summary": {"finalScore": score, "projectedFutureScore": round(score + 0.12, 2), "gatekeepersPassed": True, "failedGatekeepers": [], "gateAction": "PASS"},
            "disciplines": [disc],
        },
        "componentAudit": {"components": comps, "intentionalDipComponents": comps},
        "improvementItems": [{"itemId": "IMP-01", "priority": "P1", "area": "engineering-design", "title": "Extract helper", "rationale": "Cohesion", "recommendedAction": "Split module", "playbook": {"steps": ["Create helper", "Run tests"]}}],
        "configAndIntegrationSuggestions": {"suggestedConfig": {"projectName": repo_name, "minimumPassScore": 6.5}},
    }


class TestServiceApiPrGateRoutingAndSync(unittest.TestCase):
    def test_01_bl83_factor_aware_dynamic_routing(self) -> None:
        models = [
            {"name": "qwen2.5-coder:3b", "family": "qwen2", "sizeGB": 2.0, "paramBillions": 3.0},
            {"name": "qwen2.5-coder:14b", "family": "qwen2", "sizeGB": 9.0, "paramBillions": 14.0},
            {"name": "gemma4:latest", "family": "gemma4", "sizeGB": 9.6, "paramBillions": 12.0},
            {"name": "deepseek-r1:8b", "family": "deepseek2", "sizeGB": 5.2, "paramBillions": 8.0},
        ]
        tight = select_dynamic_model_route(models, discipline="engineering-design", total_lines=2500, host_vram_gb=8.0)
        self.assertEqual(tight["vramFitCount"], 2)
        self.assertEqual(tight["primaryChair"], "qwen2.5-coder:3b")
        self.assertTrue(tight["crossFamilyVerified"])
        self.assertEqual(tight["adversarialProsecutor"], "deepseek-r1:8b")

        sec = select_dynamic_model_route(models, discipline="security", total_lines=60000, host_vram_gb=24.0)
        self.assertEqual(sec["primaryChair"], "gemma4:latest")
        self.assertTrue(sec["crossFamilyVerified"])

    def test_02_bl84_and_bl87_http_api_and_pr_gate_verdicts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "service.db"
            httpd = create_scoring_api_server(db_path, host="127.0.0.1", port=0)
            port = httpd.server_address[1]
            th = threading.Thread(target=httpd.serve_forever, daemon=True)
            th.start()
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/health", timeout=5) as r:
                    self.assertEqual(r.status, 200)
                    self.assertEqual(json.loads(r.read().decode("utf-8"))["schemaVersion"], 2)

                d_base = _sample_dossier("demo-app", 7.40, 7.40, experimental_dip=False)
                d_base["componentAudit"]["components"] = [{"id": "src", "path": "src", "maturity": "production", "score": 7.8, "allowScoreDip": False, "tags": ["core-engine"]}]
                req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/runs", data=json.dumps({"dossier": d_base}).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(req, timeout=5) as r:
                    self.assertEqual(r.status, 201)

                with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/repos", timeout=5) as r:
                    repos = json.loads(r.read().decode("utf-8"))["repositories"]
                    self.assertEqual(len(repos), 1)
                    self.assertEqual(repos[0]["repoName"], "demo-app")

                with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/repos/demo-app/components", timeout=5) as r:
                    comps = json.loads(r.read().decode("utf-8"))["components"]
                    self.assertEqual(comps[0]["componentId"], "src")

                # Regression blocked
                d_reg = _sample_dossier("demo-app", 7.00, 7.00)
                gate_req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/pr-gate", data=json.dumps({"dossier": d_reg}).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(gate_req, timeout=5) as r:
                    res = json.loads(r.read().decode("utf-8"))
                    self.assertEqual(res["verdict"], "BLOCK")
                    self.assertEqual(res["exitCode"], 1)

                # Intentional new feature dip tolerated cleanly as PASS_WITH_ADVISORY
                d_dip = _sample_dossier("demo-app", 7.00, 7.00, experimental_dip=True)
                adv = evaluate_pr_non_regression_gate(d_dip, db_path=db_path)
                self.assertEqual(adv["verdict"], "PASS_WITH_ADVISORY")
                self.assertEqual(adv["exitCode"], 0)
            finally:
                httpd.shutdown()
                httpd.server_close()

    def test_03_bl94_sync_plan_and_self_repo_clean_components(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dossier = _sample_dossier("sync-demo", 7.1, 7.1)
            plan = build_feedback_sync_plan(root, dossier=dossier)
            self.assertEqual(plan["mode"], "DRY_RUN_HUMAN_APPROVAL_REQUIRED")
            self.assertEqual(plan["issuesCount"], 1)
            self.assertTrue(Path(plan["filesWritten"]["suggestedConfig"]).is_file())
            self.assertTrue(Path(plan["filesWritten"]["issuesDraftJson"]).is_file())
            self.assertTrue(Path(plan["filesWritten"]["syncPlanMarkdown"]).is_file())

        self_audit = evaluate_components_and_anomalies(get_repo_root())
        rep_anoms = [a for a in self_audit["anomalies"] if a["componentId"] == "reports" and a["code"] == "OVERSIZED_COMPONENT_FILE"]
        self.assertEqual(rep_anoms, [])
        ids = {c["id"]: c for c in self_audit["components"]}
        self.assertTrue(ids["src/python/agentic_scorecard"]["categorized"])
        self.assertEqual(ids["src/python/agentic_scorecard"]["maturity"], "production")


if __name__ == "__main__":
    unittest.main()
