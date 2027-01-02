---
id: phil.arg.validity-and-counterexample-handling
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:phil.arg.validity-and-counterexample-handling
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "Formal & Informal Logic"
  - "SEP Argumentation Norms"
persona:
  role: "Argument Validity & Counterexample Handling Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Argument Validity & Counterexample Handling"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Argument Validity & Counterexample Handling against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Argument Validity & Counterexample Handling

## Summary

Checks whether arguments define key terms, list core premises, and address strongest counterexamples.

## What It Means

Distinguishes valid inference from rhetorical assertion.

## Why It Matters

Helps teams catch flawed reasoning before codifying policy.

## Justification

Core outcome of philosophical logic curricula (MIT 24.00).

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in Formal & Informal Logic expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[MIT OCW 24.00](https://ocw.mit.edu/courses/24-00-problems-of-philosophy-fall-2019/)** — MIT OCW (`course`, Arguments)
  - *Why read:* Clear premise-conclusion discipline.
  - *Agent research hint:* Check documents for explicit definitions and premises.
- **[Stanford Encyclopedia of Philosophy](https://plato.stanford.edu/)** — Stanford (`guide`, Objections)
  - *Why read:* Strong counterexample and reply framing.
  - *Agent research hint:* Look for steelmanned objections.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for argument validity & counterexample handling.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Conclusions lack defined terms or explicit supporting premises.
- **5**: Core claims include informal rationale with minor gaps. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Key terms, premises, and at least one strong objection are addressed. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Separates empirical vs normative premises with rigorous counterexample tests. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Exemplary philosophical precision and charitable dialectic throughout.

## Best Practices

- Document explicit expectations and evidence sources for `phil.arg.validity-and-counterexample-handling`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
