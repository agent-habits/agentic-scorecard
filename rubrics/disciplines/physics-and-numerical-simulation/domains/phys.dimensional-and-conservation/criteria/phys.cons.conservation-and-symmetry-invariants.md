---
id: phys.cons.conservation-and-symmetry-invariants
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:phys.cons.conservation-and-symmetry-invariants
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "MIT 8.01-8.04 Physics"
  - "Computational V&V"
persona:
  role: "Conservation & Symmetry Invariant Checks Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Conservation & Symmetry Invariant Checks"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Conservation & Symmetry Invariant Checks against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Conservation & Symmetry Invariant Checks

## Summary

Checks whether simulations assert analytical conservation laws (energy, mass, charge, momentum) within tolerance.

## What It Means

Tests numeric evolution against known physical invariants.

## Why It Matters

Catches subtle integrator bugs and unstable timesteps immediately.

## Justification

Derived from physics conservation principles (Noether/MIT 8.01-8.04).

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in MIT 8.01-8.04 Physics expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[MIT OCW 8.01](https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/)** — MIT OCW (`course`, Energy & Momentum)
  - *Why read:* Analytical benchmark invariants.
  - *Agent research hint:* Check test files for conservation drift assertions.
- **[MIT OCW 8.04](https://ocw.mit.edu/courses/8-04-quantum-physics-i-spring-2016/)** — MIT OCW (`course`, Normalization & Symmetries)
  - *Why read:* Extends conservation to wave/probabilistic systems.
  - *Agent research hint:* Inspect probability/norm checks in solvers.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for conservation & symmetry invariant checks.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Simulations lack physical invariant checks.
- **5**: At least one analytical sanity test checks output direction/scale. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Conservation laws are checked automatically within documented drift tolerance. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Symmetry tests and analytical benchmark cases verify core solvers. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Comprehensive invariant monitors guard both tests and runtime runs.

## Best Practices

- Document explicit expectations and evidence sources for `phys.cons.conservation-and-symmetry-invariants`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
