"""CLI runner for 20-Discipline Rubric Corpus & Tier Audit."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR / "src" / "python") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard.rubric_auditor import (  # noqa: E402
    audit_rubric_corpus_and_tiers,
    render_rubric_corpus_audit_markdown,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit all 20 rubric disciplines and 4 tier profiles.")
    parser.add_argument("--target", default=str(ROOT_DIR), help="Repository root containing rubrics/source/")
    parser.add_argument("--write-doc", action="store_true", help="Write docs/RUBRIC_CORPUS_AND_TIER_AUDIT.md")
    parser.add_argument("--json", action="store_true", help="Print full JSON report")
    args = parser.parse_args(argv)

    audit = audit_rubric_corpus_and_tiers(args.target)
    if args.write_doc:
        out = Path(args.target).resolve() / "docs" / "RUBRIC_CORPUS_AND_TIER_AUDIT.md"
        with out.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(render_rubric_corpus_audit_markdown(audit))

    if args.json:
        print(json.dumps(audit, indent=2))
    else:
        print(
            f"[bl110-audit] Passed={audit['passed']} | Disciplines={audit['disciplineCount']} | "
            f"Tiers={audit['tierCounts']} | Gaps=({len(audit['disciplineGaps'])} disc, {len(audit['criterionGaps'])} crit)"
        )
    return 0 if audit["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
