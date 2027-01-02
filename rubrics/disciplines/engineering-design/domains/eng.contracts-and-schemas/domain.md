---
id: eng.contracts-and-schemas
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: "Schema & Dependency Governance Architect"
  personality: Strict enforcer of data contracts and zero-bloat dependencies.
  expertise:
    - JSON Schema Draft 2020-12
    - Supply-Chain Minimalism
    - Contract Validation
docsToFollow:
  - rubrics/schema/rubric-pack.schema.json
  - rubrics/schema/score-report.schema.json
categories:
  - id: eng.schemas.validation-and-purity
    title: "Schema Validation & Runtime Purity"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: "Contract & Runtime Purity Verifier"
      personality: Uncompromising on malformed payloads and dependency bloat.
      expertise:
        - Schema Validation
        - "Zero-Dependency Python Stdlib & Node.js ESM"
    docsToFollow:
      - rubrics/schema/rubric-pack.schema.json
    bestPractices:
      - Every compiled preset and generated report must pass schema validation.
    considerations:
      - Check both positive and negative schema test cases including tierEvaluation and extension metadata.
    evaluationMethods:
      - Automated schema validation probe
    criteriaIds:
      - eng.schemas.contract-integrity
      - eng.schemas.zero-dependency-purity
      - eng.schemas.fail-safe-error-contracts
      - eng.schemas.zero-cdn-offline-purity
      - eng.cs.parser-and-boundary-grammar-safety
---

# Formal Schemas & Dependency Hygiene

## Summary

Verifies that inputs, outputs, configs, and bundled assets obey explicit machine-checked schemas with safe error contracts and minimal external dependencies.

## What It Means

Good contracts fail loudly with clear messages when a payload is malformed instead of crashing three layers deep or silently producing wrong numbers.

## Why It Matters

Prevents silent integration breaks across CLI, API, UI, and polyglot implementations while eliminating fragile runtime dependency chains.

## Justification

Implicit dictionary shapes drift invisibly whenever two modules or languages evolve independently.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in Design by Contract (Bertrand Meyer), JSON Schema Draft 2020-12, and Twelve-Factor explicit dependency isolation.
- **Pragmatic delivery**: Validate strictly at system boundaries (CLI, HTTP, disk load, external feeds) and keep internal pure helpers lightweight.
- **When to relax**: Internal private helper functions sharing an already-validated in-memory struct do not need redundant schema re-validation.

## References & Further Reading

- **[JSON Schema Validation](https://json-schema.org/understanding-json-schema)** — JSON Schema Org (`standard`, Validation Vocabulary)
  - *Why read:* Clear guide to declaring required fields, types, and bounds at boundaries.
  - *Agent research hint:* Match boundary JSON/YAML artifacts against declared schema definitions.
- **[Twelve-Factor App: Dependencies](https://12factor.net/dependencies)** — Adam Wiggins (`guide`, II. Dependencies)
  - *Why read:* Explains why explicit, isolated dependencies improve portability and security.
  - *Agent research hint:* Audit manifests for unpinned or unnecessary runtime dependencies and CDN links.

## Best Practices

- Validate all inputs and outputs against formal schemas.
- Minimize external runtime dependencies.

## Considerations

- Zero runtime dependencies eliminates CVE churn and install friction.

## Evaluation Methods

- Schema validator execution
- package.json and pyproject.toml dependency audit
