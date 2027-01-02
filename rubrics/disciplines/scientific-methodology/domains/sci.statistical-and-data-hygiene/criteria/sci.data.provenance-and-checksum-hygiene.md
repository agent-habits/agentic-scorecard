---
id: sci.data.provenance-and-checksum-hygiene
weight: 0.9
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:domain-catalog-coverage"
component: extended-science
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: Evaluates cryptographic SHA-256 checksum ledgers linking raw source inputs to derived reports without silent mutation.
persona:
  role: Data Provenance Auditor
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Cryptographic Digests
    - Immutable Raw Inputs
    - Lineage Logs
docsToFollow:
  - docs/EVALUATION_PLAN_LOCK.md
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
slotAnchors:
  msp: Input data paths and preprocessing src/scripts are documented in version control.
  benchmark: Automated SHA-256 checksums verify integrity of evaluated inputs and derived artifacts.
  aaa: "Full immutable W3C-style data lineage linking raw artifact SHA-256 -> processing version -> derived results and plan locks."
  low: Manually editing CSV/JSON files in place with zero record of transformations.
  high: "`assessment-provenance.ledger.json` + `evaluation-plan.lock.json` recording 12-char/64-char SHA-256 digests on every input."
---

# Raw vs. Derived Data Lineage & Cryptographic Checksums

## Summary

Evaluates raw vs. derived data lineage & cryptographic checksums within Hypotheses, Ablation & Data Provenance (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Automated SHA-256 checksums verify integrity of evaluated inputs and derived artifacts. Weak posture looks like: Manually editing CSV/JSON files in place with zero record of transformations.

## Why It Matters

Meeting this bar strengthens hypotheses, ablation & data provenance outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because raw vs. derived data lineage & cryptographic checksums represents a distinct, verifiable capability inside Scientific Methodology, Empirical Rigor & Reproducibility that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in W3C PROV-O Data Provenance Model, NIST Cryptographic Hash (SHA-256).
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Never overwrite raw data; hash every source artifact into immutable derivation manifests.
- **When to relax**: Apply proportionally — Direct synergy between `agentic-scorecard` provenance ledgers and scientific computing standards.

## References & Further Reading

- **[The Turing Way Handbook](https://the-turing-way.netlify.app/)** — The Turing Way Community (`guide`, Guide for Reproducible Research)
  - *Why read:* Comprehensive open guide to reproducible science, versioned data, and ethics.
  - *Agent research hint:* Evaluate `sci.data.provenance-and-checksum-hygiene` (internal-repo) against: Automated SHA-256 checksums verify integrity of evaluated inputs and derived artifacts.
- **[FAIR Data Principles](https://www.go-fair.org/fair-principles/)** — GO FAIR (`standard`, Findable, Accessible, Interoperable, Reusable)
  - *Why read:* Canonical standard for stewarding scientific datasets and metadata.
  - *Agent research hint:* Look for clear dataset schemas, licenses, and transformation scripts.

## Best Practices

- Never overwrite raw data; hash every source artifact into immutable derivation manifests.

## Considerations

- Direct synergy between `agentic-scorecard` provenance ledgers and scientific computing standards.

## Evaluation Methods

- Verify SHA-256 provenance digests across input files and plan locks.

## Improvement Playbook

- Step 1: Keep raw input telemetry read-only and separate from derived report artifacts
- Step 2: Record SHA-256 checksums for every evaluated source artifact and config
- Step 3: Link derived outputs directly back to immutable input digests and timestamps
