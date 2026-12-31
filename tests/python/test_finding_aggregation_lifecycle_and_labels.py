"""Unit tests for finding content-hash move tracking, lifecycle persistence, labels & collector aggregation."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "python"))

from agentic_scorecard.action_taxonomy import ACTION_AREAS, ACTION_SUB_SPACES, classify_action_space
from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.finding_aggregator import CollectorStateStore, aggregate_findings_into_collectors
from agentic_scorecard.finding_lifecycle import update_finding_labels
from agentic_scorecard.finding_state import apply_finding_triage, load_finding_states
from agentic_scorecard.findings import normalize_repo_findings
from agentic_scorecard.scan_manager import PortalScanManager, WorkspaceRegistry


def _make_dossier(repo_name: str, *, lint_path: str = "src/old/a.py", include_lint: bool = True, ci_score: float = 4.2, test_score: float = 4.5, include_extra_crit: bool = True) -> dict:
    criteria = [
        {"id": "eng.ci.pipeline-gates", "title": "CI Pipeline Gates", "score": ci_score, "isGatekeeper": True, "evidence": ["No CI workflow"], "detractors": ["Missing .github/workflows/ci.yml"], "nextSteps": [{"action": "Add CI workflow"}]},
        {"id": "qual.testing.unit-suite", "title": "Unit Test Suite", "score": test_score, "evidence": ["Few unit tests"], "detractors": ["Low coverage"], "nextSteps": [{"action": "Add unit tests"}]},
    ]
    if include_extra_crit:
        criteria.append({"id": "qual.testing.e2e-and-integration-coverage", "title": "E2E Test Suite", "score": 5.0, "evidence": ["No E2E tests"], "detractors": ["Missing E2E"], "nextSteps": [{"action": "Add E2E tests"}]})
    lint = {"violations": {"lineViolations": [{"file": lint_path, "line": 42, "message": "File exceeds 320 lines"}]}} if include_lint else {"violations": {}}
    return {
        "repoName": repo_name,
        "comprehensiveReport": {
            "summary": {"finalScore": 5.1, "failedGatekeepers": ["eng.ci.pipeline-gates"] if ci_score < 6.5 else []},
            "disciplines": [
                {"id": "engineering-design", "title": "Engineering Design", "weight": 2.0, "score": 5.2, "domains": [
                    {"id": "eng.ci", "title": "CI & Gates", "categories": [{"id": "eng.ci.cat", "criteria": [criteria[0]]}]},
                ]},
                {"id": "quality", "title": "Quality & Testing", "weight": 1.8, "score": 4.8, "domains": [
                    {"id": "qual.testing", "title": "Testing", "categories": [{"id": "qual.testing.cat", "criteria": criteria[1:]}]},
                ]},
            ],
        },
        "componentAudit": {"componentCount": 1, "components": [{"id": "src", "path": "src"}]},
        "structuralLint": lint,
    }


class TestFindingAggregationLifecycleAndLabels(unittest.TestCase):
    def test_move_tracking_preserves_canonical_id_status_and_labels(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "alpha"
            (repo / ".repo-scoring").mkdir(parents=True)
            d1 = _make_dossier("alpha", lint_path="src/old/a.py")
            f1 = normalize_repo_findings("alpha", d1, repo_root=repo, persist_lifecycle=True)
            lint1 = next(f for f in f1 if f["type"] == "structural_lint")
            orig_id = lint1["id"]
            self.assertTrue(lint1["contentHash"].startswith("fh-"))
            update_finding_labels(repo, orig_id, add=["Q1-Focus", "Refactor!"], snapshot=lint1)
            apply_finding_triage(repo, orig_id, "accept_risk", reason="Scheduled refactor", snapshot=lint1)

            # Move file from src/old/a.py -> src/core/a.py and shift line
            d2 = _make_dossier("alpha", lint_path="src/core/a.py")
            f2 = normalize_repo_findings("alpha", d2, repo_root=repo, persist_lifecycle=True)
            lints2 = [f for f in f2 if f["type"] == "structural_lint"]
            self.assertEqual(len(lints2), 1)
            lint2 = lints2[0]
            self.assertEqual(lint2["id"], orig_id)
            self.assertEqual(lint2["status"], "accepted_risk")
            self.assertEqual(lint2["labels"], ["q1-focus", "refactor"])
            self.assertEqual(lint2["movedFromPath"], "src/old/a.py")
            self.assertIn("src/old/a.py", lint2["previousPaths"])

    def test_resolved_findings_persist_and_reopen_on_reoccurrence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "alpha"
            (repo / ".repo-scoring").mkdir(parents=True)
            d1 = _make_dossier("alpha", include_lint=True)
            f1 = normalize_repo_findings("alpha", d1, repo_root=repo, persist_lifecycle=True)
            lint1 = next(f for f in f1 if f["type"] == "structural_lint")
            lint_id = lint1["id"]

            # Scan 2: violation is fixed!
            d2 = _make_dossier("alpha", include_lint=False)
            active2 = normalize_repo_findings("alpha", d2, repo_root=repo, include_resolved=False, persist_lifecycle=True)
            self.assertFalse(any(f["id"] == lint_id for f in active2))
            with_res = normalize_repo_findings("alpha", d2, repo_root=repo, include_resolved=True, persist_lifecycle=False)
            hit = next(f for f in with_res if f["id"] == lint_id)
            self.assertEqual(hit["status"], "resolved")
            self.assertIsNotNone(hit["resolvedAt"])

            # Scan 3: violation returns -> automatically reopened!
            d3 = _make_dossier("alpha", include_lint=True)
            f3 = normalize_repo_findings("alpha", d3, repo_root=repo, persist_lifecycle=True)
            lint3 = next(f for f in f3 if f["id"] == lint_id)
            self.assertEqual(lint3["status"], "open")
            saved = load_finding_states(repo)["states"][lint_id]
            self.assertEqual(saved["reopenedCount"], 1)

    def test_collectors_by_rule_and_by_action_and_bulk_actions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            ra, rb = base / "alpha", base / "beta"
            (ra / ".repo-scoring").mkdir(parents=True)
            (rb / ".repo-scoring").mkdir(parents=True)
            da, db = _make_dossier("alpha"), _make_dossier("beta")
            fa = normalize_repo_findings("alpha", da, repo_root=ra, persist_lifecycle=True)
            fb = normalize_repo_findings("beta", db, repo_root=rb, persist_lifecycle=True)
            combined = fa + fb

            by_rule = aggregate_findings_into_collectors(combined, mode="by_rule", scope="org", hide_trivial=False)
            ci_col = next(c for c in by_rule["items"] if c["criterionId"] == "eng.ci.pipeline-gates" or "eng.ci.pipeline-gates" in c["criteriaIds"])
            self.assertTrue(ci_col["collectorId"].startswith("col-rule-"))
            self.assertEqual(ci_col["repoCount"], 2)
            self.assertGreaterEqual(ci_col["memberCount"], 2)
            self.assertTrue(all(mid.startswith("fnd-") for mid in ci_col["findingIds"]))

            by_action = aggregate_findings_into_collectors(combined, mode="by_action", scope="org", hide_trivial=False)
            unit_col = next(c for c in by_action["items"] if c["actionSubId"] == "action:testing/unit-and-boundary-tests")
            self.assertTrue(unit_col["collectorId"].startswith("col-act-"))
            self.assertEqual(unit_col["actionGroupId"], "action:testing")
            self.assertGreaterEqual(unit_col["memberCount"], 2)

            by_area = aggregate_findings_into_collectors(combined, mode="by_action_area", scope="org", hide_trivial=False)
            test_area = next(c for c in by_area["items"] if c["actionGroupId"] == "action:testing")
            self.assertTrue(test_area["collectorId"].startswith("col-area-"))
            self.assertGreaterEqual(test_area["criteriaCount"], 2)
            self.assertGreaterEqual(test_area["subActionCount"], 2)
            self.assertEqual(
                {sa["id"] for sa in test_area["subActions"]},
                {"action:testing/unit-and-boundary-tests", "action:testing/e2e-and-integration-tests"},
            )
            max_single = max(m["estimatedGain"] for m in test_area["members"])
            self.assertGreater(test_area["combinedEstimatedGain"], max_single)
            self.assertIn("criteria", test_area["leverageNote"])

            # API router integration: hard link for resolved finding, labels CRUD, collector action
            reg = WorkspaceRegistry([ra, rb])
            dossiers = {ra.resolve(): da, rb.resolve(): db}
            def _load(paths):
                return [{"root": Path(p), "reportsDir": Path(p) / ".repo-scoring" / "reports", "dossier": dossiers[Path(p).resolve()]} for p in paths]
            router = ApiV1Router(reg, PortalScanManager(reg, None), _load, state_store=None)

            # Label CRUD + label filter + sort
            sample_id = fa[0]["id"]
            code, _, raw = router.handle_put(f"/api/v1/findings/{sample_id}/labels", {"add": ["Sprint-7"]})
            self.assertEqual(code, 200)
            self.assertEqual(json.loads(raw)["labels"], ["sprint-7"])
            code, _, raw = router.handle_get("/api/v1/findings", {"label": ["sprint-7"], "sort": ["label"]})
            self.assertEqual(code, 200)
            self.assertEqual(json.loads(raw)["total"], 1)

            # Hide and not_applicable triage actions
            code, _, _ = router.handle_post(f"/api/v1/findings/{sample_id}/actions", {"action": "hide"})
            self.assertEqual(code, 200)
            code, _, raw = router.handle_get(f"/api/v1/findings/{sample_id}", {})
            self.assertEqual(code, 200)
            self.assertEqual(json.loads(raw)["status"], "hidden")
            code, _, _ = router.handle_post(f"/api/v1/findings/{sample_id}/actions", {"action": "reopen"})
            self.assertEqual(code, 200)
            code, _, _ = router.handle_post(f"/api/v1/findings/{sample_id}/actions", {"action": "not_applicable", "reason": "Internal CLI only"})
            self.assertEqual(code, 200)
            code, _, raw = router.handle_get(f"/api/v1/findings/{sample_id}", {})
            self.assertEqual(json.loads(raw)["appliesToScope"], "not_applicable")

            # Collector GET & bulk action
            code, _, raw = router.handle_get("/api/v1/findings/collectors", {"mode": ["by_action"], "hideTrivial": ["0"]})
            self.assertEqual(code, 200)
            cols_payload = json.loads(raw)
            target_col = cols_payload["items"][0]
            code, _, raw = router.handle_post(
                f"/api/v1/findings/collectors/{target_col['collectorId']}/actions",
                {"addLabels": ["wave-1"], "applyToMembers": True, "memberIds": target_col["findingIds"]},
            )
            self.assertEqual(code, 200)
            self.assertEqual(json.loads(raw)["membersUpdated"], len(target_col["findingIds"]))

            # Resolve lint finding via re-scan -> hard link MUST remain 200!
            lint_id = next(f["id"] for f in fa if f["type"] == "structural_lint")
            dossiers[ra.resolve()] = _make_dossier("alpha", include_lint=False)
            code, _, raw = router.handle_get(f"/api/v1/findings/{lint_id}", {})
            self.assertEqual(code, 200)
            self.assertEqual(json.loads(raw)["status"], "resolved")
            code, _, raw = router.handle_get("/api/v1/findings", {"includeResolved": ["1"], "status": ["resolved"]})
            self.assertEqual(code, 200)
            self.assertTrue(any(f["id"] == lint_id for f in json.loads(raw)["items"]))

            # Cascading 2-level action filter via API v1
            code, _, raw = router.handle_get("/api/v1/findings/collectors", {"mode": ["by_action"], "actionGroup": ["action:testing"], "hideTrivial": ["0"]})
            self.assertEqual(code, 200)
            sub_res = json.loads(raw)
            self.assertEqual(sub_res["total"], 2)
            self.assertIn("action:testing/unit-and-boundary-tests", sub_res["facets"]["actionSub"])
            self.assertEqual(sub_res["facets"]["actionSubParents"]["action:testing/unit-and-boundary-tests"], "action:testing")
            code, _, raw = router.handle_get("/api/v1/findings/collectors", {"mode": ["by_action"], "actionGroup": ["action:testing"], "actionSub": ["action:testing/e2e-and-integration-tests"], "hideTrivial": ["0"]})
            self.assertEqual(code, 200)
            self.assertEqual(json.loads(raw)["total"], 1)

    def test_two_level_action_taxonomy_avoids_substring_collisions(self) -> None:
        self.assertEqual(len(ACTION_AREAS), 10)
        self.assertEqual(len(ACTION_SUB_SPACES), 32)
        cases = [
            ({"type": "criterion_gap", "criterionId": "ux.a11y.wcag-semantics-and-contrast", "disciplineId": "user-experience"}, "action:ux-dx", "action:ux-dx/accessibility-and-keyboard"),
            ({"type": "criterion_gap", "criterionId": "art.aesth.typography-and-color-contrast", "disciplineId": "artistic-audiovisual"}, "action:ux-dx", "action:ux-dx/accessibility-and-keyboard"),
            ({"type": "criterion_gap", "criterionId": "eng.solid.srp.file-cohesion", "disciplineId": "engineering-design"}, "action:architecture", "action:architecture/split-oversized-modules"),
            ({"type": "criterion_gap", "criterionId": "eng.ddd.modularity-and-layering", "disciplineId": "engineering-design"}, "action:architecture", "action:architecture/decouple-interfaces-and-cycles"),
            ({"type": "criterion_gap", "criterionId": "ai.gov.blind-replay-and-atomic-change-clarity", "disciplineId": "ai-agent-development"}, "action:ci-delivery", "action:ci-delivery/blind-replay-and-atomic-prs"),
            ({"type": "criterion_gap", "criterionId": "ai.gov.developer-guardrails-and-review-process", "disciplineId": "ai-agent-development"}, "action:ai-guardrails", "action:ai-guardrails/agent-instructions-and-skills"),
            ({"type": "structural_lint", "ruleId": "lineViolations"}, "action:architecture", "action:architecture/split-oversized-modules"),
            ({"type": "structural_lint", "ruleId": "importCycles"}, "action:architecture", "action:architecture/decouple-interfaces-and-cycles"),
            ({"type": "component_anomaly", "ruleId": "orphanComponent"}, "action:components-ecosystem", "action:components-ecosystem/component-config-triage"),
        ]
        for finding, exp_area, exp_sub in cases:
            got = classify_action_space(finding)
            self.assertEqual(got["actionGroupId"], exp_area, finding)
            self.assertEqual(got["actionSubId"], exp_sub, finding)


if __name__ == "__main__":
    unittest.main()
