---
id: qual.testing.suite-completeness
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: true
minRequiredScore: 8.5
evidenceSource: internal-repo
probeId: "probe:automated-tests"
component: test-harness
tierEvaluation:
  lite: Verifies multiple automated test files exist in tests/ with zero-dependency runnable harnesses.
  standard: Verifies comprehensive deterministic test coverage across Python and Node unit suites executing cleanly under 3 seconds.
  comprehensive: Audits polyglot suite completeness, seeded chaos/fuzz testing coverage, negative test cases, and cross-runtime compiler parity.
persona:
  role: Automated Test Harness Judge
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Unit Testing
    - Fast Feedback Loops
    - Polyglot Verification
docsToFollow:
  - AGENTS.md
  - tests/python/test_repo_scoring.py
  - tests/run-all.mjs
industryStandards:
  - ISTQB Test Pyramid
  - Google Testing Blog Fast-Feedback Standard
  - Polyglot CI Matrix Verification
slotAnchors:
  msp: Basic automated test script exists and passes on main.
  benchmark: "Dedicated unit tests cover > 75% of core modules with clear positive and negative assertions."
  aaa: Comprehensive polyglot test suites + property fuzzing + mutation testing and multi-OS CI matrix passing in < 3s with zero skipped assertions.
  low: "No tests directory or a placeholder npm test script that echoes \"no tests\"."
  high: 16 Python unittest + fuzz tests and 16 Node modular suites executing in ~2 seconds total.
---

# Automated Test Suite Coverage & Execution Speed

## Summary

Ensures a fast, deterministic automated test suite covers core logic, integrations, and key user journeys with clear pass/fail execution.

## What It Means

Good: one command runs unit and integration suites reproducibly with zero skipped mystery failures. Bad: zero tests, or broken suites nobody runs before merging.

## Why It Matters

Provides the foundational safety net allowing both human engineers and coding agents to refactor safely.

## Justification

Without a reliable baseline suite, every change increases silent regression risk until users report failures.

## Perspectives & Trade-offs

- **Canonical origin**: Based on the Google SWE Book testing pyramid and DORA continuous-integration capabilities.
- **Pragmatic delivery**: Cover core invariants, error paths, and primary CLI/API entrypoints first before expanding into obscure permutations.
- **When to relax**: Spike branches or archived demos can omit exhaustive suites when clearly labeled non-production.

## References & Further Reading

- **[Software Engineering at Google — Ch. 11](https://abseil.io/resources/swe-book/html/ch11.html)** — Titus Winters et al. (`book`, Testing Overview)
  - *Why read:* Defines healthy test scope, determinism, and execution speed.
  - *Agent research hint:* Check test runner configuration, CI integration, and real assertion density.
- **[Martin Fowler: Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html)** — Ham Vocke (`article`, Balancing Test Levels)
  - *Why read:* Guides balancing fast unit checks with realistic end-to-end tests.
  - *Agent research hint:* Verify both unit math/logic tests and end-to-end workflows exist.

## Best Practices

- Cover every core module in src/python/agentic_scorecard/ and src/node/core/ with dedicated deterministic suites.

## Considerations

- Full deterministic suite should execute in < 3 seconds with 0 failures.

## Evaluation Methods

- Scan tests/python/ and tests/unit/ and verify execution breadth.

## Improvement Playbook

- Step 1: Map every core Python and JS module to a dedicated test file
- Step 2: Replace slow subprocess loops with fast in-memory fixtures
- Step 3: Enforce full suite execution (< 3s) as a required PR gatekeeper
