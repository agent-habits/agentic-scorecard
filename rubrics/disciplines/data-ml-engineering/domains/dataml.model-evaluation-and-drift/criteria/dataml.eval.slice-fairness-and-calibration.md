---
id: dataml.eval.slice-fairness-and-calibration
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:dataml.eval.slice-fairness-and-calibration"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full slice fairness, anti-inflation & calibration with strict evidence verification."
persona:
  role: Applied ML Scientist
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Applied ML Scientist
    - Model Cards
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
slotAnchors:
  msp: Aggregate evaluation scores are checked on held-out examples.
  benchmark: Per-slice evaluation detects regressions masked by overall averages.
  aaa: Continuous calibration tracking flags drift and bias shifts automatically.
  low: Single inflated average masks severe failures on minority slices.
  high: Calibrated multi-tier evaluation preventing score inflation.
---

# Slice Fairness & Model Calibration

## Summary

Evaluates slice fairness & model calibration within Model Evaluation & Calibration Drift (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Per-slice evaluation detects regressions masked by overall averages. Weak posture looks like: Single inflated average masks severe failures on minority slices.

## Why It Matters

Meeting this bar strengthens model evaluation & calibration drift outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because slice fairness & model calibration represents a distinct, verifiable capability inside Data Pipelines, ML Systems & Evaluation Harnesses that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Model Cards, NIST AI RMF.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Per-slice evaluation detects regressions masked by overall averages.
- **When to relax**: Apply proportionally — Verify concrete evidence for slice fairness, anti-inflation & calibration rather than aspirational prose.

## References & Further Reading

- **[Hidden Technical Debt in Machine Learning Systems](https://papers.nips.cc/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html)** — Sculley et al. (Google) (`paper`, Data Dependencies & Feedback Loops)
  - *Why read:* Classic paper identifying silent maintenance traps unique to ML repos.
  - *Agent research hint:* Evaluate `dataml.eval.slice-fairness-and-calibration` (internal-repo) against: Per-slice evaluation detects regressions masked by overall averages.
- **[NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Measure & Manage)
  - *Why read:* Risk-based evaluation and serving governance standard for AI systems.
  - *Agent research hint:* Inspect evaluation harnesses, model cards, and serving fallback behavior.

## Best Practices

- Per-slice evaluation detects regressions masked by overall averages.

## Considerations

- Verify concrete evidence for slice fairness, anti-inflation & calibration rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Establish measurable baseline checks for slice fairness, anti-inflation & calibration
- Step 2: Automate verification aligned with Model Cards inside CI
