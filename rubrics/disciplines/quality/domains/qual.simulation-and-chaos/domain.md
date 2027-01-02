---
id: qual.simulation-and-chaos
weight: 0.9
origin: core
tiers:
  - comprehensive
persona:
  role: "Simulation & Chaos Verification Engineer"
  personality: Loves trying to break scoring math with adversarial random topologies and tier-regression checks.
  expertise:
    - Seeded PRNG Property Fuzzing
    - Tier-Differentiation Regressions
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
  - docs/FRAMEWORK_ARCHITECTURE.md
categories:
  - id: qual.chaos.fuzz-and-regressions
    title: "Seeded Property Fuzzing & Tier Regressions"
    weight: 1.0
    tiers:
      - comprehensive
    origin: core
    persona:
      role: "Chaos & Regression Judge"
      personality: Verifies bounds, monotonicity, and cross-tier sensitivity under stress.
      expertise:
        - Property-Based Testing
        - Regression Locking
    docsToFollow:
      - tests/python/test_repo_scoring.py
      - tests/unit/structural-discipline.test.mjs
    bestPractices:
      - "Test 100+ randomized tree/score inputs per run and verify lite != standard != comprehensive depth sensitivity."
    considerations:
      - "Keep fuzz runs seeded so CI stays 100% deterministic."
    evaluationMethods:
      - Execute fuzz and regression suites
    criteriaIds:
      - qual.chaos.seeded-property-fuzzing
      - qual.chaos.regression-and-tier-differentiation
---

# Property Fuzzing & Regression Suites

## Summary

Checks whether the repo stress-tests invariants using deterministic fuzzing, adversarial inputs, and regression checks that differentiate maturity tiers.

## What It Means

Rather than testing only clean happy-path examples, simulation tests feed malformed configs, empty repos, and extreme scores to confirm stability.

## Why It Matters

Catches subtle score-inflation loopholes, NaN math bugs, and edge-case crashes before users hit them on messy real repos.

## Justification

Hand-picked sample inputs naturally mirror author assumptions and miss unexpected shapes in the wild.

## Perspectives & Trade-offs

- **Canonical origin**: Inspired by property-based testing (QuickCheck/Hypothesis) and controlled chaos/fault-injection engineering.
- **Pragmatic delivery**: Use seeded deterministic property tests so every discovered failure reproduces reliably in one command.
- **When to relax**: Static content websites with minimal logic need far less property fuzzing than calculation engines.

## References & Further Reading

- **[Principles of Chaos Engineering](https://principlesofchaos.org/)** — Chaos Engineering Community (`guide`, Hypothesize & Verify)
  - *Why read:* Introduces controlled adversarial testing to uncover systemic weaknesses early.
  - *Agent research hint:* Check whether tests vary inputs across extremes, empties, and corrupted state.
- **[Property-Based Testing with Hypothesis](https://hypothesis.readthedocs.io/en/latest/)** — David MacIver (`guide`, Invariants & Shrinking)
  - *Why read:* Shows how checking mathematical invariants catches edge cases hand tests miss.
  - *Agent research hint:* Look for seeded fuzz tests verifying monotonicity, bounds, and tier separation.

## Best Practices

- Seed PRNG property tests deterministically so failures reproduce identically in CI.
- Lock tier score/criterion differentiation in regression tests.

## Considerations

- Modeled on reference repositories chaos fuzzing discipline.

## Evaluation Methods

- Inspect fuzz suites and tier-differentiation regression tests
