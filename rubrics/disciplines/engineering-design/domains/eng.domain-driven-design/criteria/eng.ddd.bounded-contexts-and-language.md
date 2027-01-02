---
id: eng.ddd.bounded-contexts-and-language
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ddd-ubiquitous-language"
component: framework-terminology
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies canonical 4-level terminology (`discipline`, `domain`, `category`, `criterion`) and JSON keys align across Python, Node, and architecture docs."
  comprehensive: "Audits terminology parity across `rubrics/source/`, `src/python/agentic_scorecard/`, `src/node/core/`, schemas, and reports, flagging any drifted field names or legacy aliases."
persona:
  role: Ubiquitous Language Custodian
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Bounded Contexts
    - Semantic Schema Alignment
    - Polyglot API Design
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - rubrics/schema/rubric-pack.schema.json
slotAnchors:
  msp: Primary domain concepts are named clearly in README and code.
  benchmark: Consistent 4-level hierarchy naming across Python and Node modules.
  aaa: Unbroken ubiquitous language across source Markdown docs, schemas, Python engine, Node companion, CLI outputs, and UI dashboards with automated drift checks.
  low: "Mixed terms (\"pillar\", \"metric\", \"check\", \"rule\") referring ambiguously to the same hierarchy level across modules."
  high: "Identical `discipline -> domain -> category -> criterion` keys across schemas, Markdown specs, Python dicts, and JS objects."
---

# Ubiquitous Language & Cross-Runtime Naming Alignment

## Summary

Evaluates ubiquitous language & cross-runtime naming alignment within Bounded Contexts & Domain Purity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Consistent 4-level hierarchy naming across Python and Node modules. Weak posture looks like: Mixed terms ("pillar", "metric", "check", "rule") referring ambiguously to the same hierarchy level across modules.

## Why It Matters

Meeting this bar strengthens bounded contexts & domain purity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because ubiquitous language & cross-runtime naming alignment represents a distinct, verifiable capability inside Engineering Design & Architecture that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Eric Evans Domain-Driven Design (Ubiquitous Language), Bounded Context Mapping.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Use identical domain nouns and camelCase JSON payload keys across Python and JavaScript outputs.
- **When to relax**: Apply proportionally — Eliminate synonym sprawl where one module calls a node a "dimension" and another calls it a "pillar".

## References & Further Reading

- **[The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)** — Robert C. Martin (`article`, Dependency Rule & Component Boundaries)
  - *Why read:* Concise visual mental model for isolating pure domain logic from frameworks, UI, and storage.
  - *Agent research hint:* Evaluate `eng.ddd.bounded-contexts-and-language` (internal-repo) against: Consistent 4-level hierarchy naming across Python and Node modules.
- **[Domain-Driven Design Reference](https://www.domainlanguage.com/ddd/reference/)** — Eric Evans (`guide`, Bounded Contexts & Ubiquitous Language)
  - *Why read:* Clarifies how naming, module boundaries, and contracts prevent model drift across teams.
  - *Agent research hint:* Inspect whether domain terminology matches consistently across code symbols, schemas, and docs.

## Best Practices

- Use identical domain nouns and camelCase JSON payload keys across Python and JavaScript outputs.

## Considerations

- Eliminate synonym sprawl where one module calls a node a "dimension" and another calls it a "pillar".

## Evaluation Methods

- Compare emitted report schemas and core architecture terminology.

## Improvement Playbook

- Step 1: Freeze canonical hierarchy nouns in shared glossary & schemas
- Step 2: Align snake_case/camelCase boundary mappers across Python and Node
- Step 3: Add drift assertions verifying identical output keys across runtimes
