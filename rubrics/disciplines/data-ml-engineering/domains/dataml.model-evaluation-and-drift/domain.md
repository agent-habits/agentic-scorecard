---
id: dataml.model-evaluation-and-drift
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: ML Evaluation Lead
  personality: Evidence-driven, anti-inflationary, and rigorous.
  expertise:
    - "Model Evaluation & Calibration Drift"
    - Governance Verification
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
categories:
  - id: dataml.eval.harness
    title: "Model Evaluation & Calibration Drift"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: ML Evaluation Lead
      personality: Concise and evidence-focused.
      expertise:
        - "Model Evaluation & Calibration Drift"
    docsToFollow:
      - docs/FRAMEWORK_ARCHITECTURE.md
    bestPractices:
      - "Verify every criterion in model evaluation & calibration drift."
    considerations:
      - Avoid redundant checks across sibling categories.
    evaluationMethods:
      - Automated probe check
    criteriaIds:
      - dataml.eval.golden-eval-harness-and-drift
      - dataml.eval.slice-fairness-and-calibration
      - dataml.cs.statistical-rigor-and-interpretability
---

# Model Evaluation & Calibration Drift

## Summary

Governs model evaluation & calibration drift under Data Pipelines, ML Systems & Evaluation Harnesses so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong model evaluation & calibration drift means teams maintain verifiable standards across model evaluation & calibration drift. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent model evaluation & calibration drift reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about data ml engineering quality.

## Justification

Included under Data Pipelines, ML Systems & Evaluation Harnesses because model evaluation & calibration drift catches failure modes that generic code metrics miss, viewed through the lens of ML Evaluation Lead.

## Perspectives & Trade-offs

- **Canonical origin**: Draws from Sculley et al.'s Hidden Technical Debt in ML Systems, Google ML Test Score, and NIST AI RMF.
- **Pragmatic delivery**: Start with the highest-signal baseline: Maintain verifiable standards across model evaluation & calibration drift.
- **When to relax**: Adapt proportionality carefully — Balance depth and maintainability inside dataml.model-evaluation-and-drift.

## References & Further Reading

- **[Hidden Technical Debt in Machine Learning Systems](https://papers.nips.cc/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html)** — Sculley et al. (Google) (`paper`, Data Dependencies & Feedback Loops)
  - *Why read:* Classic paper identifying silent maintenance traps unique to ML repos.
  - *Agent research hint:* Look for data validation, leakage guards, lineage docs, and drift checks.
- **[NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Measure & Manage)
  - *Why read:* Risk-based evaluation and serving governance standard for AI systems.
  - *Agent research hint:* Inspect evaluation harnesses, model cards, and serving fallback behavior.

## Best Practices

- Maintain verifiable standards across model evaluation & calibration drift.

## Considerations

- Balance depth and maintainability inside dataml.model-evaluation-and-drift.

## Evaluation Methods

- Deterministic probes and structured review.
