---
id: eng.ddd.pure-core-vs-io-isolation
weight: 0.9
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ddd-core-isolation"
component: core-engine
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Verifies that pure scoring math (`engine.py`, `rollup-engine.mjs`) executes deterministically in-memory on dictionaries/objects without performing filesystem walks or HTTP calls."
persona:
  role: Functional Core Isolation Auditor
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Functional Core Imperative Shell
    - Deterministic Unit Testability
docsToFollow:
  - src/python/agentic_scorecard/engine.py
  - src/node/core/rollup-engine.mjs
slotAnchors:
  msp: Core calculation functions take structured inputs and return structured results.
  benchmark: Math engine runs independently of CLI argument parsing and report writing.
  aaa: "100% pure functional core (`engine.py` / `rollup-engine.mjs`) verified with zero `os`/`fs`/`urllib`/`http` imports and exercised via seeded in-memory property fuzz tests."
  low: "Rollup function reads `.env`, walks disk, and writes HTML mid-calculation."
  high: "Pure in-memory `evaluate_and_rollup(pack, probes)` fed by separate filesystem probes and written by separate reporters."
---

# Functional Core / Imperative Shell Separation

## Summary

Evaluates functional core / imperative shell separation within Bounded Contexts & Domain Purity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Math engine runs independently of CLI argument parsing and report writing. Weak posture looks like: Rollup function reads `.env`, walks disk, and writes HTML mid-calculation.

## Why It Matters

Meeting this bar strengthens bounded contexts & domain purity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because functional core / imperative shell separation represents a distinct, verifiable capability inside Engineering Design & Architecture that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Functional Core / Imperative Shell, Gary Bernhardt Boundaries Architecture.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Keep rollup, prioritization, adversarial auditing, and tier filtering free of disk or network side effects.
- **When to relax**: Apply proportionally — Pure functions enable fast seeded fuzzing without temp directories or network mocks.

## References & Further Reading

- **[The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)** — Robert C. Martin (`article`, Dependency Rule & Component Boundaries)
  - *Why read:* Concise visual mental model for isolating pure domain logic from frameworks, UI, and storage.
  - *Agent research hint:* Evaluate `eng.ddd.pure-core-vs-io-isolation` (internal-repo) against: Math engine runs independently of CLI argument parsing and report writing.
- **[Domain-Driven Design Reference](https://www.domainlanguage.com/ddd/reference/)** — Eric Evans (`guide`, Bounded Contexts & Ubiquitous Language)
  - *Why read:* Clarifies how naming, module boundaries, and contracts prevent model drift across teams.
  - *Agent research hint:* Inspect whether domain terminology matches consistently across code symbols, schemas, and docs.

## Best Practices

- Keep rollup, prioritization, adversarial auditing, and tier filtering free of disk or network side effects.

## Considerations

- Pure functions enable fast seeded fuzzing without temp directories or network mocks.

## Evaluation Methods

- Inspect imports and AST of core calculation modules for filesystem or network calls.

## Improvement Playbook

- Step 1: Strip `open()`, `os`, and `urllib` calls from rollup and calibration functions
- Step 2: Pass pre-collected probe dicts into pure evaluation functions
- Step 3: Test core math offline with zero temp files
