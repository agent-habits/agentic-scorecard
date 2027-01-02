---
id: eng.ddd.modularity-and-layering
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:eng.ddd.modularity-and-layering"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full explicit module layering & acyclic dependencies with strict evidence verification."
persona:
  role: Software Architecture Reviewer
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Software Architecture Reviewer
    - Clean Architecture
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
slotAnchors:
  msp: Modules follow clear directory boundaries with zero circular imports.
  benchmark: Automated AST cycle checks enforce strict downward layering across core packages.
  aaa: Architecture boundaries verified by static import-contract tests on every PR.
  low: Circular imports and tangled god-modules across layers.
  high: Zero import cycles verified continuously in structural CI.
---

# Explicit Module Layering & Acyclic Dependencies

## Summary

Evaluates explicit module layering & acyclic dependencies within Bounded Contexts & Domain Purity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Automated AST cycle checks enforce strict downward layering across core packages. Weak posture looks like: Circular imports and tangled god-modules across layers.

## Why It Matters

Meeting this bar strengthens bounded contexts & domain purity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because explicit module layering & acyclic dependencies represents a distinct, verifiable capability inside Engineering Design & Architecture that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Clean Architecture, Acyclic Dependencies Principle.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Automated AST cycle checks enforce strict downward layering across core packages.
- **When to relax**: Apply proportionally — Verify concrete evidence for explicit module layering & acyclic dependencies rather than aspirational prose.

## References & Further Reading

- **[The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)** — Robert C. Martin (`article`, Dependency Rule & Component Boundaries)
  - *Why read:* Concise visual mental model for isolating pure domain logic from frameworks, UI, and storage.
  - *Agent research hint:* Evaluate `eng.ddd.modularity-and-layering` (internal-repo) against: Automated AST cycle checks enforce strict downward layering across core packages.
- **[Domain-Driven Design Reference](https://www.domainlanguage.com/ddd/reference/)** — Eric Evans (`guide`, Bounded Contexts & Ubiquitous Language)
  - *Why read:* Clarifies how naming, module boundaries, and contracts prevent model drift across teams.
  - *Agent research hint:* Inspect whether domain terminology matches consistently across code symbols, schemas, and docs.

## Best Practices

- Automated AST cycle checks enforce strict downward layering across core packages.

## Considerations

- Verify concrete evidence for explicit module layering & acyclic dependencies rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Map module import graph via AST analyzer
- Step 2: Break cycles by extracting pure shared contracts
