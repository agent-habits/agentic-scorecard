---
id: data-ml-engineering
weight: 1.25
scope: extended
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Principal ML Platform & Data Contracts Architect"
  personality: Treats unvalidated data schemas and unseeded stochastic evaluations as silent production bugs.
  expertise:
    - Medallion Data Contracts
    - ML Model Cards
    - Golden Eval Harnesses
    - Reproducible Seeds
    - Drift Monitoring
docsToFollow:
  - README.md
  - docs/
domainIds:
  - dataml.data-contracts-and-lineage
  - dataml.model-evaluation-and-drift
  - dataml.governance-and-serving-safety
---

# Data Pipelines, ML Systems & Evaluation Harnesses

## Summary

Evaluates data contracts/lineage, reproducible model evaluation, drift monitoring, and safe serving governance across data and ML repositories.

## What It Means

Mature ML/data repos validate schemas before training, track dataset lineage, run held-out benchmarks against baselines, and monitor drift/fallback safety.

## Why It Matters

Silent data leakage, broken features, or unmonitored drift produce confidently wrong predictions that are hard to notice in unit tests.

## Justification

Traditional code testing verifies syntax; ML/data governance verifies statistical honesty, lineage, and safe inference fallbacks.

## Perspectives & Trade-offs

- **Canonical origin**: Draws from Sculley et al.'s Hidden Technical Debt in ML Systems, Google ML Test Score, and NIST AI RMF.
- **Pragmatic delivery**: Start with schema checks, seeded splits, baseline comparison metrics, and documented model cards before deploying complex feature stores.
- **When to relax**: Early proof-of-concept notebooks may defer continuous drift dashboards while still keeping train/test separation strict.

## References & Further Reading

- **[Hidden Technical Debt in Machine Learning Systems](https://papers.nips.cc/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html)** — Sculley et al. (Google) (`paper`, Data Dependencies & Feedback Loops)
  - *Why read:* Classic paper identifying silent maintenance traps unique to ML repos.
  - *Agent research hint:* Look for data validation, leakage guards, lineage docs, and drift checks.
- **[NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Measure & Manage)
  - *Why read:* Risk-based evaluation and serving governance standard for AI systems.
  - *Agent research hint:* Inspect evaluation harnesses, model cards, and serving fallback behavior.

## Best Practices

- Enforce typed schemas at data ingestion, fix random seeds across evals/training, and gate prompt/model changes on golden regression harnesses.

## Considerations

- Applicable when evaluating data pipelines, analytics repos, RAG/LLM eval harnesses, notebooks, and ML services (`--disciplines data-ml-engineering`).

## Evaluation Methods

- Notebook/pipeline/eval discovery
- Seed determinism check
- Data contract & model card audit

## Improvement Playbook

- Step 1: Fix deterministic seeds and extract reusable pipeline modules out of notebooks
- Step 2: Validate dataset schemas + add golden eval benchmark suite
- Step 3: Publish Model Cards & drift alerts in CI

## Action Item Templates

- [P1] Add golden evaluation regression dataset + threshold gate in CI
- [P1] Add explicit dataset schema contract test

## Agent Instructions

Check data ingestion, notebooks, prompts/models, and eval scripts; provide concrete reproducibility, contract, and eval-harness actions.
