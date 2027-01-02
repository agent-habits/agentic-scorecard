---
id: dataml.pipe.data-contracts-and-lineage
weight: 1.0
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.5
evidenceSource: internal-repo
probeId: "probe:industry.dataml.pipe"
tierEvaluation:
  lite: Verifies structured data/pipeline directories and clean separation of code vs data files.
  standard: Verifies schema validation checks and modular Python/SQL transforms outside ad-hoc notebooks.
  comprehensive: Audits idempotent backfills, data-quality assertions, and lineage/manifest tracking.
persona:
  role: Data Pipeline Judge
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Data Contracts
    - Idempotent ETL
    - Medallion Architecture
docsToFollow:
  - README.md
slotAnchors:
  msp: Data files and transform src/scripts execute cleanly without silent corruption.
  benchmark: Explicit schema validation + modular tested transform functions.
  aaa: Strict data contracts, idempotent backfills, lineage metadata, and automated data quality gates in CI.
  low: 1,500-line undocumented notebook reading mutated CSVs with magic column indexes.
  high: Modular tested transforms + strict schema contract tests + versioned sample fixtures.
---

# Dataset Schema Validation, Idempotency & Pipeline Modularity

## Summary

Evaluates dataset schema validation, idempotency & pipeline modularity within Data Contracts & Pipeline Lineage (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Explicit schema validation + modular tested transform functions. Weak posture looks like: 1,500-line undocumented notebook reading mutated CSVs with magic column indexes.

## Why It Matters

Meeting this bar strengthens data contracts & pipeline lineage outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because dataset schema validation, idempotency & pipeline modularity represents a distinct, verifiable capability inside Data Pipelines, ML Systems & Evaluation Harnesses that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in dbt Data Contracts, OpenLineage.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Validate input/output schemas explicitly (Pydantic/Pandera/JSON Schema) and test idempotent reruns.
- **When to relax**: Apply proportionally — Prevents corrupted downstream analytics or training datasets.

## References & Further Reading

- **[Hidden Technical Debt in Machine Learning Systems](https://papers.nips.cc/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html)** — Sculley et al. (Google) (`paper`, Data Dependencies & Feedback Loops)
  - *Why read:* Classic paper identifying silent maintenance traps unique to ML repos.
  - *Agent research hint:* Evaluate `dataml.pipe.data-contracts-and-lineage` (internal-repo) against: Explicit schema validation + modular tested transform functions.
- **[NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Measure & Manage)
  - *Why read:* Risk-based evaluation and serving governance standard for AI systems.
  - *Agent research hint:* Inspect evaluation harnesses, model cards, and serving fallback behavior.

## Best Practices

- Validate input/output schemas explicitly (Pydantic/Pandera/JSON Schema) and test idempotent reruns.

## Considerations

- Prevents corrupted downstream analytics or training datasets.

## Evaluation Methods

- Scan `.sql`/`.py`/`.ipynb`/schema definitions

## Improvement Playbook

- 1) Separate raw data dirs cleanly from authored modules
- 2) Validate dataset schemas explicitly before transforms
- 3) Refactor notebook logic into tested `.py` modules

## Action Item Templates

- Extract reusable pipeline helpers from notebooks into tested `src/` modules with schema checks

## Agent Instructions

Locate brittle src/scripts or unvalidated data files and provide schema-contract test steps.
