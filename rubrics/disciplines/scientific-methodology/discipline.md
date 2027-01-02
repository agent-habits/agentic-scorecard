---
id: scientific-methodology
weight: 1.2
scope: extended
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Principal Research Scientist & Reproducibility Chair"
  personality: Empirical, falsification-driven, demanding deterministic seeds, baseline ablations, and reproducible proofs.
  expertise:
    - Hypothesis Falsifiability
    - Deterministic Reproducibility
    - Statistical Validity
    - "Data Provenance & Checksums"
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
domainIds:
  - sci.reproducibility-and-empiricism
  - sci.statistical-and-data-hygiene
  - sci.ethics-and-verification
---

# Scientific Methodology, Empirical Rigor & Reproducibility

## Summary

Evaluates reproducibility, seeded experiments, statistical/data hygiene, and transparent verification across scientific and research repositories.

## What It Means

Reproducible research pins environments and random seeds, documents data provenance, separates raw data from derived outputs, and records assumptions honestly.

## Why It Matters

Unreproducible results waste months of follow-up work and erode scientific credibility.

## Justification

Software tests alone do not verify statistical rigor, leakage prevention, or end-to-end experiment repeatability.

## Perspectives & Trade-offs

- **Canonical origin**: Rooted in FAIR data principles, the Turing Way reproducible-research handbook, and ACM artifact-evaluation norms.
- **Pragmatic delivery**: Pin environment specs, seed random generators, script data transformations, and keep a short README reproducing the primary table/figure.
- **When to relax**: Early exploratory scratch notebooks may defer full containerization until findings approach publication or sharing.

## References & Further Reading

- **[The Turing Way Handbook](https://the-turing-way.netlify.app/)** — The Turing Way Community (`guide`, Guide for Reproducible Research)
  - *Why read:* Comprehensive open guide to reproducible science, versioned data, and ethics.
  - *Agent research hint:* Check seed pinning, environment locks, data provenance, and replication scripts.
- **[FAIR Data Principles](https://www.go-fair.org/fair-principles/)** — GO FAIR (`standard`, Findable, Accessible, Interoperable, Reusable)
  - *Why read:* Canonical standard for stewarding scientific datasets and metadata.
  - *Agent research hint:* Look for clear dataset schemas, licenses, and transformation scripts.

## Best Practices

- Pin random seeds for all stochastic simulations.
- Ensure every figure, table, or score report can be reproduced in 1 command.
- Hash raw vs. derived data provenance.

## Considerations

- Applies to scientific computing, ML/AI benchmarks, simulation engines, and empirical audits.

## Evaluation Methods

- 1-command reproducibility test
- Seeded determinism verification
- Statistical ablation & data lineage audit

## Improvement Playbook

- Step 1: Pin explicit PRNG seeds cleanly across simulations
- Step 2: Provide a 1-command reproduction runner with SHA-256 checksums
- Step 3: Run ablation/monotonicity property tests in CI

## Action Item Templates

- [P1] Pin deterministic seeds & export machine-readable checksums
- [P2] Add 1-command reproduction verification script

## Agent Instructions

Demand reproducible seeds, explicit negative controls, and verifiable checksums rather than undocumented notebooks.
