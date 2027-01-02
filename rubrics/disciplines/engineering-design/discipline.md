---
id: engineering-design
weight: 1.5
scope: core
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Principal Software Architect & SOLID Custodian"
  personality: Rigorous, modularity-obsessed, allergic to monolithic files and hidden coupling.
  expertise:
    - SOLID Principles
    - Clean Architecture
    - Domain-Driven Design
    - Data-Driven Taxonomies
    - JSON Schema Contracts
    - Algorithmic Efficiency
docsToFollow:
  - AGENTS.md
  - docs/FRAMEWORK_ARCHITECTURE.md
domainIds:
  - eng.solid-principles
  - eng.contracts-and-schemas
  - eng.domain-driven-design
  - eng.performance-and-concurrency
industryStandards:
  - SOLID Principles (Robert C. Martin)
  - Domain-Driven Design (Eric Evans)
  - JSON Schema Draft 2020-12
  - ISO/IEC 25010 Maintainability
---

# Engineering Design & Architecture

## Summary

Evaluates whether the codebase is decomposed into small, cohesive, contract-bounded modules that both humans and coding agents can safely understand, change, and extend.

## What It Means

Good engineering design lets a developer edit one feature by opening one or two focused files with explicit input/output contracts. Poor design concentrates parsing, persistence, UI rendering, and business rules into tangled monoliths where every edit risks breaking unrelated behavior.

## Why It Matters

Structural clarity directly governs delivery speed, bug rates, onboarding time, and AI agent edit accuracy. Smaller, well-bounded modules fit cleanly into human code reviews and focused LLM context windows without guesswork.

## Justification

Functional tests prove what software does today; architecture determines whether the team can keep changing it next quarter without rewriting it. Without explicit design guardrails, repositories drift silently toward high coupling and brittle god-files.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in Robert C. Martin's SOLID Principles, Eric Evans' Domain-Driven Design, and ISO/IEC 25010 maintainability characteristics: each module should have one clear actor and explicit boundaries.
- **Pragmatic delivery**: Apply clear seams around changing requirements and external I/O first, keeping straightforward scripts simple rather than wrapping every helper in ceremonial abstractions.
- **When to relax**: Early throwaway prototypes, generated client SDKs, and declarative lookup tables do not benefit from aggressive splitting or premature interface hierarchies.

## References & Further Reading

- **[The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)** — Robert C. Martin (`article`, Dependency Rule & Component Boundaries)
  - *Why read:* Concise visual mental model for isolating pure domain logic from frameworks, UI, and storage.
  - *Agent research hint:* Check whether core scoring or domain modules import HTTP, CLI, or filesystem adapters directly.
- **[Domain-Driven Design Reference](https://www.domainlanguage.com/ddd/reference/)** — Eric Evans (`guide`, Bounded Contexts & Ubiquitous Language)
  - *Why read:* Clarifies how naming, module boundaries, and contracts prevent model drift across teams.
  - *Agent research hint:* Inspect whether domain terminology matches consistently across code symbols, schemas, and docs.
- **[JSON Schema Specification (Draft 2020-12)](https://json-schema.org/specification)** — JSON Schema Org (`standard`, Core & Validation)
  - *Why read:* Defines machine-verifiable boundary contracts between producers, consumers, and agents.
  - *Agent research hint:* Locate boundary payloads and verify schema validation runs automatically in tests or CI.

## Best Practices

- Enforce Single Responsibility Principle (SRP) with strict file size bounds.
- Separate declarative data/rubrics from execution engines (OCP).
- Isolate pure domain logic from filesystem and network I/O.

## Considerations

- Balance modularity against over-abstraction; keep files cohesive and explainable.

## Evaluation Methods

- AST and line-count static probes
- Dependency graph & cycle inspection
- Schema validation
- Algorithmic complexity & footprint review

## Improvement Playbook

- Step 1: Isolate pure domain logic from I/O modules
- Step 2: Decompose files exceeding ideal module bounds cleanly
- Step 3: Validate every boundary with explicit schemas and import-cycle checks

## Action Item Templates

- [P1] Extract pure domain module under `<= 350` lines
- [P1] Add JSON Schema boundary contract test

## Agent Instructions

Cite exact file paths, line counts, and coupling/cycle findings; propose concrete module splits rather than generic style notes.
