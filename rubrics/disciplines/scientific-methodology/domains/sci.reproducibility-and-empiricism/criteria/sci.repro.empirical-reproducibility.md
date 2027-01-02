---
id: sci.repro.empirical-reproducibility
weight: 1.0
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:domain-catalog-coverage"
component: extended-science
tierEvaluation:
  lite: Verifies deterministic src/scripts run in 1 command with fixed seeds and reproducible outputs.
  standard: Verifies deterministic rerun parity across identical inputs and environment manifest tracking.
  comprehensive: Audits end-to-end 1-command reproduction of metrics/reports, falsifiable invariant suites, and adversarial challenge verification.
persona:
  role: Chair of Scientific Reproducibility
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Empirical Validation
    - Seeded Determinism
    - Falsifiability
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
slotAnchors:
  msp: Core src/scripts run and produce documented outputs on a standard machine.
  benchmark: Fixed seeds and automated src/scripts regenerate all metrics and tables deterministically.
  aaa: "100% deterministic 1-command artifact reproduction, falsifiable invariant suites, and adversarial cross-examination of all claims."
  low: Manual notebook cells run out of order with unrecorded random seeds.
  high: Automated 1-command simulation and scoring pipeline with 0 invariant failures.
---

# Deterministic 1-Command Reproducibility & Falsifiable Evidence

## Summary

Evaluates deterministic 1-command reproducibility & falsifiable evidence within Deterministic Reproducibility & Falsifiable Empiricism (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Fixed seeds and automated src/scripts regenerate all metrics and tables deterministically. Weak posture looks like: Manual notebook cells run out of order with unrecorded random seeds.

## Why It Matters

Meeting this bar strengthens deterministic reproducibility & falsifiable empiricism outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because deterministic 1-command reproducibility & falsifiable evidence represents a distinct, verifiable capability inside Scientific Methodology, Empirical Rigor & Reproducibility that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in FAIR Guiding Principles, ACM Artifact Review & Badging (Reproducible).
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Guarantee 1-command reproduction of all reports and back every claim with falsifiable metrics.
- **When to relax**: Apply proportionally — Selectable via `--disciplines scientific-methodology`.

## References & Further Reading

- **[The Turing Way Handbook](https://the-turing-way.netlify.app/)** — The Turing Way Community (`guide`, Guide for Reproducible Research)
  - *Why read:* Comprehensive open guide to reproducible science, versioned data, and ethics.
  - *Agent research hint:* Evaluate `sci.repro.empirical-reproducibility` (internal-repo) against: Fixed seeds and automated src/scripts regenerate all metrics and tables deterministically.
- **[FAIR Data Principles](https://www.go-fair.org/fair-principles/)** — GO FAIR (`standard`, Findable, Accessible, Interoperable, Reusable)
  - *Why read:* Canonical standard for stewarding scientific datasets and metadata.
  - *Agent research hint:* Look for clear dataset schemas, licenses, and transformation scripts.

## Best Practices

- Guarantee 1-command reproduction of all reports and back every claim with falsifiable metrics.

## Considerations

- Selectable via `--disciplines scientific-methodology`.

## Evaluation Methods

- Verify deterministic probe repeatability and evidence citations.

## Improvement Playbook

- Step 1: Pin explicit RNG seeds and record runtime/version metadata in every output
- Step 2: Provide a single CLI command reproducing all benchmark figures and reports
- Step 3: Back every empirical performance/quality claim with reproducible script output
