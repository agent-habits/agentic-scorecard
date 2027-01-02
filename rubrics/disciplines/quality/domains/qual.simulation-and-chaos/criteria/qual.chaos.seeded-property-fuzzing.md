---
id: qual.chaos.seeded-property-fuzzing
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:chaos-property-fuzz"
component: test-harness
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Verifies presence and execution of deterministic seeded PRNG property fuzz tests exercising randomized weights and scores against [1, 10] bounds and percentage invariants."
persona:
  role: Property-Based Fuzzing Auditor
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Seeded PRNG Fuzzing
    - Mathematical Bounds Testing
docsToFollow:
  - tests/python/test_repo_scoring.py
  - docs/FRAMEWORK_ARCHITECTURE.md
slotAnchors:
  msp: Manual spot checks of unusual weight combinations.
  benchmark: Seeded PRNG property fuzz test in primary Python test suite verifying bounds across 100+ random topologies.
  aaa: Seeded property fuzz suites in both Python and Node plus monotonicity, gatekeeper-override, and mutation-testing harnesses.
  low: Only testing one static 24-criterion dataset with uniform 1.0 weights.
  high: "`random.Random(42)` fuzzing 100+ randomized rubric score topologies in `test_repo_scoring.py`."
---

# Seeded Property-Based Topology & Score Fuzzing

## Summary

Evaluates seeded property-based topology & score fuzzing within Property Fuzzing & Regression Suites (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Seeded PRNG property fuzz test in primary Python test suite verifying bounds across 100+ random topologies. Weak posture looks like: Only testing one static 24-criterion dataset with uniform 1.0 weights.

## Why It Matters

Meeting this bar strengthens property fuzzing & regression suites outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because seeded property-based topology & score fuzzing represents a distinct, verifiable capability inside Quality, Testing & Verification that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Hypothesis / QuickCheck Property-Based Testing, Seeded Deterministic Chaos Engineering.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Run 100+ randomized evaluations with pinned seeds in fast test runs.
- **When to relax**: Apply proportionally — Must never introduce flaky non-deterministic test runs.

## References & Further Reading

- **[Software Engineering at Google — Testing Overview](https://abseil.io/resources/swe-book/html/ch11.html)** — Titus Winters, Tom Manshreck, Hyrum Wright (`book`, Ch. 11 Testing Overview)
  - *Why read:* Explains test sizes, flakiness budgets, and why testing public behavior beats brittle internal assertions.
  - *Agent research hint:* Evaluate `qual.chaos.seeded-property-fuzzing` (internal-repo) against: Seeded PRNG property fuzz test in primary Python test suite verifying bounds across 100+ random topologies.
- **[DORA Capability: Continuous Integration](https://dora.dev/capabilities/continuous-integration/)** — Google Cloud / DORA (`guide`, Research & Capabilities)
  - *Why read:* Links automated build/test feedback loops directly to software delivery stability and speed.
  - *Agent research hint:* Verify every pull request triggers fast deterministic checks and that failures block bad merges.

## Best Practices

- Run 100+ randomized evaluations with pinned seeds in fast test runs.

## Considerations

- Must never introduce flaky non-deterministic test runs.

## Evaluation Methods

- Verify seeded PRNG property fuzz test coverage in Python and Node test harnesses.

## Improvement Playbook

- Step 1: Seed RNG deterministically (`seed=42`) to ensure reproducible fuzz runs
- Step 2: Generate random rubric weights, gatekeeper flags, and score matrices
- Step 3: Verify finite bounded outputs and tier invariants on 100+ topologies
