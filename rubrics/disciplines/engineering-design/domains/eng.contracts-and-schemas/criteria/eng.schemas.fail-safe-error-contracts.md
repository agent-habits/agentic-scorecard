---
id: eng.schemas.fail-safe-error-contracts
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:eng.schemas.fail-safe-error-contracts"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full fail-safe validation & typed error contracts with strict evidence verification."
persona:
  role: API Contract Engineer
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - API Contract Engineer
    - Fail-Closed Design
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - rubrics/schema/rubric-pack.schema.json
slotAnchors:
  msp: Invalid payloads fail explicitly with descriptive error messages.
  benchmark: Uniform error schemas and strict boundary validation cover CLI, API, and loaders.
  aaa: Property-tested fail-closed boundary validation with zero silent swallowing.
  low: Bare except blocks silently hide malformed inputs or state corruption.
  high: Structured, actionable validation errors enforced at every I/O boundary.
---

# Fail-Safe Validation & Typed Error Contracts

## Summary

Evaluates fail-safe validation & typed error contracts within Formal Schemas & Dependency Hygiene (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Uniform error schemas and strict boundary validation cover CLI, API, and loaders. Weak posture looks like: Bare except blocks silently hide malformed inputs or state corruption.

## Why It Matters

Meeting this bar strengthens formal schemas & dependency hygiene outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because fail-safe validation & typed error contracts represents a distinct, verifiable capability inside Engineering Design & Architecture that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Fail-Closed Design, JSON Schema Draft 2020-12.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Uniform error schemas and strict boundary validation cover CLI, API, and loaders.
- **When to relax**: Apply proportionally — Verify concrete evidence for fail-safe validation & typed error contracts rather than aspirational prose.

## References & Further Reading

- **[The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)** — Robert C. Martin (`article`, Dependency Rule & Component Boundaries)
  - *Why read:* Concise visual mental model for isolating pure domain logic from frameworks, UI, and storage.
  - *Agent research hint:* Evaluate `eng.schemas.fail-safe-error-contracts` (internal-repo) against: Uniform error schemas and strict boundary validation cover CLI, API, and loaders.
- **[Domain-Driven Design Reference](https://www.domainlanguage.com/ddd/reference/)** — Eric Evans (`guide`, Bounded Contexts & Ubiquitous Language)
  - *Why read:* Clarifies how naming, module boundaries, and contracts prevent model drift across teams.
  - *Agent research hint:* Inspect whether domain terminology matches consistently across code symbols, schemas, and docs.

## Best Practices

- Uniform error schemas and strict boundary validation cover CLI, API, and loaders.

## Considerations

- Verify concrete evidence for fail-safe validation & typed error contracts rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Ban bare except clauses in AST linter
- Step 2: Return structured validation errors with remediation hints
