"""Unit tests for multi-value finding filters, facet count parity, and FQL query engine."""

from __future__ import annotations

import unittest

from agentic_scorecard.finding_aggregator import aggregate_findings_into_collectors
from agentic_scorecard.findings_jql import evaluate_fql, parse_fql, parse_multi_param
from agentic_scorecard.findings_query import query_findings_extended, query_findings_from_qs


def _sample_findings():
    return [
        {
            "id": "fnd-1", "repo": "repo-a", "type": "required_check", "severity": "critical",
            "status": "open", "disciplineId": "eng", "disciplineTitle": "Engineering",
            "domainId": "solid", "domainTitle": "SOLID", "criterionId": "eng.solid.srp",
            "ruleId": "eng.solid.srp", "component": "core", "directory": "src/core",
            "file": "src/core/a.py", "path": "src/core/a.py", "effortTier": "simple",
            "effort": "S", "valueBand": "quick_win", "scoreDelta": 1.6, "estimatedGain": 0.4,
            "roiScore": 3.2, "score": 5.0, "priorityIndex": 90, "labels": ["p0", "security"],
            "actionGroupId": "action:ai-guardrails", "actionGroupTitle": "AI Guardrails",
            "actionSubId": "action:ai-guardrails/agent-instructions", "actionSubTitle": "Agent Instructions",
            "title": "Missing guardrails", "remediation": "Add AGENTS.md rules",
        },
        {
            "id": "fnd-2", "repo": "repo-b", "type": "criterion_gap", "severity": "high",
            "status": "open", "disciplineId": "sec", "disciplineTitle": "Security",
            "domainId": "secrets", "domainTitle": "Secrets", "criterionId": "sec.secrets.scan",
            "ruleId": "sec.secrets.scan", "component": "ci", "directory": ".github",
            "file": ".github/ci.yml", "path": ".github/ci.yml", "effortTier": "moderate",
            "effort": "M", "valueBand": "high", "scoreDelta": 1.2, "estimatedGain": 0.3,
            "roiScore": 1.9, "score": 6.0, "priorityIndex": 75, "labels": ["ci"],
            "actionGroupId": "action:ci-delivery", "actionGroupTitle": "CI Delivery",
            "actionSubId": "action:ci-delivery/secret-scan", "actionSubTitle": "Secret Scan",
            "title": "No secret scan", "remediation": "Enable secret scanner",
        },
        {
            "id": "fnd-3", "repo": "repo-a", "type": "structural_lint", "severity": "medium",
            "status": "open", "disciplineId": "eng", "disciplineTitle": "Engineering",
            "domainId": "solid", "domainTitle": "SOLID", "criterionId": "eng.solid.len",
            "ruleId": "eng.solid.len", "component": "utils", "directory": "src/utils",
            "file": "src/utils/b.py", "path": "src/utils/b.py", "effortTier": "complicated",
            "effort": "L", "valueBand": "medium", "scoreDelta": 0.9, "estimatedGain": 0.2,
            "roiScore": 0.9, "score": 6.2, "priorityIndex": 40, "labels": [],
            "actionGroupId": "action:architecture", "actionGroupTitle": "Architecture",
            "actionSubId": "action:architecture/split-module", "actionSubTitle": "Split Module",
            "title": "Long utility module", "remediation": "Split helpers",
        },
        {
            "id": "fnd-4", "repo": "repo-c", "type": "criterion_gap", "severity": "low",
            "status": "open", "disciplineId": "docs", "disciplineTitle": "Docs",
            "domainId": "guides", "domainTitle": "Guides", "criterionId": "docs.polish",
            "ruleId": "docs.polish", "component": "docs", "directory": "docs",
            "file": "docs/note.md", "path": "docs/note.md", "effortTier": "rewrite",
            "effort": "L", "valueBand": "low", "scoreDelta": 0.2, "estimatedGain": 0.05,
            "roiScore": 0.2, "score": 7.5, "priorityIndex": 10, "labels": ["trivial"],
            "actionGroupId": "action:docs", "actionGroupTitle": "Docs",
            "actionSubId": "action:docs/readme", "actionSubTitle": "README",
            "title": "Minor doc polish", "remediation": "Polish note",
        },
        {
            "id": "fnd-5", "repo": "repo-a", "type": "criterion_gap", "severity": "high",
            "status": "resolved", "disciplineId": "eng", "disciplineTitle": "Engineering",
            "domainId": "solid", "domainTitle": "SOLID", "criterionId": "eng.solid.srp",
            "ruleId": "eng.solid.srp", "component": "core", "directory": "src/core",
            "file": "src/core/old.py", "path": "src/core/old.py", "effortTier": "simple",
            "effort": "S", "valueBand": "high", "scoreDelta": 1.0, "estimatedGain": 0.25,
            "roiScore": 2.0, "score": 7.0, "priorityIndex": 60, "labels": ["done"],
            "actionGroupId": "action:ai-guardrails", "actionGroupTitle": "AI Guardrails",
            "actionSubId": "action:ai-guardrails/agent-instructions", "actionSubTitle": "Agent Instructions",
            "title": "Resolved item", "remediation": "Fixed",
        },
        {
            "id": "fnd-6", "repo": "repo-b", "type": "criterion_gap", "severity": "critical",
            "status": "dismissed", "disciplineId": "sec", "disciplineTitle": "Security",
            "domainId": "secrets", "domainTitle": "Secrets", "criterionId": "sec.secrets.scan",
            "ruleId": "sec.secrets.scan", "component": "ci", "directory": ".github",
            "file": ".github/d.yml", "path": ".github/d.yml", "effortTier": "moderate",
            "effort": "M", "valueBand": "high", "scoreDelta": 1.1, "estimatedGain": 0.25,
            "roiScore": 1.8, "score": 5.5, "priorityIndex": 70, "labels": [],
            "actionGroupId": "action:ci-delivery", "actionGroupTitle": "CI Delivery",
            "actionSubId": "action:ci-delivery/secret-scan", "actionSubTitle": "Secret Scan",
            "title": "Dismissed item", "remediation": "Accepted",
        },
    ]


class FindingsMultiselectAndJqlTests(unittest.TestCase):
    def test_parse_multi_param(self) -> None:
        self.assertEqual(parse_multi_param(None), [])
        self.assertEqual(parse_multi_param("critical, high, critical,"), ["critical", "high"])
        self.assertEqual(parse_multi_param(["repo-a,repo-b", "repo-c", "repo-a"]), ["repo-a", "repo-b", "repo-c"])

    def test_fql_boolean_and_operators(self) -> None:
        items = _sample_findings()
        queries = [
            ('severity IN (critical, high) AND (effort = simple OR value = quick_win)', {"fnd-1", "fnd-5"}),
            ('severity NOT IN (low, medium) AND status = open', {"fnd-1", "fnd-2"}),
            ('area = "action:ai-guardrails" OR area = "action:ci-delivery"', {"fnd-1", "fnd-2", "fnd-5", "fnd-6"}),
            ('label = security AND delta >= 1.5 AND gain > 0.3 AND roi >= 3.0', {"fnd-1"}),
            ('NOT repo = repo-a AND title ~ "secret"', {"fnd-2"}),
            ('score < 6.0 AND sev != low', {"fnd-1", "fnd-6"}),
        ]
        for q, expected in queries:
            ast, err = parse_fql(q)
            self.assertIsNone(err, msg=f"Unexpected error for {q}: {err}")
            matched = {f["id"] for f in items if evaluate_fql(ast, f)}
            self.assertEqual(matched, expected, msg=f"Query failed: {q}")

    def test_fql_invalid_syntax_reports_error(self) -> None:
        for bad in ["bogusfield = 1", "severity IN ()", 'severity = "unclosed', "(severity = high", "delta >= abc"]:
            ast, err = parse_fql(bad)
            self.assertIsNone(ast)
            self.assertIsInstance(err, str)
            self.assertTrue(len(err) > 0)
        res = query_findings_extended(_sample_findings(), fql="bogusfield = 1")
        self.assertEqual(res["total"], 0)
        self.assertIn("Unknown field", res["queryError"])

    def test_multi_value_qs_and_collectors(self) -> None:
        items = _sample_findings()
        res = query_findings_from_qs(
            items,
            {"severity": ["critical,high"], "repo": ["repo-a", "repo-b"], "effortTier": ["simple,moderate"]},
        )
        self.assertEqual({f["id"] for f in res["items"]}, {"fnd-1", "fnd-2"})
        col = aggregate_findings_into_collectors(
            items, severity="critical,high", repo="repo-a,repo-b", hide_trivial=True, include_resolved=False,
        )
        self.assertEqual(col["scope"], "org")
        self.assertEqual(col["rawFindingCount"], 2)

    def test_strict_facet_count_parity(self) -> None:
        items = _sample_findings()
        col_hidden = aggregate_findings_into_collectors(items, hide_trivial=True, include_resolved=False)
        self.assertEqual(col_hidden["rawFindingCount"], 3)
        self.assertEqual(sum(col_hidden["facets"]["severity"].values()), 3)
        self.assertEqual(sum(col_hidden["facets"]["effortTier"].values()), 3)
        self.assertEqual(sum(col_hidden["facets"]["valueBand"].values()), 3)
        self.assertEqual(sum(col_hidden["facets"]["actionGroup"].values()), 3)
        self.assertEqual(col_hidden["summary"]["hiddenTrivialCount"], 1)
        # Status facet keeps lifecycle visibility over non-trivial items
        self.assertEqual(col_hidden["facets"]["status"]["resolved"], 1)
        self.assertEqual(col_hidden["facets"]["status"]["dismissed"], 1)

        col_all = aggregate_findings_into_collectors(items, hide_trivial=False, include_resolved=False)
        self.assertEqual(col_all["rawFindingCount"], 4)
        self.assertEqual(sum(col_all["facets"]["severity"].values()), 4)
        self.assertEqual(sum(col_all["facets"]["effortTier"].values()), 4)
        self.assertEqual(sum(col_all["facets"]["valueBand"].values()), 4)


if __name__ == "__main__":
    unittest.main()
