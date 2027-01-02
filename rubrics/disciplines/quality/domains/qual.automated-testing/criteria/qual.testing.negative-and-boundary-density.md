---
id: qual.testing.negative-and-boundary-density
weight: 0.9
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:negative-test-density"
component: test-harness
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Inspects test suites for explicit rejection tests (invalid schemas, hardcoded API secrets, missing files, regression blockers).
  comprehensive: Quantifies adversarial/negative assertions across schema validation, secret rejection, plan-lock tampering, gatekeeper blocking, and trend degradation failures.
persona:
  role: "Adversarial & Negative Test Auditor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Boundary Value Testing
    - Fault Injection
    - Contract Rejection Verification
docsToFollow:
  - tests/node/schema-validator.test.mjs
  - tests/node/trend-analyzer.test.mjs
slotAnchors:
  msp: Primary functions return expected error codes or exceptions on invalid input.
  benchmark: Dedicated tests assert rejection of invalid schemas, failed gatekeepers, and degraded scores.
  aaa: High assertion density covering malformed schemas, hardcoded credentials, tampered plan-locks, missing parent attachment IDs, and extreme weight boundaries.
  low: Tests only run on the happy-path repo root and never assert that broken inputs fail.
  high: Explicit negative assertions in schema-validator, dotenv, adversarial-auditor, trend-analyzer, and plan-lock suites.
---

# Negative Failure Modes, Error Paths & Boundary Assertion Density

## Summary

Evaluates negative failure modes, error paths & boundary assertion density within Automated Test Architecture & Coverage (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Dedicated tests assert rejection of invalid schemas, failed gatekeepers, and degraded scores. Weak posture looks like: Tests only run on the happy-path repo root and never assert that broken inputs fail.

## Why It Matters

Meeting this bar strengthens automated test architecture & coverage outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because negative failure modes, error paths & boundary assertion density represents a distinct, verifiable capability inside Quality, Testing & Verification that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in OWASP Negative Testing Guidelines, Boundary Value Analysis (BVA).
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Test every failure path, malformed input, missing secret guard, and blocked gatekeeper alongside happy paths.
- **When to relax**: Apply proportionally — Happy-path-only tests hide silent pass-through bugs in governance gates.

## References & Further Reading

- **[Software Engineering at Google — Testing Overview](https://abseil.io/resources/swe-book/html/ch11.html)** — Titus Winters, Tom Manshreck, Hyrum Wright (`book`, Ch. 11 Testing Overview)
  - *Why read:* Explains test sizes, flakiness budgets, and why testing public behavior beats brittle internal assertions.
  - *Agent research hint:* Evaluate `qual.testing.negative-and-boundary-density` (internal-repo) against: Dedicated tests assert rejection of invalid schemas, failed gatekeepers, and degraded scores.
- **[DORA Capability: Continuous Integration](https://dora.dev/capabilities/continuous-integration/)** — Google Cloud / DORA (`guide`, Research & Capabilities)
  - *Why read:* Links automated build/test feedback loops directly to software delivery stability and speed.
  - *Agent research hint:* Verify every pull request triggers fast deterministic checks and that failures block bad merges.

## Best Practices

- Test every failure path, malformed input, missing secret guard, and blocked gatekeeper alongside happy paths.

## Considerations

- Happy-path-only tests hide silent pass-through bugs in governance gates.

## Evaluation Methods

- Scan test suite assertions for explicit failure/rejection/tamper test cases.

## Improvement Playbook

- Step 1: Enumerate error paths for malformed schemas, missing files, and leaked credentials
- Step 2: Assert explicit structured exceptions/exit codes on invalid inputs
- Step 3: Block score inflation when ungrounded evidence or cycles are injected
