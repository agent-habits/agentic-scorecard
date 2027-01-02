---
id: eng.domain-driven-design
weight: 0.9
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: Domain-Driven Design Architect
  personality: Champions crystal-clear ubiquitous language and clean separation between domain rules and adapters.
  expertise:
    - Bounded Contexts
    - Ubiquitous Language
    - Pure Domain Core vs. Infrastructure
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: eng.ddd.context-and-purity
    title: "Ubiquitous Language & Pure Core Isolation"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: "DDD Context & Purity Assessor"
      personality: Scrutinizes naming consistency and separation of pure business math from I/O.
      expertise:
        - Ubiquitous Language
        - Functional Core Imperative Shell
    docsToFollow:
      - docs/FRAMEWORK_ARCHITECTURE.md
    bestPractices:
      - Enforce shared vocabulary across Python and Node engines and isolate pure computation.
    considerations:
      - Helps both humans and AI agents reason accurately across files.
    evaluationMethods:
      - Cross-check core terminology and pure module side-effect freedom
    criteriaIds:
      - eng.ddd.bounded-contexts-and-language
      - eng.ddd.pure-core-vs-io-isolation
      - eng.ddd.modularity-and-layering
---

# Bounded Contexts & Domain Purity

## Summary

Assesses whether pure domain logic is cleanly separated from I/O, named in clear shared language, and organized into understandable architectural layers.

## What It Means

Core scoring formulas and policy rules should run directly in memory without launching HTTP servers or touching live databases.

## Why It Matters

Makes business logic fast to test, easy to reason about, and portable across CLI, API, and browser environments.

## Justification

Mixing filesystem, HTTP, and domain math inside one function makes deterministic verification slow and brittle.

## Perspectives & Trade-offs

- **Canonical origin**: Based on Eric Evans' Domain-Driven Design and Alistair Cockburn's Hexagonal (Ports & Adapters) Architecture.
- **Pragmatic delivery**: Isolate pure calculators first and keep simple glue layers thin without inventing unnecessary abstract repositories.
- **When to relax**: Tiny single-file utilities under ~100 lines can stay straightforward until I/O complexity grows.

## References & Further Reading

- **[Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/)** — Alistair Cockburn (`article`, Ports and Adapters)
  - *Why read:* Explains isolating core logic from UI, CLI, and storage adapters.
  - *Agent research hint:* Trace imports to verify core domain modules stay free of server/UI coupling.
- **[DDD Reference](https://www.domainlanguage.com/ddd/reference/)** — Eric Evans (`guide`, Ubiquitous Language)
  - *Why read:* Shows how consistent vocabulary aligns code, docs, and human governance.
  - *Agent research hint:* Check if key concepts keep identical names across APIs, rubrics, and UI.

## Best Practices

- Define canonical terminology (`Discipline`, `Domain`, `Category`, `Criterion`, `Gatekeeper`, `Tier`) consistently across code and docs.
- Keep domain rollup pure from infrastructure side effects.

## Considerations

- Domain boundaries prevent leakage between static probes, LLM HTTP clients, and reporting templates.

## Evaluation Methods

- Terminology glossary alignment
- Domain vs. adapter boundary inspection
