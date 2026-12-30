"""Tests for hierarchical finding enrichment, cascading facets, effort/value/delta filtering, and API v1."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

_SRC_PY = str(Path(__file__).resolve().parents[2] / "src" / "python")
if _SRC_PY not in sys.path:
    sys.path.insert(0, _SRC_PY)

from agentic_scorecard.findings import normalize_repo_findings
from agentic_scorecard.findings_query import query_findings_extended, query_findings_from_qs


def _sample_dossier() -> dict:
    return {
        "repoName": "demo",
        "componentAudit": {
            "components": [
                {"id": "agent", "path": "agent"},
                {"id": "agent-core", "path": "agent/core"},
                {"id": "scripts", "path": "scripts"},
            ],
            "anomalies": [{"code": "NO_TESTS", "path": "agent/core", "severity": "medium", "message": "Missing tests in agent/core"}],
        },
        "structuralLint": {
            "violations": {
                "lineViolations": [{"file": "scripts/analyze.py", "line": 420, "message": "File too large"}],
                "markdownLintViolations": [{"file": "docs/README.md", "line": 1, "message": "CRLF ending"}],
            }
        },
        "comprehensiveReport": {
            "summary": {"failedGatekeepers": ["eng.solid.srp.file-cohesion (SRP): scored 3.2 < 6.4"]},
            "disciplines": [
                {
                    "id": "engineering-design", "title": "Engineering (`demo`)", "weight": 1.2,
                    "domains": [
                        {
                            "id": "eng.solid", "title": "SOLID Architecture",
                            "categories": [
                                {
                                    "id": "cat.srp",
                                    "criteria": [
                                        {"id": "eng.solid.srp.file-cohesion", "title": "File cohesion", "score": 3.2, "isGatekeeper": True, "evidence": ["See agent/core/runner.py"]},
                                        {"id": "eng.solid.dip", "title": "Dependency inversion", "score": 7.4, "evidence": ["agent/core/di.py"]},
                                    ],
                                }
                            ],
                        }
                    ],
                },
                {
                    "id": "quality", "title": "Quality", "weight": 1.0,
                    "domains": [
                        {
                            "id": "qual.testing", "title": "Testing",
                            "categories": [
                                {"id": "cat.t", "criteria": [{"id": "qual.tests.unit", "title": "Unit tests", "score": 5.8, "evidence": ["No tests"]}]}
                            ],
                        }
                    ],
                },
            ],
        },
    }


class TestFindingsHierarchicalFilters(unittest.TestCase):
    def setUp(self) -> None:
        self.findings = normalize_repo_findings("demo", _sample_dossier())

    def test_enriches_rubric_location_effort_value_and_roi(self) -> None:
        by_rule = {f["ruleId"]: f for f in self.findings}
        gk = next(f for f in self.findings if f["type"] == "required_check")
        self.assertEqual(gk["disciplineId"], "engineering-design")
        self.assertEqual(gk["disciplineTitle"], "Engineering (demo)")
        self.assertEqual(gk["domainId"], "eng.solid")
        self.assertEqual(gk["criterionId"], "eng.solid.srp.file-cohesion")
        self.assertEqual(gk["effortTier"], "rewrite")
        self.assertEqual(gk["effortLabel"], "Complete rewrite")

        dip = by_rule["eng.solid.dip"]
        self.assertEqual(dip["component"], "agent-core")
        self.assertEqual(dip["directory"], "agent/core")
        self.assertEqual(dip["file"], "agent/core/di.py")
        self.assertEqual(dip["effortTier"], "simple")
        self.assertEqual(dip["effort"], "S")
        self.assertGreater(dip["scoreDelta"], 0)
        self.assertGreater(dip["roiScore"], 0)

        lint_md = next(f for f in self.findings if f["file"] == "docs/README.md")
        self.assertEqual(lint_md["effortTier"], "simple")
        lint_py = next(f for f in self.findings if f["file"] == "scripts/analyze.py")
        self.assertEqual(lint_py["effortTier"], "moderate")
        self.assertEqual(lint_py["component"], "scripts")

    def test_cascading_repo_and_rubric_facets_and_filters(self) -> None:
        r_comp = query_findings_extended(self.findings, repo="demo", component="agent-core")
        self.assertIn("agent/core", r_comp["facets"]["directory"])
        self.assertNotIn("scripts", r_comp["facets"]["directory"])
        self.assertTrue(all(f["component"] == "agent-core" for f in r_comp["items"]))

        r_file = query_findings_extended(self.findings, repo="demo", component="agent-core", directory="agent/core", file="agent/core/di.py")
        self.assertEqual(r_file["total"], 1)
        self.assertEqual(r_file["items"][0]["ruleId"], "eng.solid.dip")

        r_disc = query_findings_extended(self.findings, discipline="engineering-design")
        self.assertEqual(set(r_disc["facets"]["domain"].keys()), {"eng.solid"})
        self.assertTrue(all(f["disciplineId"] == "engineering-design" for f in r_disc["items"]))

        r_dom = query_findings_extended(self.findings, discipline="engineering-design", domain="eng.solid", criterion="eng.solid.dip")
        self.assertEqual(r_dom["total"], 1)

    def test_effort_value_delta_and_roi_sorting_via_qs(self) -> None:
        res_simple = query_findings_from_qs(self.findings, {"effortTier": ["simple"], "sort": ["roi"]})
        self.assertGreaterEqual(res_simple["total"], 2)
        self.assertTrue(all(f["effortTier"] == "simple" for f in res_simple["items"]))
        rois = [f["roiScore"] for f in res_simple["items"]]
        self.assertEqual(rois, sorted(rois, reverse=True))

        res_delta = query_findings_from_qs(self.findings, {"minDelta": ["1.5"], "sort": ["delta"]})
        self.assertTrue(all(f["scoreDelta"] >= 1.5 for f in res_delta["items"]))
        self.assertIn("quickWinsCount", res_delta["summary"])
        self.assertIn("highValueCount", res_delta["summary"])
        self.assertIn("totalEstimatedGain", res_delta["summary"])

    def test_low_effort_high_reward_outranks_heavy_rewrite_in_roi_and_value(self) -> None:
        from agentic_scorecard.findings_query import enrich_repo_findings

        items = [
            {
                "id": "fnd-simple", "repo": "demo", "type": "criterion_gap", "ruleId": "eng.solid.dip",
                "severity": "medium", "status": "open", "score": 7.0, "targetScore": 8.5, "estimatedGain": 0.22,
                "priorityIndex": 5.0, "evidence": ["agent/core/di.py"],
            },
            {
                "id": "fnd-rewrite", "repo": "demo", "type": "required_check", "ruleId": "eng.solid.srp.file-cohesion",
                "severity": "critical", "status": "open", "score": 3.2, "targetScore": 8.2, "estimatedGain": 5.0,
                "priorityIndex": 9.0, "evidence": ["agent/core/runner.py"],
            },
        ]
        enriched = enrich_repo_findings(items, _sample_dossier())
        by_id = {f["id"]: f for f in enriched}
        self.assertEqual(by_id["fnd-simple"]["effortTier"], "simple")
        self.assertEqual(by_id["fnd-simple"]["valueBand"], "quick_win")
        self.assertEqual(by_id["fnd-simple"]["valueRationale"], "Low effort · high reward")
        self.assertEqual(by_id["fnd-rewrite"]["effortTier"], "rewrite")
        self.assertGreater(by_id["fnd-simple"]["roiScore"], by_id["fnd-rewrite"]["roiScore"])

        ranked = query_findings_extended(enriched, sort="roi")
        self.assertEqual(ranked["items"][0]["id"], "fnd-simple")
        self.assertEqual(ranked["summary"]["quickWinsCount"], 1)
        self.assertGreaterEqual(ranked["summary"]["highValueCount"], 1)

    def test_required_check_hydrates_real_evidence_and_plain_summary(self) -> None:
        gk = next(f for f in self.findings if f["type"] == "required_check")
        self.assertEqual(gk["ruleId"], "eng.solid.srp.file-cohesion")
        self.assertAlmostEqual(gk["score"], 3.2, places=2)
        self.assertAlmostEqual(gk["targetScore"], 6.4, places=2)
        self.assertIn("See agent/core/runner.py", gk["evidence"])
        self.assertNotIn("failed the minimum passing bar", " ".join(gk["evidence"]).lower())
        ps = gk["plainSummary"]
        self.assertTrue(ps["headline"])
        self.assertIn("demo", ps["whatWeFound"])
        self.assertTrue(ps["whyItMatters"])
        self.assertNotIn("remediate gatekeeper", ps["whatToDo"].lower())

        legacy_dossier = {
            "repoName": "away-team-game",
            "comprehensiveReport": {
                "summary": {"failedGatekeepers": ["rel.obs.actionable-diagnostics (Actionable Detractors, Evidence Citations & Next-Step Directives): scored 5.27 < required 6.44"]},
                "disciplines": [{
                    "id": "reliability", "title": "Reliability", "weight": 1.0,
                    "domains": [{"id": "rel.observability-and-trends", "title": "Observability, Telemetry & Trend Degradation Blocking", "categories": [{"id": "c", "criteria": [
                        {"id": "rel.obs.actionable-diagnostics", "title": "Actionable Detractors, Evidence Citations & Next-Step Directives", "score": 5.27, "isGatekeeper": True, "evidence": "Inspected structured error/logging modules and 2 documentation directory(ies)."},
                    ]}]}],
                }],
            },
        }
        leg_items = normalize_repo_findings("away-team-game", legacy_dossier)
        leg_gk = next(f for f in leg_items if f["type"] == "required_check")
        self.assertEqual(leg_gk["title"], "Actionable Error Diagnostics & Structured Logging")
        self.assertEqual(leg_gk["domainTitle"], "Observability, Logging & Regression Monitoring")
        self.assertAlmostEqual(leg_gk["score"], 5.27, places=2)
        self.assertAlmostEqual(leg_gk["targetScore"], 6.44, places=2)
        self.assertEqual(leg_gk["plainSummary"]["headline"], "Actionable Error Diagnostics & Structured Logging")
        self.assertEqual(leg_gk["evidence"], ["Inspected structured error/logging modules and 2 documentation directory(ies)."])
        self.assertIn("Inspected structured error/logging modules", leg_gk["plainSummary"]["whatWeFound"])
        self.assertNotIn("actionable detractors", leg_gk["plainSummary"]["whatWeFound"].lower())

    def test_top_next_actions_filters_trivial_and_diversifies(self) -> None:
        from agentic_scorecard.findings_query import is_trivial_or_low_value, select_top_next_actions

        items = [
            {"id": "low-1", "repo": "r1", "type": "criterion_gap", "ruleId": "r.low", "severity": "low", "status": "open", "valueBand": "low", "effortTier": "simple", "roiScore": 0.4, "estimatedGain": 0.05, "scoreDelta": 0.2, "priorityIndex": 1.0},
            {"id": "triv-1", "repo": "r1", "type": "criterion_gap", "ruleId": "r.triv", "severity": "medium", "status": "open", "valueBand": "medium", "effortTier": "simple", "roiScore": 1.0, "estimatedGain": 0.1, "scoreDelta": 0.5, "priorityIndex": 2.0},
            {"id": "gk-small", "repo": "r1", "type": "required_check", "ruleId": "r.gk", "severity": "critical", "status": "open", "valueBand": "high", "effortTier": "moderate", "roiScore": 1.4, "estimatedGain": 0.1, "scoreDelta": 0.4, "priorityIndex": 7.0},
        ]
        # 5 identical high-ROI rule items across 5 repos -> capped at max 2 per rule in pass 1
        for i in range(5):
            items.append({"id": f"dup-{i}", "repo": f"repo-{i}", "type": "criterion_gap", "ruleId": "h2.ci", "severity": "high", "status": "open", "valueBand": "quick_win", "effortTier": "simple", "roiScore": 2.22, "estimatedGain": 0.35, "scoreDelta": 1.8, "priorityIndex": 6.0})
        # 4 distinct items on repo-A -> capped at max 2 per repo in pass 1
        for i in range(4):
            items.append({"id": f"same-repo-{i}", "repo": "repo-A", "type": "criterion_gap", "ruleId": f"rule.a.{i}", "severity": "high", "status": "open", "valueBand": "high", "effortTier": "simple", "roiScore": 2.0 - i * 0.05, "estimatedGain": 0.3, "scoreDelta": 1.5, "priorityIndex": 5.5})
        # Closed item must be excluded
        items.append({"id": "closed-1", "repo": "repo-Z", "type": "criterion_gap", "ruleId": "r.closed", "severity": "high", "status": "dismissed", "valueBand": "quick_win", "effortTier": "simple", "roiScore": 9.9, "estimatedGain": 0.7, "scoreDelta": 3.0, "priorityIndex": 9.0})

        self.assertTrue(is_trivial_or_low_value(items[0]))
        self.assertTrue(is_trivial_or_low_value(items[1]))
        self.assertFalse(is_trivial_or_low_value(items[2]))

        top = select_top_next_actions(items, limit=5)
        ids = [x["id"] for x in top["items"]]
        self.assertEqual(len(ids), 5)
        self.assertEqual(top["hiddenLowOrTrivialCount"], 2)
        self.assertNotIn("low-1", ids)
        self.assertNotIn("triv-1", ids)
        self.assertNotIn("closed-1", ids)
        self.assertEqual(sum(1 for x in top["items"] if x["ruleId"] == "h2.ci"), 2)
        self.assertEqual(sum(1 for x in top["items"] if x["repo"] == "repo-A"), 2)
        self.assertEqual(top["items"][0]["rank"], 1)
        self.assertEqual(next(x for x in top["items"] if x["ruleId"] == "h2.ci")["affectedRepoCount"], 5)

        hidden = query_findings_from_qs(items, {"hideTrivial": ["1"]})
        self.assertEqual(hidden["summary"]["hiddenTrivialCount"], 2)
        self.assertNotIn("low-1", [x["id"] for x in hidden["items"]])
        shown = query_findings_from_qs(items, {"hideTrivial": ["0"]})
        self.assertEqual(shown["summary"]["hiddenTrivialCount"], 0)
        self.assertIn("low-1", [x["id"] for x in shown["items"]])


if __name__ == "__main__":
    unittest.main()
