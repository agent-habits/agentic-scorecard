---
id: gamedev.sim.deterministic-fsm-and-prng-replay
weight: 1.0
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:game-development-catalog"
component: extended-gamedev
tierEvaluation:
  lite: Verifies baseline structural existence and non-crashing defaults.
  standard: Checks deterministic tests, validation hooks, and safe runtime separation.
  comprehensive: Audits full automated CI enforcement, checksums, fault recovery, and zero-drift guarantees.
persona:
  role: Game Simulation Engineer
  personality: Every gameplay run reproduces identically from a seed and input log.
  expertise:
    - "Deterministic State Machines & Seeded PRNG Replay"
    - Game Engineering Governance
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
  - examples/game-and-interactive-app/README.md
slotAnchors:
  msp: Game state uses explicit states with no unseeded randomness crashing replays.
  benchmark: Seeded PRNG and input-log replay tests verify identical final state snapshots.
  aaa: CI replays golden input logs across platforms asserting bit-for-bit state checksums.
  low: Core logic calls Date.now() or Math.random() directly with ad-hoc mutable flags.
  high: Pure seeded FSM with automated replay checksum tests executed in CI.
---

# Deterministic State Machines & Seeded PRNG Replay

## Summary

Evaluates deterministic state machines & seeded prng replay within Deterministic Simulation, State Machines & Loop Isolation (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Seeded PRNG and input-log replay tests verify identical final state snapshots. Weak posture looks like: Core logic calls Date.now() or Math.random() directly with ad-hoc mutable flags.

## Why It Matters

Meeting this bar strengthens deterministic simulation, state machines & loop isolation outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because deterministic state machines & seeded prng replay represents a distinct, verifiable capability inside Game Development, Simulation, Editors & Asset Pipelines that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Deterministic Lockstep Replay Verification, Finite State Machine Modeling.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Seeded PRNG and finite-state transitions remain pure and serializable without wall-clock randomness.
- **When to relax**: Apply proportionally — Deterministic simulation replays catch regressions faster than manual playtesting.

## References & Further Reading

- **[Game Programming Patterns](https://gameprogrammingpatterns.com/contents.html)** — Robert Nystrom (`book`, Architecture & Decoupling)
  - *Why read:* Practical engineering blueprint for maintainable simulation and tool code.
  - *Agent research hint:* Evaluate `gamedev.sim.deterministic-fsm-and-prng-replay` (internal-repo) against: Seeded PRNG and input-log replay tests verify identical final state snapshots.
- **[Fix Your Timestep](https://gafferongames.com/post/fix_your_timestep/)** — Glenn Fiedler (`article`, Deterministic Simulation)
  - *Why read:* Seminal explanation of frame-rate-independent physics and state updates.
  - *Agent research hint:* Verify deterministic state updates and clean asset/save versioning.

## Best Practices

- Seeded PRNG and finite-state transitions remain pure and serializable without wall-clock randomness.

## Considerations

- Deterministic simulation replays catch regressions faster than manual playtesting.

## Evaluation Methods

- Inspect PRNG seeding, replay logs, and FSM transition tests.

## Improvement Playbook

- Step 1: Route all randomness through an injectable seeded PRNG
- Step 2: Capture input logs and assert deterministic state checksums in unit tests
