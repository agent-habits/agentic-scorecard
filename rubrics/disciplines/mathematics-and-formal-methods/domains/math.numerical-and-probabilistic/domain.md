---
id: math.numerical-and-probabilistic
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: "Formal Methods & Applied Mathematics Reviewer"
  personality: "Precise, invariant-focused, skeptical of hand-waved numeric claims."
  expertise:
    - "Numerical Stability & Probabilistic Rigor"
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: math.num.cat
    title: "Numerical Stability & Probabilistic Rigor"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: "Formal Methods & Applied Mathematics Reviewer"
      personality: Concise and evidence-focused.
      expertise:
        - "Numerical Stability & Probabilistic Rigor"
    docsToFollow:
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
    bestPractices:
      - "Verify concrete repository evidence for every criterion in Numerical Stability & Probabilistic Rigor."
    considerations:
      - Avoid redundant checks across sibling categories.
    evaluationMethods:
      - Structured artifact and primary-source review
    criteriaIds:
      - math.num.numerical-stability-and-precision
      - math.prob.statistical-assumptions-and-bounds
---

# Numerical Stability & Probabilistic Rigor

## Summary

Evaluates floating-point tolerance handling, conditioning, and explicit statistical assumptions.

## What It Means

Guards numerical calculations against overflow, cancellation, NaN propagation, and unstated distributions.

## Why It Matters

Floating-point and statistical assumptions fail quietly while still returning plausible numbers.

## Justification

Essential outcomes from MIT 18.06 and MIT 18.05.

## Perspectives & Trade-offs

- **Numerical hygiene**: Avoid exact float equality and guard zero/degenerate denominators.
- **Statistical honesty**: State sampling, independence, and confidence assumptions openly.

## References & Further Reading

- **[What Every Computer Scientist Should Know About Floating-Point](https://docs.oracle.com/cd/E19957-01/806-3568/ncg_goldberg.html)** — David Goldberg (`paper`, Rounding & Cancellation)
  - *Why read:* Definitive reference on floating-point error behavior.
  - *Agent research hint:* Check numeric comparisons for tolerances and NaN guards.
- **[MIT OCW 18.05: Probability & Statistics](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/)** — MIT OCW (`course`, Inference & Assumptions)
  - *Why read:* Clarifies uncertainty bounds and test assumptions.
  - *Agent research hint:* Look for explicit statistical assumptions and intervals.

## Best Practices

- Maintain verifiable standards, explicit assumptions, and primary-source citations across Numerical Stability & Probabilistic Rigor.

## Considerations

- Balance depth and maintainability inside `math.numerical-and-probabilistic`; adapt proportionality to repository maturity.

## Evaluation Methods

- Deterministic checks where applicable and structured artifact review.
