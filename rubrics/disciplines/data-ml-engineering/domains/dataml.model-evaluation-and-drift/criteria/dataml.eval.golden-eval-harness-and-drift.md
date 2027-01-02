---
id: dataml.eval.golden-eval-harness-and-drift
weight: 1.1
origin: extended
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.5
evidenceSource: internal-repo
probeId: "probe:industry.dataml.eval"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Verifies repeatable evaluation src/scripts/tests measuring model/pipeline accuracy or quality.
  comprehensive: Audits multi-tier calibration benchmarks, drift tracking in SQLite/JSON history, and CI regression thresholds.
persona:
  role: ML Evaluation Judge
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Eval Harnesses
    - Calibration
    - Drift Detection
docsToFollow:
  - README.md
slotAnchors:
  msp: Manual or basic smoke script tests sample predictions/outputs cleanly.
  benchmark: Automated eval suite asserts baseline accuracy/rubric differentiation cleanly.
  aaa: Golden eval matrix + cross-model adversarial calibration + CI regression blocker wired to SQLite/history.
  low: "Updating prompts or weights in production with \"looks good to me\" manual testing."
  high: Deterministic golden fixture suite + multi-tier calibration regression + longitudinal history DB.
---

# Golden Evaluation Harness, Metric Regression & Calibration

## Summary

Evaluates golden evaluation harness, metric regression & calibration within Model Evaluation & Calibration Drift (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Automated eval suite asserts baseline accuracy/rubric differentiation cleanly. Weak posture looks like: Updating prompts or weights in production with "looks good to me" manual testing.

## Why It Matters

Meeting this bar strengthens model evaluation & calibration drift outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because golden evaluation harness, metric regression & calibration represents a distinct, verifiable capability inside Data Pipelines, ML Systems & Evaluation Harnesses that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in NIST AI RMF (Measure), HELM / Harness Eval Principles.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Run golden eval benchmarks before shipping prompt, rubric, or model changes.
- **When to relax**: Apply proportionally — Prevents invisible quality regressions across model swaps.

## References & Further Reading

- **[Hidden Technical Debt in Machine Learning Systems](https://papers.nips.cc/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html)** — Sculley et al. (Google) (`paper`, Data Dependencies & Feedback Loops)
  - *Why read:* Classic paper identifying silent maintenance traps unique to ML repos.
  - *Agent research hint:* Evaluate `dataml.eval.golden-eval-harness-and-drift` (internal-repo) against: Automated eval suite asserts baseline accuracy/rubric differentiation cleanly.
- **[NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Measure & Manage)
  - *Why read:* Risk-based evaluation and serving governance standard for AI systems.
  - *Agent research hint:* Inspect evaluation harnesses, model cards, and serving fallback behavior.

## Best Practices

- Run golden eval benchmarks before shipping prompt, rubric, or model changes.

## Considerations

- Prevents invisible quality regressions across model swaps.

## Evaluation Methods

- Eval suite & longitudinal history verification

## Improvement Playbook

- 1) Create deterministic golden benchmark fixtures in `tests/` or `examples/`
- 2) Track eval scores over time in SQLite/JSON
- 3) Enforce min-score delta gate in CI

## Action Item Templates

- Add golden benchmark regression test comparing candidate outputs against baseline metrics

## Agent Instructions

Inspect eval src/scripts and propose concrete benchmark datasets, assertions, and baseline tracking.
