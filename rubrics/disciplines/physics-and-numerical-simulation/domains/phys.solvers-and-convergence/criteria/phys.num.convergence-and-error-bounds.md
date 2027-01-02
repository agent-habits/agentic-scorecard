---
id: phys.num.convergence-and-error-bounds
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:phys.num.convergence-and-error-bounds
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "NIST DLMF"
  - "ASME V&V Convergence"
persona:
  role: "Discretization Convergence & Error Bounds Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Discretization Convergence & Error Bounds"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Discretization Convergence & Error Bounds against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Discretization Convergence & Error Bounds

## Summary

Checks whether numerical solvers verify step-size or grid convergence against analytical benchmarks.

## What It Means

Confirms numerical error shrinks predictably under refinement.

## Why It Matters

Prevents relying on unconverged or unstable solver outputs.

## Justification

Core ASME V&V numerical verification requirement.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in NIST DLMF expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[NIST DLMF](https://dlmf.nist.gov/)** — NIST (`standard`, Reference Values)
  - *Why read:* Analytical benchmark values.
  - *Agent research hint:* Check solver tests for convergence order checks.
- **[Goldberg Floating-Point](https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html)** — David Goldberg (`paper`, Rounding Floor)
  - *Why read:* Explains round-off vs truncation limits.
  - *Agent research hint:* Verify tolerance selection against step size.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for discretization convergence & error bounds.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: No convergence or error bound checks exist.
- **5**: Single-step sanity tests run without refinement checks. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Coarse-vs-fine grid/timestep tests verify monotonic error reduction. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Observed convergence order matches theoretical solver expectations. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Automated convergence regression suites document exact error envelopes.

## Best Practices

- Document explicit expectations and evidence sources for `phys.num.convergence-and-error-bounds`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
