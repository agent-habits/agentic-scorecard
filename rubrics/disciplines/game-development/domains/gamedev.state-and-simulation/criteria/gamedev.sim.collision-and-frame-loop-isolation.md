---
id: gamedev.sim.collision-and-frame-loop-isolation
weight: 1.0
origin: extended
tiers:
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
  role: "Game Loop & Physics Engineer"
  personality: Zero frame-rate-dependent physics bugs or DOM coupling inside simulation ticks.
  expertise:
    - "Collision Integrity & Frame-Loop Isolation"
    - Game Engineering Governance
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
  - examples/game-and-interactive-app/README.md
slotAnchors:
  msp: Simulation step runs independently of render callbacks with consistent collision rules.
  benchmark: Fixed-timestep accumulator and clamped dt prevent tunneling across refresh rates.
  aaa: "100% headless tick suite tests collision edge cases at 30/60/144 Hz equivalents."
  low: Business logic mutates DOM elements inside variable-dt render callbacks.
  high: Pure tick(state, input, dt) kernel separated cleanly from renderer modules.
---

# Collision Integrity & Frame-Loop Isolation

## Summary

Evaluates collision integrity & frame-loop isolation within Deterministic Simulation, State Machines & Loop Isolation (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Fixed-timestep accumulator and clamped dt prevent tunneling across refresh rates. Weak posture looks like: Business logic mutates DOM elements inside variable-dt render callbacks.

## Why It Matters

Meeting this bar strengthens deterministic simulation, state machines & loop isolation outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because collision integrity & frame-loop isolation represents a distinct, verifiable capability inside Game Development, Simulation, Editors & Asset Pipelines that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Fixed-Timestep Accumulator Pattern, Headless Simulation Testability.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Separate fixed-timestep simulation updates from requestAnimationFrame and DOM/canvas rendering.
- **When to relax**: Apply proportionally — Headless simulation enables fast Node/Python regression testing without a browser.

## References & Further Reading

- **[Game Programming Patterns](https://gameprogrammingpatterns.com/contents.html)** — Robert Nystrom (`book`, Architecture & Decoupling)
  - *Why read:* Practical engineering blueprint for maintainable simulation and tool code.
  - *Agent research hint:* Evaluate `gamedev.sim.collision-and-frame-loop-isolation` (internal-repo) against: Fixed-timestep accumulator and clamped dt prevent tunneling across refresh rates.
- **[Fix Your Timestep](https://gafferongames.com/post/fix_your_timestep/)** — Glenn Fiedler (`article`, Deterministic Simulation)
  - *Why read:* Seminal explanation of frame-rate-independent physics and state updates.
  - *Agent research hint:* Verify deterministic state updates and clean asset/save versioning.

## Best Practices

- Separate fixed-timestep simulation updates from requestAnimationFrame and DOM/canvas rendering.

## Considerations

- Headless simulation enables fast Node/Python regression testing without a browser.

## Evaluation Methods

- Check engine loop, collision checks, and DOM/canvas imports inside simulation modules.

## Improvement Playbook

- Step 1: Extract pure tick and collision handlers free of DOM/canvas calls
- Step 2: Add variable-refresh-rate collision invariant tests in CI
