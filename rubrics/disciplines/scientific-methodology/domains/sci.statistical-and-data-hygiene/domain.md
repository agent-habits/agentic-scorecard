---
id: sci.statistical-and-data-hygiene
weight: 0.95
origin: extended
tiers:
  - standard
  - comprehensive
persona:
  role: "Statistical Validity & Data Lineage Director"
  personality: Questions sample sizes, confounding variables, and unverified input datasets.
  expertise:
    - Hypothesis Testing
    - Baseline Ablation
    - SHA-256 Data Provenance
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: sci.stat.rigor-and-lineage
    title: "Baseline Ablations & Cryptographic Dataset Provenance"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: extended
    persona:
      role: "Statistical & Provenance Critic"
      personality: Checks that every empirical result compares against controls and hashes its inputs.
      expertise:
        - Ablation Studies
        - Cryptographic Provenance
        - Outlier Reporting
    docsToFollow:
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
      - .repo-scoring/reports/assessment-provenance.ledger.json
    bestPractices:
      - Document negative controls, tier ablations, and SHA-256 hashes of assessed inputs.
    considerations:
      - Core scientific standard transferable to software benchmarking and eval harnesses.
    evaluationMethods:
      - Inspect baseline comparison suites and provenance checksum ledgers
    criteriaIds:
      - sci.stat.hypothesis-and-ablation-rigor
      - sci.data.provenance-and-checksum-hygiene
---

# Hypotheses, Ablation & Data Provenance

## Summary

Governs hypotheses, ablation & data provenance under Scientific Methodology, Empirical Rigor & Reproducibility so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong hypotheses, ablation & data provenance means teams compare against honest baselines (static vs. LLM, lite vs. comprehensive) and fingerprint input datasets with SHA-256 digests. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent hypotheses, ablation & data provenance reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about scientific methodology quality.

## Justification

Included under Scientific Methodology, Empirical Rigor & Reproducibility because hypotheses, ablation & data provenance catches failure modes that generic code metrics miss, viewed through the lens of Statistical Validity & Data Lineage Director.

## Perspectives & Trade-offs

- **Canonical origin**: Rooted in FAIR data principles, the Turing Way reproducible-research handbook, and ACM artifact-evaluation norms.
- **Pragmatic delivery**: Start with the highest-signal baseline: Compare against honest baselines (static vs. LLM, lite vs. comprehensive) and fingerprint input datasets with SHA-256 digests.
- **When to relax**: Adapt proportionality carefully — Prevents data leakage and ungrounded extrapolation claims.

## References & Further Reading

- **[The Turing Way Handbook](https://the-turing-way.netlify.app/)** — The Turing Way Community (`guide`, Guide for Reproducible Research)
  - *Why read:* Comprehensive open guide to reproducible science, versioned data, and ethics.
  - *Agent research hint:* Check seed pinning, environment locks, data provenance, and replication scripts.
- **[FAIR Data Principles](https://www.go-fair.org/fair-principles/)** — GO FAIR (`standard`, Findable, Accessible, Interoperable, Reusable)
  - *Why read:* Canonical standard for stewarding scientific datasets and metadata.
  - *Agent research hint:* Look for clear dataset schemas, licenses, and transformation scripts.

## Best Practices

- Compare against honest baselines (static vs. LLM, lite vs. comprehensive) and fingerprint input datasets with SHA-256 digests.

## Considerations

- Prevents data leakage and ungrounded extrapolation claims.

## Evaluation Methods

- Inspect hypothesis framing, ablation comparisons, and cryptographic data provenance ledgers
