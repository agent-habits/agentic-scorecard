---
id: lit.crit.theoretical-framework-and-close-reading
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:lit.crit.theoretical-framework-and-close-reading
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "Yale Theory of Literature"
  - "Academic Close Reading"
persona:
  role: "Theoretical Framework & Close Reading Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Theoretical Framework & Close Reading"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Theoretical Framework & Close Reading against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Theoretical Framework & Close Reading

## Summary

Checks whether literary essays state their critical lens and anchor claims in direct textual evidence.

## What It Means

Connects interpretive claims explicitly to quoted passages and secondary scholarship.

## Why It Matters

Makes literary reasoning inspectable and open to debate.

## Justification

Derived from university literary criticism seminar rubrics.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in Yale Theory of Literature expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[Yale ENGL 300](https://oyc.yale.edu/english/engl-300)** — Yale University (`course`, Critical Theory)
  - *Why read:* Surveys major interpretive frameworks.
  - *Agent research hint:* Look for explicit lens statements and textual citations.
- **[Purdue OWL Literary Analysis](https://owl.purdue.edu/owl/subject_specific_writing/writing_in_literature/index.html)** — Purdue University (`guide`, Close Reading)
  - *Why read:* Practical rubric for textual evidence.
  - *Agent research hint:* Verify quotes are analyzed rather than dropped unexamined.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for theoretical framework & close reading.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Broad opinions appear without textual quotes or stated lens.
- **5**: Quotes support key points with brief contextual notes. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Explicit interpretive lens and structured close reading back main claims. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Engages secondary scholarship and counter-readings cleanly. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Publication-grade literary criticism integrating textual and theoretical rigor.

## Best Practices

- Document explicit expectations and evidence sources for `lit.crit.theoretical-framework-and-close-reading`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
