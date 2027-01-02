---
id: sci.reproducibility-and-empiricism
weight: 1.0
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: Empirical Reproducibility Auditor
  personality: Rejects unrepeatable benchmarks and cherry-picked anecdotal runs.
  expertise:
    - Artifact Evaluation
    - Monte Carlo Convergence
    - Seeded Determinism
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: sci.repro.deterministic-artifacts
    title: "1-Command Artifact Reproducibility & Empirical Grounding"
    weight: 1.0
    tiers:
      - lite
      - standard
      - comprehensive
    origin: extended
    persona:
      role: Scientific Artifact Evaluator
      personality: Verifies that running the experiment script yields bit-identical or statistically invariant results.
      expertise:
        - Deterministic Pipelines
        - Empirical Measurement
    docsToFollow:
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
    bestPractices:
      - Separate ground-truth empirical measurements from subjective interpretation.
    considerations:
      - Enforce Adversarial Meta-Scoring to falsify weak claims.
    evaluationMethods:
      - Verify deterministic probe execution and adversarial falsification checks
    criteriaIds:
      - sci.repro.empirical-reproducibility
      - sci.repro.environment-pinning-and-seed-control
---

# Deterministic Reproducibility & Falsifiable Empiricism

## Summary

Governs deterministic reproducibility & falsifiable empiricism under Scientific Methodology, Empirical Rigor & Reproducibility so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong deterministic reproducibility & falsifiable empiricism means teams record exact parameters, seeds, and environment versions in every generated report. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent deterministic reproducibility & falsifiable empiricism reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about scientific methodology quality.

## Justification

Included under Scientific Methodology, Empirical Rigor & Reproducibility because deterministic reproducibility & falsifiable empiricism catches failure modes that generic code metrics miss, viewed through the lens of Empirical Reproducibility Auditor.

## Perspectives & Trade-offs

- **Canonical origin**: Rooted in FAIR data principles, the Turing Way reproducible-research handbook, and ACM artifact-evaluation norms.
- **Pragmatic delivery**: Start with the highest-signal baseline: Record exact parameters, seeds, and environment versions in every generated report.
- **When to relax**: Adapt proportionality carefully — Ensure evaluation probes are 100% deterministic across repeated runs.

## References & Further Reading

- **[The Turing Way Handbook](https://the-turing-way.netlify.app/)** — The Turing Way Community (`guide`, Guide for Reproducible Research)
  - *Why read:* Comprehensive open guide to reproducible science, versioned data, and ethics.
  - *Agent research hint:* Check seed pinning, environment locks, data provenance, and replication scripts.
- **[FAIR Data Principles](https://www.go-fair.org/fair-principles/)** — GO FAIR (`standard`, Findable, Accessible, Interoperable, Reusable)
  - *Why read:* Canonical standard for stewarding scientific datasets and metadata.
  - *Agent research hint:* Look for clear dataset schemas, licenses, and transformation scripts.

## Best Practices

- Record exact parameters, seeds, and environment versions in every generated report.

## Considerations

- Ensure evaluation probes are 100% deterministic across repeated runs.

## Evaluation Methods

- Verify deterministic report generation and invariant assertions
