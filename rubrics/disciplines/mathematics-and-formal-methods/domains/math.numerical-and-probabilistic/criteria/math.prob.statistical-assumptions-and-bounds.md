---
id: math.prob.statistical-assumptions-and-bounds
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:math.prob.statistical-assumptions-and-bounds
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "MIT OCW 18.05"
  - "ASA Statistical Reporting Principles"
persona:
  role: "Probabilistic Assumptions & Uncertainty Bounds Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Probabilistic Assumptions & Uncertainty Bounds"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Probabilistic Assumptions & Uncertainty Bounds against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Probabilistic Assumptions & Uncertainty Bounds

## Summary

Checks whether stochastic outputs declare distributions, sampling assumptions, seeds, and uncertainty intervals.

## What It Means

Reports variability alongside point estimates in statistical code.

## Why It Matters

Point estimates alone hide sampling noise and distribution shifts.

## Justification

Derived from MIT 18.05 probability and statistical inference outcomes.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in MIT OCW 18.05 expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[MIT OCW 18.05](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/)** — MIT OCW (`course`, Confidence & Hypothesis Testing)
  - *Why read:* Covers sound inference and assumptions.
  - *Agent research hint:* Check statistical code for explicit assumptions and intervals.
- **[ASA Statement on p-Values](https://www.amstat.org/asa/files/pdfs/p-valuestatement.pdf)** — ASA (`standard`, Reporting Rigor)
  - *Why read:* Warns against misinterpreting single threshold metrics.
  - *Agent research hint:* Verify reports communicate uncertainty and effect size.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for probabilistic assumptions & uncertainty bounds.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Stochastic claims omit variance, seeds, and assumptions.
- **5**: Basic random seeds and sample sizes are recorded. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Uncertainty bounds and key distribution assumptions accompany estimates. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Sensitivity checks verify robustness against violated assumptions. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Full probabilistic validation with calibrated intervals and diagnostics.

## Best Practices

- Document explicit expectations and evidence sources for `math.prob.statistical-assumptions-and-bounds`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
