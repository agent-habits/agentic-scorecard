---
id: qual.chaos.regression-and-tier-differentiation
weight: 0.9
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:tier-regression"
component: core-engine-and-tests
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Verifies automated regression tests asserting `lite` < `standard` < `comprehensive` criterion counts and distinct composite scores across tiers."
persona:
  role: "Calibration & Regression Lock Assessor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Tier Differentiation
    - Calibration Sensitivity Tests
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - tests/python/test_repo_scoring.py
slotAnchors:
  msp: Multiple presets load without crashing.
  benchmark: Regression test verifies criterion count progression across all 3 tiers.
  aaa: "Automated regression tests assert distinct criterion sets, explicit `tierEvaluation` diffs, and score differentiation across all tiers in both Python and Node."
  low: "`lite`, `standard`, and `comprehensive` return identical scores and criterion sets due to stale fixture wiring."
  high: "`test_11_tier_differentiation_regression` enforcing strict `lite < standard < comprehensive` criteria and score divergence."
---

# Multi-Tier Sensitivity & Regression Locking

## Summary

Evaluates multi-tier sensitivity & regression locking within Property Fuzzing & Regression Suites (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Regression test verifies criterion count progression across all 3 tiers. Weak posture looks like: `lite`, `standard`, and `comprehensive` return identical scores and criterion sets due to stale fixture wiring.

## Why It Matters

Meeting this bar strengthens property fuzzing & regression suites outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because multi-tier sensitivity & regression locking represents a distinct, verifiable capability inside Quality, Testing & Verification that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Regression Test Locking, Multi-Tier Discrimination Calibration.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Assert strict monotonic criterion counts across `lite`, `standard`, and `comprehensive` and catch collapsed identical scores.
- **When to relax**: Apply proportionally — Ensures tier presets remain meaningfully distinct as rubrics evolve.

## References & Further Reading

- **[Software Engineering at Google — Testing Overview](https://abseil.io/resources/swe-book/html/ch11.html)** — Titus Winters, Tom Manshreck, Hyrum Wright (`book`, Ch. 11 Testing Overview)
  - *Why read:* Explains test sizes, flakiness budgets, and why testing public behavior beats brittle internal assertions.
  - *Agent research hint:* Evaluate `qual.chaos.regression-and-tier-differentiation` (internal-repo) against: Regression test verifies criterion count progression across all 3 tiers.
- **[DORA Capability: Continuous Integration](https://dora.dev/capabilities/continuous-integration/)** — Google Cloud / DORA (`guide`, Research & Capabilities)
  - *Why read:* Links automated build/test feedback loops directly to software delivery stability and speed.
  - *Agent research hint:* Verify every pull request triggers fast deterministic checks and that failures block bad merges.

## Best Practices

- Assert strict monotonic criterion counts across `lite`, `standard`, and `comprehensive` and catch collapsed identical scores.

## Considerations

- Ensures tier presets remain meaningfully distinct as rubrics evolve.

## Evaluation Methods

- Check tier differentiation regression tests in tests/python/ and tests/unit/.

## Improvement Playbook

- Step 1: Snapshot baseline expectations across `lite`, `standard`, and `comprehensive` profiles
- Step 2: Verify monotonic criterion counts (`9 < 38 < 60 < 93`) in CI
- Step 3: Alert if two distinct profiles converge or lose discriminating power
