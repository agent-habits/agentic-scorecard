---
id: eng.perf.deterministic-state-and-memory
weight: 0.9
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:perf-memory-determinism"
component: history-and-state
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: Verifies deduplicated history snapshots, capped byte sizes on batch/report payloads, and zero timestamp noise inside deterministic digest calculations.
persona:
  role: "Determinism & Memory Discipline Judge"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - History Deduplication
    - Bounded Buffers
    - Cryptographic Reproducibility
docsToFollow:
  - src/node/core/trend-analyzer.mjs
  - src/python/agentic_scorecard/rubric_compiler.py
slotAnchors:
  msp: Tool does not crash with out-of-memory errors on normal repositories.
  benchmark: History ledgers deduplicate unchanged runs and binary/vendor directories are skipped.
  aaa: Explicit per-file and per-batch byte ceilings, ignored-dir pruning, deduplicated trend ledgers, and bit-deterministic plan-lock digests.
  low: "Reading `node_modules` binaries into memory or appending duplicate 1MB history entries on every run."
  high: "`IGNORED_DIRS` pruning, bounded `max_batch_chars`, and deterministic `sha256` source manifests."
---

# Bounded Payloads, Memory Discipline & Repeatability

## Summary

Evaluates bounded payloads, memory discipline & repeatability within Complexity, Latency & Memory Discipline (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: History ledgers deduplicate unchanged runs and binary/vendor directories are skipped. Weak posture looks like: Reading `node_modules` binaries into memory or appending duplicate 1MB history entries on every run.

## Why It Matters

Meeting this bar strengthens complexity, latency & memory discipline outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because bounded payloads, memory discipline & repeatability represents a distinct, verifiable capability inside Engineering Design & Architecture that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Deterministic Concurrency & Memory Bounds, Bounded Stream Processing.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Deduplicate identical consecutive snapshots and cap file chunk reads during LLM batch planning.
- **When to relax**: Apply proportionally — Deterministic hashes must ignore wall-clock timestamps when auditing plan locks.

## References & Further Reading

- **[The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)** — Robert C. Martin (`article`, Dependency Rule & Component Boundaries)
  - *Why read:* Concise visual mental model for isolating pure domain logic from frameworks, UI, and storage.
  - *Agent research hint:* Evaluate `eng.perf.deterministic-state-and-memory` (internal-repo) against: History ledgers deduplicate unchanged runs and binary/vendor directories are skipped.
- **[Domain-Driven Design Reference](https://www.domainlanguage.com/ddd/reference/)** — Eric Evans (`guide`, Bounded Contexts & Ubiquitous Language)
  - *Why read:* Clarifies how naming, module boundaries, and contracts prevent model drift across teams.
  - *Agent research hint:* Inspect whether domain terminology matches consistently across code symbols, schemas, and docs.

## Best Practices

- Deduplicate identical consecutive snapshots and cap file chunk reads during LLM batch planning.

## Considerations

- Deterministic hashes must ignore wall-clock timestamps when auditing plan locks.

## Evaluation Methods

- Verify deduplication logic and max-byte/char caps on file scanners and ledgers.

## Improvement Playbook

- Step 1: Exclude build/vendor directories early during traversal
- Step 2: Cap chunk sizes and batch payloads with explicit byte ceilings
- Step 3: Sort all directory walks and keys deterministically before hashing
