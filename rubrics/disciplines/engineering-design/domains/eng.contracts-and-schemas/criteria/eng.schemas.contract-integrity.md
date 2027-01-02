---
id: eng.schemas.contract-integrity
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: true
minRequiredScore: 8.0
evidenceSource: internal-repo
probeId: "probe:schema-contracts"
component: schema-contracts
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Verifies presence of rubric-pack and score-report JSON schemas and automated preset validation.
  comprehensive: Verifies formal Draft 2020-12 JSON schemas cover tiers, tierEvaluation, customComponents, and pass both positive preset checks and negative rejection fixtures.
persona:
  role: Data Contract Auditor
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - JSON Schema
    - Runtime Contract Assertions
docsToFollow:
  - rubrics/schema/rubric-pack.schema.json
  - rubrics/schema/score-report.schema.json
industryStandards:
  - JSON Schema Draft 2020-12
  - Design-by-Contract (DbC)
  - Consumer-Driven Contract Testing
slotAnchors:
  msp: Basic schema validation exists for primary configuration files.
  benchmark: Formal JSON schemas exist for inputs and outputs and are checked in unit tests.
  aaa: "Complete JSON schemas for Rubric Packs, Score Reports, and Plan Locks with 100% preset validation, live `$id` registry hosting, and negative schema-fuzz coverage."
  low: Unvalidated JSON files parsed with raw JSON.parse() and silent undefined errors.
  high: "rubrics/schema/*.schema.json paired with src/node/core/schema-validator.mjs verifying all 10 rubric slots and tier contracts."
---

# Formal Schema Definition & Automated Contract Validation

## Summary

Defines explicit, versioned schemas for key inputs, outputs, and configs and validates them automatically at boundaries.

## What It Means

Good: rubric packs, reports, and configs validate against JSON Schema Draft 2020-12 or equivalent validators in tests. Bad: consumers guess undocumented dict keys and crash with `KeyError`.

## Why It Matters

Prevents silent breaking changes across CLI, API, Web Console, and polyglot Python/Node consumers.

## Justification

Boundary bugs are the most expensive defects in multi-component systems; formal schemas catch them before merge.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in Design by Contract and JSON Schema Draft 2020-12 validation standards.
- **Pragmatic delivery**: Validate critical external/inter-process payloads strictly while allowing additive backward-compatible fields.
- **When to relax**: Internal local variables inside a single short function need types or clarity, not full JSON Schema files.

## References & Further Reading

- **[JSON Schema Specification](https://json-schema.org/specification)** — JSON Schema Org (`standard`, Draft 2020-12)
  - *Why read:* Authoritative standard for machine-readable data contracts.
  - *Agent research hint:* Locate schema files and verify CI runs validation on sample outputs.
- **[OpenAPI Specification](https://spec.openapis.org/oas/latest.html)** — OpenAPI Initiative (`standard`, API Contracts)
  - *Why read:* Industry standard for documenting and validating HTTP API contracts.
  - *Agent research hint:* Check whether API endpoints match their documented response schemas.

## Best Practices

- Maintain JSON schemas for both Rubric Packs and Score Reports and validate on every run.

## Considerations

- Ensure clear, actionable error messages with node paths on schema failure.

## Evaluation Methods

- Run validateRubricPack() across all preset and example packs.

## Improvement Playbook

- Step 1: Version formal JSON schemas for every rubric pack and report envelope
- Step 2: Validate every producer and consumer boundary deterministically
- Step 3: Fail CI immediately on unvalidated schema mutations
