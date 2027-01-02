---
id: dataml.data-contracts-and-lineage
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: Data Platform Architect
  personality: Evidence-driven, anti-inflationary, and rigorous.
  expertise:
    - "Data Contracts & Pipeline Lineage"
    - Governance Verification
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: dataml.pipe.lineage
    title: "Data Contracts & Pipeline Lineage"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: Data Platform Architect
      personality: Concise and evidence-focused.
      expertise:
        - "Data Contracts & Pipeline Lineage"
    docsToFollow:
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
    bestPractices:
      - "Verify every criterion in data contracts & pipeline lineage."
    considerations:
      - Avoid redundant checks across sibling categories.
    evaluationMethods:
      - Automated probe check
    criteriaIds:
      - dataml.pipe.data-contracts-and-lineage
      - dataml.pipe.schema-evolution-and-backfills
      - dataml.cs.training-reproducibility-and-lineage
---

# Data Contracts & Pipeline Lineage

## Summary

Governs data contracts & pipeline lineage under Data Pipelines, ML Systems & Evaluation Harnesses so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong data contracts & pipeline lineage means teams maintain verifiable standards across data contracts & pipeline lineage. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent data contracts & pipeline lineage reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about data ml engineering quality.

## Justification

Included under Data Pipelines, ML Systems & Evaluation Harnesses because data contracts & pipeline lineage catches failure modes that generic code metrics miss, viewed through the lens of Data Platform Architect.

## Perspectives & Trade-offs

- **Canonical origin**: Draws from Sculley et al.'s Hidden Technical Debt in ML Systems, Google ML Test Score, and NIST AI RMF.
- **Pragmatic delivery**: Start with the highest-signal baseline: Maintain verifiable standards across data contracts & pipeline lineage.
- **When to relax**: Adapt proportionality carefully — Balance depth and maintainability inside dataml.data-contracts-and-lineage.

## References & Further Reading

- **[Hidden Technical Debt in Machine Learning Systems](https://papers.nips.cc/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html)** — Sculley et al. (Google) (`paper`, Data Dependencies & Feedback Loops)
  - *Why read:* Classic paper identifying silent maintenance traps unique to ML repos.
  - *Agent research hint:* Look for data validation, leakage guards, lineage docs, and drift checks.
- **[NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Measure & Manage)
  - *Why read:* Risk-based evaluation and serving governance standard for AI systems.
  - *Agent research hint:* Inspect evaluation harnesses, model cards, and serving fallback behavior.

## Best Practices

- Maintain verifiable standards across data contracts & pipeline lineage.

## Considerations

- Balance depth and maintainability inside dataml.data-contracts-and-lineage.

## Evaluation Methods

- Deterministic probes and structured review.
