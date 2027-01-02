---
id: qual.testing.e2e-and-integration-coverage
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:qual.testing.e2e-and-integration-coverage"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Audits baseline end-to-end & integration test coverage."
  comprehensive: "Audits full end-to-end & integration test coverage with strict evidence verification."
persona:
  role: QA Automation Architect
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - QA Automation Architect
    - Testing Pyramid
docsToFollow:
  - CONTRIBUTING.md
  - docs/FRAMEWORK_ARCHITECTURE.md
slotAnchors:
  msp: At least one end-to-end smoke test covers the primary user workflow.
  benchmark: Multi-mode E2E tests cover CLI, HTTP APIs, mock endpoints, and packaging.
  aaa: Cross-OS E2E matrix with headless browser verification runs on every PR.
  low: Only isolated unit mocks exist with zero end-to-end execution checks.
  high: Automated E2E suite verifying every tier, runtime mode, and UI flow.
---

# End-to-End & Integration Test Coverage

## Summary

Evaluates end-to-end & integration test coverage within Automated Test Architecture & Coverage (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Multi-mode E2E tests cover CLI, HTTP APIs, mock endpoints, and packaging. Weak posture looks like: Only isolated unit mocks exist with zero end-to-end execution checks.

## Why It Matters

Meeting this bar strengthens automated test architecture & coverage outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because end-to-end & integration test coverage represents a distinct, verifiable capability inside Quality, Testing & Verification that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Testing Pyramid, Contract & Integration Testing.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Multi-mode E2E tests cover CLI, HTTP APIs, mock endpoints, and packaging.
- **When to relax**: Apply proportionally — Verify concrete evidence for end-to-end & integration test coverage rather than aspirational prose.

## References & Further Reading

- **[Software Engineering at Google — Testing Overview](https://abseil.io/resources/swe-book/html/ch11.html)** — Titus Winters, Tom Manshreck, Hyrum Wright (`book`, Ch. 11 Testing Overview)
  - *Why read:* Explains test sizes, flakiness budgets, and why testing public behavior beats brittle internal assertions.
  - *Agent research hint:* Evaluate `qual.testing.e2e-and-integration-coverage` (internal-repo) against: Multi-mode E2E tests cover CLI, HTTP APIs, mock endpoints, and packaging.
- **[DORA Capability: Continuous Integration](https://dora.dev/capabilities/continuous-integration/)** — Google Cloud / DORA (`guide`, Research & Capabilities)
  - *Why read:* Links automated build/test feedback loops directly to software delivery stability and speed.
  - *Agent research hint:* Verify every pull request triggers fast deterministic checks and that failures block bad merges.

## Best Practices

- Multi-mode E2E tests cover CLI, HTTP APIs, mock endpoints, and packaging.

## Considerations

- Verify concrete evidence for end-to-end & integration test coverage rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Add tests/e2e/ covering real CLI and HTTP endpoints
- Step 2: Gate PRs on E2E pass status in CI
