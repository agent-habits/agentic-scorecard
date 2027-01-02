---
id: math.num.numerical-stability-and-precision
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
probeId: probe:math.num.numerical-stability-and-precision
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
parameters:
  - key: defaultFloatRelTol
    label: Default relative float tolerance
    default: 1e-06
    unit: ratio
    min: 1e-12
    max: 0.01
    step: 1e-06
    rationale: "Single-precision and aggregated stats diverge past ~1e-7; tighten for scientific double precision or relax for UI metrics."
industryStandards:
  - "IEEE 754 Floating-Point Standard"
  - "Goldberg Numerical Analysis"
persona:
  role: "Numerical Stability, Tolerances & Edge Guards Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Numerical Stability, Tolerances & Edge Guards"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Numerical Stability, Tolerances & Edge Guards against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Numerical Stability, Tolerances & Edge Guards

## Summary

Checks whether numeric routines avoid exact float equality and guard against NaN, Inf, overflow, and division by zero.

## What It Means

Uses explicit tolerances and stable formulations across numeric code.

## Why It Matters

Prevents silent rounding drift and crashes on degenerate inputs.

## Justification

Derived from Goldberg floating-point guidance and numerical analysis.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in IEEE 754 Floating-Point Standard expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[Goldberg Floating-Point Paper](https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html)** — David Goldberg (`paper`, Error Analysis)
  - *Why read:* Explains catastrophic cancellation and rounding.
  - *Agent research hint:* Inspect tests for isclose/epsilon assertions.
- **[MIT OCW 18.06](https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/)** — MIT OCW (`course`, Conditioning)
  - *Why read:* Shows why ill-conditioned systems amplify noise.
  - *Agent research hint:* Check linear/math routines for conditioning guards.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for numerical stability, tolerances & edge guards.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Unchecked float equality and unguarded divisions appear.
- **5**: Division-by-zero guards and tolerance assertions cover primary paths. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Extreme values (0, NaN, Inf, huge/tiny floats) are tested explicitly. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Precision choices and error bounds are documented alongside formulas. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Verified stable algorithms with bounded error budgets and CI checks.

## Best Practices

- Document explicit expectations and evidence sources for `math.num.numerical-stability-and-precision`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`deterministic-no-llm`).
