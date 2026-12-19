""" automated regression test for deepened rubric corpus & tier audit."""

from pathlib import Path
import sys
import unittest

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard.rubric_auditor import (  # noqa: E402
    audit_rubric_corpus_and_tiers,
    render_rubric_corpus_audit_markdown,
)
from agentic_scorecard.rubric_compiler import compile_rubrics_from_source  # noqa: E402


class RubricCorpusAuditTests(unittest.TestCase):
    """Guarantees all 20 rubric disciplines & 93+ criteria stay deepened across tiers."""

    def test_01_all_20_disciplines_and_93_criteria_pass_audit(self) -> None:
        audit = audit_rubric_corpus_and_tiers(ROOT_DIR)
        self.assertTrue(audit["passed"], f"Gaps found: {audit['criterionGaps']}")
        self.assertGreaterEqual(audit["disciplineCount"], 20)
        self.assertGreaterEqual(audit["totalCriteria"], 93)
        self.assertTrue(audit["monotonicTiers"])
        self.assertEqual(audit["disciplineGaps"], [])
        self.assertEqual(audit["criterionGaps"], [])

        counts = audit["tierCounts"]
        self.assertLess(counts["lite"], counts["standard"])
        self.assertLess(counts["standard"], counts["comprehensive"])
        self.assertLess(counts["comprehensive"], counts["fullCatalog"])

    def test_02_compiled_packs_preserve_criterion_standards_and_playbooks(self) -> None:
        full_pack = compile_rubrics_from_source(ROOT_DIR)["fullCatalogPack"]
        criteria = [
            cr
            for disc in full_pack["disciplines"]
            for dom in disc["domains"]
            for cat in dom["categories"]
            for cr in cat["criteria"]
        ]
        self.assertGreaterEqual(len(criteria), 93)
        for cr in criteria:
            self.assertGreaterEqual(len(cr.get("industryStandards", [])), 1, cr["id"])
            self.assertGreaterEqual(len(cr.get("improvementPlaybook", [])), 1, cr["id"])

    def test_03_published_audit_doc_stays_synced(self) -> None:
        audit_doc = ROOT_DIR / "docs" / "RUBRIC_CORPUS_AND_TIER_AUDIT.md"
        self.assertTrue(audit_doc.exists())
        expected = render_rubric_corpus_audit_markdown(audit_rubric_corpus_and_tiers(ROOT_DIR))
        actual = audit_doc.read_text(encoding="utf-8")
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
