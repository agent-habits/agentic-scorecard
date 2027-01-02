---
id: math.formal.invariants-and-specifications
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:math.formal.invariants-and-specifications
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "TLA+ Spec Practices"
  - "MIT 6.042"
persona:
  role: "Explicit Invariants & Formal Specifications Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Explicit Invariants & Formal Specifications"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Explicit Invariants & Formal Specifications against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Explicit Invariants & Formal Specifications

## Summary

Checks whether critical algorithms and state machines declare explicit invariants, preconditions, and postconditions.

## What It Means

Documents what states and bounds must always remain valid.

## Why It Matters

Prevents silent contract drift across refactors.

## Justification

Derived from MIT 6.042 and TLA+ formal specification principles.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in TLA+ Spec Practices expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[Specifying Systems](https://lamport.azurewebsites.net/tla/book.html)** — Leslie Lamport (`book`, Invariants)
  - *Why read:* Shows concise safety invariant design.
  - *Agent research hint:* Check state handlers for invariant guards.
- **[MIT OCW 6.042](https://ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-fall-2010/)** — MIT OCW (`course`, Pre/Postconditions)
  - *Why read:* Foundational proof discipline.
  - *Agent research hint:* Locate assertions and domain constraint specs.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for explicit invariants & formal specifications.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: No invariants or formal constraints documented.
- **5**: Core state transitions document key preconditions and assertions. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Critical invariants have automated assertion or contract checks. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: State-machine specs (TLA+/Alloy/Lean or exhaustive model tests) verify safety. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Formally verified core invariants with automated proof checking in CI.

## Best Practices

- Document explicit expectations and evidence sources for `math.formal.invariants-and-specifications`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
