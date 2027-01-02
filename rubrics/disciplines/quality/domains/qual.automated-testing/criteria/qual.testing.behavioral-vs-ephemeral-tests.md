---
id: qual.testing.behavioral-vs-ephemeral-tests
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.5
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: false
verificationTracks:
  - static
  - adversarial
probeId: "probe:behavioral-vs-ephemeral-tests"
component: core-engine-and-presets
tierEvaluation:
  standard: Distinguish durable behavioral/integration/E2E tests from mock-heavy unit scaffolding.
  comprehensive: Verify core product contracts stay protected without hundreds of brittle ephemeral tests.
persona:
  role: "Behavioral Testing & Signal Architect"
  personality: Pragmatic, valuing durable user-facing confidence over raw test count inflation.
  expertise:
    - "Behavioral & Contract Testing"
    - End-to-End Verification
    - "Test Suite Pruning & Hygiene"
docsToFollow:
  - AGENTS.md
  - tests/run-all.mjs
parameters:
  - key: minBehavioralRatioPct
    label: Target behavioral/E2E test share
    default: 25
    unit: "%"
    min: 5
    max: 90
    step: 5
    rationale: "At least ~25% durable integration/E2E behavioral tests keeps refactors anchored to user outcomes."
  - key: maxMockDensityPerFile
    label: Max average mocks per test file
    default: 4.0
    unit: mocks/file
    min: 0.5
    max: 20.0
    step: 0.5
    rationale: Above ~4 mocks/file, tests often verify private call wiring rather than observable behavior.
industryStandards:
  - "Kent C. Dodds Testing Trophy & Behavioral Testing"
  - Martin Fowler Practical Test Pyramid
  - Behavior-Driven System Contract Verification
slotAnchors:
  low: Hundreds of brittle mock-heavy tests break on every refactor while real user flows go untested.
  msp: Core workflows have basic behavioral/integration checks alongside targeted unit guides.
  benchmark: Balanced test portfolio where durable system/product tests anchor behavior and refactors stay safe.
  high: Lean, fast, refactor-resilient suite protecting public contracts with minimal ephemeral test drag.
  aaa: Reference-grade behavioral test pyramid verified across releases with near-zero false-positive flake.
---

# Durable Behavioral & System Tests vs Ephemeral Test Bloat

## Summary

Distinguishes durable product/system behavioral tests from temporary development scaffolding so suites protect real expectations without brittle bloat.

## What It Means

Good: tests assert observable outcomes ('config preset overrides reference score and reports provenance') that remain true across refactors. Bad: hundreds of brittle tests asserting exact private helper calls or frozen dev snapshots.

## Why It Matters

Keeps test maintenance low and stops suites from breaking on every harmless internal cleanup.

## Justification

Over-testing ephemeral implementation details teaches teams to ignore or delete tests rather than trust them.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in Google SWE Book guidance ('test behavior, not implementation') and Kent C. Dodds' Trophy model.
- **Pragmatic delivery**: Use small TDD tests while building, then promote/retain durable behavioral contracts while pruning throwaway scaffolding.
- **When to relax**: Low-level mathematical kernels or wire-protocol encoders legitimately keep exact edge-case unit tests permanently.

## References & Further Reading

- **[Software Engineering at Google — Ch. 12 Unit Testing](https://abseil.io/resources/swe-book/html/ch12.html)** — Titus Winters et al. (`book`, Test Behaviors)
  - *Why read:* Canonical explanation of why testing public behavior outlasts mock-heavy tests.
  - *Agent research hint:* Inspect tests for excessive mocking of internals versus observable contract checks.
- **[Testing Implementation Details](https://kentcdodds.com/blog/testing-implementation-details)** — Kent C. Dodds (`article`, False Positives & Refactoring)
  - *Why read:* Practical examples showing how fragile assertions break during safe refactors.
  - *Agent research hint:* Identify durable E2E/behavioral tests vs temporary scaffolding.

## Best Practices

- Keep durable system, API, and user-behavior tests that survive internal refactors.
- Treat temporary TDD scaffolds as lightweight guides and prune redundant mock-coupled tests once behavior is covered.

## Considerations

- Quality of behavioral signal matters more than sheer test count.

## Evaluation Methods

- Inspect test directories for integration/E2E/contract suites vs mock-coupled unit test density.

## Improvement Playbook

- Step 1: Anchor core product flows with durable integration, API, or E2E behavioral tests
- Step 2: Reduce over-mocking by asserting observable inputs, outputs, and contracts
- Step 3: Periodically prune temporary scaffolding tests once durable behavior coverage is in place

## 1–10 Enablement Guide

- **1**: No reliable tests, or only brittle tests locked to internal private details that constantly break. | *Evidence:* Zero behavioral/integration test files or failing suites. | *How-to:* Write one end-to-end smoke test covering the repository's primary user workflow.
- **2**: Ad-hoc developer checks exist, mostly mocking everything rather than exercising real behavior. | *Evidence:* High mock density with zero integration/CLI/API tests. | *How-to:* Replace one heavily mocked test with a real in-process integration check.
- **3**: Temporary TDD unit tests help during coding, though few product-level contracts are asserted. | *Evidence:* Unit tests present; missing E2E or contract verification. | *How-to:* Promote the most critical user journey into a durable behavioral test.
- **4**: Some integration checks exist, but redundant ephemeral tests still slow maintenance. | *Evidence:* Mix of integration tests and overlapping micro-unit files. | *How-to:* Group tests clearly into durable behavioral suites vs quick developer checks.
- **5**: Core workflows have basic behavioral/integration checks alongside targeted unit guides. | *Evidence:* Dedicated integration/E2E tests protect primary features. | *How-to:* Document which tests are durable contracts vs temporary dev scaffolds.
- **6**: Refactors rarely break unrelated tests because assertions focus on observable outputs and contracts. | *Evidence:* Low mock coupling and clean separation of unit vs system tests. | *How-to:* Review PRs to ensure new tests verify behavior rather than implementation steps.
- **7**: Balanced test portfolio where durable system/product tests anchor behavior and refactors stay safe. | *Evidence:* API, CLI, and E2E suites cover real user outcomes alongside lean unit checks. | *How-to:* Regularly prune duplicate or obsolete tests that no longer guard unique behavior.
- **8**: Lean, fast, refactor-resilient suite protecting public contracts with minimal ephemeral test drag. | *Evidence:* Fast CI runtime, low flake rate, and strong defect-escape protection. | *How-to:* Track test duration and flake rate to retire noisy low-value tests early.
- **9**: Living behavioral specs serve simultaneously as executable documentation and regression protection. | *Evidence:* Readable scenario tests map cleanly to product promises and user flows. | *How-to:* Pair every major feature release with a concise behavioral scenario check.
- **10**: Reference-grade behavioral test pyramid verified across releases with near-zero false-positive flake. | *Evidence:* Sustained high signal-to-noise ratio and verified refactor safety across releases. | *How-to:* Share your test-tiering guide so contributors keep suites fast and durable.
