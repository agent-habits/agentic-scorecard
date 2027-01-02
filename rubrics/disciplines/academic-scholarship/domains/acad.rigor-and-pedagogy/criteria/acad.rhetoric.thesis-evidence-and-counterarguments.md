---
id: acad.rhetoric.thesis-evidence-and-counterarguments
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:acad.rhetoric.thesis-evidence-and-counterarguments
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "Harvard/Yale Analytical Rhetoric"
  - "Toulmin Argument Model"
persona:
  role: "Thesis Clarity, Evidence & Counterargument Handling Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Thesis Clarity, Evidence & Counterargument Handling"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Thesis Clarity, Evidence & Counterargument Handling against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Thesis Clarity, Evidence & Counterargument Handling

## Summary

Checks whether analytical essays, specs, and ADRs state a clear thesis, weigh evidence, and address counterarguments.

## What It Means

Presents alternative viewpoints and trade-offs honestly instead of asserting conclusions.

## Why It Matters

Strengthens decision quality and exposes blind spots early.

## Justification

Grounded in classical rhetoric and university seminar argumentation rubrics.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in Harvard/Yale Analytical Rhetoric expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[Purdue OWL: Argument Structure](https://owl.purdue.edu/owl/general_writing/academic_writing/establishing_arguments/index.html)** — Purdue University (`guide`, Claims & Counterarguments)
  - *Why read:* Clear framing for evidence-backed arguments.
  - *Agent research hint:* Inspect ADRs and design essays for alternatives considered.
- **[Stanford Encyclopedia of Philosophy](https://plato.stanford.edu/)** — Stanford (`guide`, Objections & Replies)
  - *Why read:* Exemplary presentation of competing perspectives.
  - *Agent research hint:* Check decision records for trade-offs and limitations.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for thesis clarity, evidence & counterargument handling.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Assertions appear without supporting evidence or alternatives.
- **5**: Core docs state a thesis with basic supporting rationale. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Key decisions document context, evidence, and at least one trade-off or alternative. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Counterarguments and conditions to revisit decisions are explicitly tracked. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Exemplary analytical rigor balancing evidence, opposing views, and falsifiable criteria.

## Best Practices

- Document explicit expectations and evidence sources for `acad.rhetoric.thesis-evidence-and-counterarguments`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
