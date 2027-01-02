---
id: quality
weight: 1.5
scope: core
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "VP of Quality Engineering & Verification Systems"
  personality: Skeptical of untested claims; demands fast, deterministic, automated proof across positive, negative, and chaotic inputs.
  expertise:
    - Zero-Flake Test Harnesses
    - Drift Detection
    - Mathematical Invariant Testing
    - Seeded Chaos Fuzzing
    - Static AST Analysis
docsToFollow:
  - AGENTS.md
  - docs/FRAMEWORK_ARCHITECTURE.md
domainIds:
  - qual.automated-testing
  - qual.drift-and-synchronization
  - qual.simulation-and-chaos
  - qual.static-analysis-and-types
industryStandards:
  - ISTQB Test Pyramid
  - IEEE 829 / Testing Standards
  - Hypothesis Property-Based Testing
  - McCabe Cyclomatic Complexity
---

# Quality, Testing & Verification

## Summary

Evaluates how reliably the repository proves its behavior through automated tests, static analysis, drift checks, and failure-mode verification rather than manual hope.

## What It Means

A high-quality repository catches regressions in seconds using behavior-focused tests, enforces types/lint rules consistently, and keeps docs, schemas, and version numbers synchronized. A weak one relies on brittle mocks, stale docs, and manual clicking before releases.

## Why It Matters

Reliable verification turns both human and agent changes from risky gambles into repeatable engineering steps. It reduces production incidents, speeds up PR review confidence, and eliminates wasted debugging cycles caused by silent version or doc drift.

## Justification

AI coding agents accelerate code volume dramatically; without trustworthy automated verification loops, higher velocity only produces defects faster. Quality criteria protect the signal-to-noise ratio of every check in the repository.

## Perspectives & Trade-offs

- **Canonical origin**: Reflects Google's Testing on the Toilet and SWE Book testing pyramid, DORA continuous-integration capabilities, and ISO/IEC 25010 functional suitability and reliability.
- **Pragmatic delivery**: Prioritize fast deterministic unit tests on core invariants plus a thin layer of realistic end-to-end behavior tests over chasing 100% line-coverage vanity numbers.
- **When to relax**: One-off research notebooks or visual spike branches may defer exhaustive E2E suites until behavior stabilizes into a maintained workflow.

## References & Further Reading

- **[Software Engineering at Google — Testing Overview](https://abseil.io/resources/swe-book/html/ch11.html)** — Titus Winters, Tom Manshreck, Hyrum Wright (`book`, Ch. 11 Testing Overview)
  - *Why read:* Explains test sizes, flakiness budgets, and why testing public behavior beats brittle internal assertions.
  - *Agent research hint:* Distinguish durable behavioral tests from temporary development scaffolding or over-mocked unit tests.
- **[DORA Capability: Continuous Integration](https://dora.dev/capabilities/continuous-integration/)** — Google Cloud / DORA (`guide`, Research & Capabilities)
  - *Why read:* Links automated build/test feedback loops directly to software delivery stability and speed.
  - *Agent research hint:* Verify every pull request triggers fast deterministic checks and that failures block bad merges.

## Best Practices

- Every core module must have dedicated unit and negative test coverage.
- Automated drift checks must verify version, preset, and plan-lock synchronization.
- Static analyzers and AST complexity linters must run deterministically in CI.

## Considerations

- Tests must run fast (< 3 seconds) so agents and developers run them before every commit.

## Evaluation Methods

- Automated Python & Node test suite execution
- Drift & plan-lock validator execution
- AST complexity & cycle analyzer inspection

## Improvement Playbook

- Step 1: Cover every core invariant with fast deterministic unit tests
- Step 2: Add negative boundary & seeded fuzz tests
- Step 3: Enforce drift/lint gates on every PR

## Action Item Templates

- [P0] Add seeded property/fuzz assertions in `tests/`
- [P1] Fail CI on lint/AST/drift regressions

## Agent Instructions

Identify untested failure paths, missing negative assertions, or slow/flaky steps and propose concrete test cases.
