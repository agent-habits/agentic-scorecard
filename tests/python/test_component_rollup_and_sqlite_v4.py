"""Unit & Fuzz Tests for Scoped Component Rollup, Ancestor Findings JQL & SQLite v4."""
from __future__ import annotations

import io
import json
import random
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.cli import main as cli_main
from agentic_scorecard.component_rollup import (
    compute_hierarchical_rollup,
    evaluate_hierarchical_components,
)
from agentic_scorecard.findings_query import enrich_repo_findings, query_findings_extended, query_findings_from_qs
from agentic_scorecard.governance_store import GovernancePolicyStore
from agentic_scorecard.scan_manager import PortalScanManager, WorkspaceRegistry
from agentic_scorecard.score_store import SQLiteScoreStore


def _make_mono(root: Path) -> None:
    for rel in ("services/billing/api", "services/billing/exp", "services/auth", "docs"):
        (root / rel).mkdir(parents=True, exist_ok=True)
    (root / "services/billing/api/app.py").write_text("def charge():\n    return 200\n", encoding="utf-8")
    (root / "services/billing/exp/spike.py").write_text("def broken(:\n", encoding="utf-8")
    (root / "services/auth/login.py").write_text("def login():\n    return True\n", encoding="utf-8")
    (root / "docs/README.md").write_text("# Docs\n", encoding="utf-8")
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
            "          - id: billing-exp",
            "            path: exp",
            "            maturity: experimental",
            "      - id: auth",
            "        path: auth",
            "        weight: 1.0",
            "  - id: docs",
            "    path: docs",
            "    weight: 0.5",
        ]) + "\n",
        encoding="utf-8",
    )


class TestComponentRollupAndSqliteV4(unittest.TestCase):
    def test_bottom_up_rollup_isolation_and_30_70_composite(self) -> None:
        tree_data = {
            "byId": {
                "services": {"id": "services", "path": "services", "parentId": None, "ancestors": [], "depth": 0, "childrenIds": ["billing", "auth"], "weight": 1.0, "maturity": "production", "allowScoreDip": False, "rollupMode": "weighted"},
                "billing": {"id": "billing", "path": "services/billing", "parentId": "services", "ancestors": ["services"], "depth": 1, "childrenIds": ["billing-api", "billing-exp"], "weight": 2.0, "maturity": "production", "allowScoreDip": False, "rollupMode": "weighted"},
                "billing-api": {"id": "billing-api", "path": "services/billing/api", "parentId": "billing", "ancestors": ["services", "billing"], "depth": 2, "childrenIds": [], "weight": 1.0, "maturity": "production", "allowScoreDip": False, "rollupMode": "weighted"},
                "billing-exp": {"id": "billing-exp", "path": "services/billing/exp", "parentId": "billing", "ancestors": ["services", "billing"], "depth": 2, "childrenIds": [], "weight": 1.0, "maturity": "experimental", "allowScoreDip": True, "rollupMode": "isolated"},
                "auth": {"id": "auth", "path": "services/auth", "parentId": "services", "ancestors": ["services"], "depth": 1, "childrenIds": [], "weight": 1.0, "maturity": "production", "allowScoreDip": False, "rollupMode": "weighted"},
            },
            "nodes": [],
        }
        tree_data["nodes"] = list(tree_data["byId"].values())
        scores = {
            "services": {"ownScore": None},
            "billing": {"ownScore": None},
            "billing-api": {"ownScore": 8.0},
            "billing-exp": {"ownScore": 2.0},
            "auth": {"ownScore": 5.0},
        }
        res = compute_hierarchical_rollup(tree_data, scores, repo_wide_score=9.0)
        by_id = {c["id"]: c for c in res["components"]}
        # Experimental billing-exp (2.0) must NOT drag down billing (stays 8.0)
        self.assertEqual(by_id["billing"]["effectiveScore"], 8.0)
        self.assertEqual(by_id["billing"]["isolatedChildren"], ["billing-exp"])
        self.assertEqual(len(res["isolatedDips"]), 1)
        # services = (8.0*2.0 + 5.0*1.0) / 3.0 = 7.0
        self.assertEqual(by_id["services"]["effectiveScore"], 7.0)
        # composite = 0.30*9.0 + 0.70*7.0 = 2.7 + 4.9 = 7.6
        self.assertEqual(res["componentRollupScore"], 7.0)
        self.assertEqual(res["compositeScore"], 7.6)

    def test_seeded_fuzz_rollup_invariants(self) -> None:
        rng = random.Random(42)
        for _ in range(100):
            w_good, w_exp = rng.uniform(0.5, 4.0), rng.uniform(0.5, 4.0)
            s_good, s_exp = round(rng.uniform(5.0, 9.5), 2), round(rng.uniform(1.0, 4.0), 2)
            nodes = [
                {"id": "p", "path": "p", "parentId": None, "ancestors": [], "depth": 0, "childrenIds": ["g", "e"], "weight": 1.0, "maturity": "production", "allowScoreDip": False, "rollupMode": "weighted"},
                {"id": "g", "path": "p/g", "parentId": "p", "ancestors": ["p"], "depth": 1, "childrenIds": [], "weight": w_good, "maturity": "production", "allowScoreDip": False, "rollupMode": "weighted"},
                {"id": "e", "path": "p/e", "parentId": "p", "ancestors": ["p"], "depth": 1, "childrenIds": [], "weight": w_exp, "maturity": "experimental", "allowScoreDip": True, "rollupMode": "isolated"},
            ]
            td = {"byId": {n["id"]: n for n in nodes}, "nodes": nodes}
            res = compute_hierarchical_rollup(td, {"p": {"ownScore": None}, "g": {"ownScore": s_good}, "e": {"ownScore": s_exp}}, repo_wide_score=7.0)
            by_id = {c["id"]: c for c in res["components"]}
            self.assertEqual(by_id["p"]["effectiveScore"], s_good)
            self.assertTrue(1.0 <= res["compositeScore"] <= 10.0)

    def test_ancestor_findings_jql_and_include_descendants(self) -> None:
        dossier = {
            "componentAudit": {
                "components": [
                    {"id": "services", "path": "services", "ancestors": []},
                    {"id": "billing", "path": "services/billing", "ancestors": ["services"]},
                    {"id": "billing-api", "path": "services/billing/api", "ancestors": ["services", "billing"]},
                    {"id": "auth", "path": "services/auth", "ancestors": ["services"]},
                ]
            },
            "comprehensiveReport": {"disciplines": []},
        }
        raw = [
            {"id": "f1", "repo": "mono", "type": "structural_lint", "severity": "medium", "status": "open", "ruleId": "r1", "title": "API issue", "path": "services/billing/api/app.py", "score": 5.0, "targetScore": 7.0, "estimatedGain": 0.2},
            {"id": "f2", "repo": "mono", "type": "structural_lint", "severity": "low", "status": "open", "ruleId": "r2", "title": "Billing issue", "path": "services/billing/shared.py", "score": 6.0, "targetScore": 7.0, "estimatedGain": 0.1},
            {"id": "f3", "repo": "mono", "type": "structural_lint", "severity": "low", "status": "open", "ruleId": "r3", "title": "Auth issue", "path": "services/auth/login.py", "score": 6.0, "targetScore": 7.0, "estimatedGain": 0.1},
        ]
        enriched = enrich_repo_findings(raw, dossier)
        by_id = {f["id"]: f for f in enriched}
        self.assertEqual(by_id["f1"]["componentId"], "billing-api")
        self.assertEqual(by_id["f1"]["componentAncestors"], ["services", "billing"])

        direct = query_findings_extended(enriched, component="billing", include_descendants=False)
        self.assertEqual([x["id"] for x in direct["items"]], ["f2"])
        sub = query_findings_from_qs(enriched, {"component": ["billing"], "includeDescendants": ["1"]})
        self.assertEqual(sorted(x["id"] for x in sub["items"]), ["f1", "f2"])
        fql = query_findings_extended(enriched, fql='component = "services/billing/*"')
        self.assertEqual(sorted(x["id"] for x in fql["items"]), ["f1", "f2"])

    def test_sqlite_v3_to_v4_migration_and_cli_api(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "mono"
            _make_mono(root)
            db_path = root / ".repo-scoring/scores.db"
            db_path.parent.mkdir(parents=True, exist_ok=True)
            # Create legacy v3 component_scores table (missing v4 hierarchy columns)
            conn = sqlite3.connect(str(db_path))
            conn.executescript(
                """
                CREATE TABLE runs (run_id TEXT PRIMARY KEY, repo_name TEXT NOT NULL, repo_path TEXT NOT NULL, branch TEXT, commit_sha TEXT, profile TEXT, scan_strategy TEXT, status TEXT, rubric_fingerprint TEXT, static_score REAL, live_score REAL, hybrid_score REAL, tier TEXT, verdict TEXT, files_scanned INTEGER DEFAULT 0, chunks_scanned INTEGER DEFAULT 0, created_at TEXT NOT NULL, completed_at TEXT, summary_json TEXT);
                CREATE TABLE component_scores (run_id TEXT NOT NULL, component_id TEXT NOT NULL, path TEXT NOT NULL, maturity TEXT NOT NULL, score REAL NOT NULL, allow_score_dip INTEGER DEFAULT 0, tags_json TEXT, PRIMARY KEY (run_id, component_id));
                CREATE TABLE schema_migrations (version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL, note TEXT);
                """
            )
            conn.close()

            store = SQLiteScoreStore(db_path=db_path)
            h_res = evaluate_hierarchical_components(root)
            run_id = store.save_full_run(root, {
                "comprehensiveReport": {"summary": {"finalScore": h_res["compositeScore"], "profile": "comprehensive"}, "disciplines": []},
                "componentAudit": {"components": h_res["components"]},
            })
            self.assertTrue(run_id.startswith("run-"))
            hist = store.get_component_history("billing-api")
            self.assertEqual(len(hist), 1)
            self.assertEqual(hist[0]["parentId"], "billing")
            self.assertEqual(hist[0]["depth"], 2)

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cli_main(["--target", str(root), "--rollup-report"])
            self.assertEqual(rc, 0)
            self.assertIn("compositeScore", json.loads(buf.getvalue()))

            reg = WorkspaceRegistry([root])
            mgr = PortalScanManager(reg)
            gov = GovernancePolicyStore(Path(tmp) / "gov.json")
            router = ApiV1Router(reg, mgr, lambda paths: [{"slug": "mono", "root": root, "dossier": {"componentAudit": {"components": h_res["components"]}}}], governance_store=gov)
            c, _, raw = router.handle_get("/api/v1/repos/mono/components/billing", {})
            self.assertEqual(c, 200)
            self.assertIn("effectiveScore", json.loads(raw))
            c2, _, raw2 = router.handle_get("/api/v1/repos/mono/components/billing-api/history", {})
            self.assertEqual(c2, 200)
            self.assertEqual(len(json.loads(raw2)["history"]), 1)


if __name__ == "__main__":
    unittest.main()
