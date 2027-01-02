---
id: qual.automated-testing
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: Principal Test Architect
  personality: Demands thorough positive, negative, and boundary test assertions across Python and JavaScript.
  expertise:
    - Unit Testing
    - Integration Testing
    - Negative Failure Cases
    - Self-Scoring Gate Tests
docsToFollow:
  - AGENTS.md
  - tests/python/test_repo_scoring.py
  - tests/run-all.mjs
categories:
  - id: qual.testing.unit-and-integration
    title: "Unit, Integration, Negative Cases & Rollup Verification"
    weight: 1.0
    tiers:
      - lite
      - standard
      - comprehensive
    origin: core
    persona:
      role: Test Suite Auditor
      personality: Checks that tests assert mathematical invariants and failure paths rather than trivial happy paths.
      expertise:
        - Assertion Density
        - "Edge-Case & Negative Verification"
        - Mathematical Invariants
    docsToFollow:
      - AGENTS.md
    bestPractices:
      - Maintain dedicated test files for every core subsystem in both Python and Node.js.
    considerations:
      - Ensure 0 failing tests is a strict gatekeeper.
    evaluationMethods:
      - "Inspect tests/python/, tests/unit/*.test.mjs, and test runner results"
    criteriaIds:
      - qual.testing.suite-completeness
      - qual.testing.rollup-math-invariants
      - qual.testing.negative-and-boundary-density
      - qual.testing.e2e-and-integration-coverage
      - qual.testing.behavioral-vs-ephemeral-tests
---

# Automated Test Architecture & Coverage

## Summary

Evaluates whether automated tests cover core invariants, boundary failures, and realistic end-to-end flows with durable behavior-focused assertions.

## What It Means

Strong suites catch broken user outcomes and scoring math bugs immediately without breaking every time an internal helper is renamed.

## Why It Matters

Gives humans and agents confidence to refactor and ship frequently without manual regression sweeps.

## Justification

High test counts filled with brittle implementation-coupled assertions slow development while still missing real bugs.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in the Google SWE Book testing pyramid and behavior-driven verification practices.
- **Pragmatic delivery**: Keep unit tests fast on math/edge cases, add concise E2E checks for critical flows, and prune ephemeral dev scaffolding.
- **When to relax**: Visual layout prototypes and one-off exploratory scripts may start with light smoke checks until behavior settles.

## References & Further Reading

- **[Software Engineering at Google — Ch. 11](https://abseil.io/resources/swe-book/html/ch11.html)** — Titus Winters et al. (`book`, Testing Overview)
  - *Why read:* Balances speed, realism, and maintainability across test sizes.
  - *Agent research hint:* Check for both unit invariant tests and end-to-end CLI/API behavior tests.
- **[Martin Fowler: Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html)** — Ham Vocke (`article`, Test Levels)
  - *Why read:* Clarifies how fast low-level tests complement fewer high-value integration tests.
  - *Agent research hint:* Inspect negative/boundary coverage and whether tests assert outcomes over internals.

## Best Practices

- Test rollup math, persona inheritance, schema validation, trend regression, compiler parity, and self-scoring gates.

## Considerations

- Zero external test runner bloat required; unittest and node:assert provide fast deterministic feedback.

## Evaluation Methods

- Execute Python unittest and npm test and inspect suite coverage
