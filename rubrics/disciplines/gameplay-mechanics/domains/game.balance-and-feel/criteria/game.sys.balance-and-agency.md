---
id: game.sys.balance-and-agency
weight: 1.0
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:domain-catalog-coverage"
component: extended-gameplay
tierEvaluation:
  lite: Verifies baseline gameplay balance guidelines and playable solvability contract.
  standard: "Verifies mathematical balance budgets (`9.0 ES`) and automated solver test harnesses."
  comprehensive: Audits deterministic solvers paired with Monte Carlo / chaos simulation stress suites across edge-case topologies.
persona:
  role: "Principal Gameplay & Balance Assessor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Game Balance Ledgers
    - Kishōtenketsu Level Design
    - Tactile Juice
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
  - examples/game-and-interactive-app/README.md
slotAnchors:
  msp: Core game loop is playable and solvable without softlocks or crashes.
  benchmark: Automated solvability/balance tests verify levels and character/item budgets.
  aaa: Full mathematical balance ledger, 100-cycle chaos fuzzing, Kishōtenketsu pacing calibration, and rich tactile/acoustic juice.
  low: Linear keyhole fetch chores with uncalibrated random stats and broken collisions.
  high: "`9.0 ES` character linter + BFS solvability validator + pitch-jittered procedural audio."
---

# Mathematical Balance Verification, Agency & Tactile Feel Blueprint

## Summary

Evaluates mathematical balance verification, agency & tactile feel blueprint within Mathematical Balance, Pacing & Tactile Game Feel (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Automated solvability/balance tests verify levels and character/item budgets. Weak posture looks like: Linear keyhole fetch chores with uncalibrated random stats and broken collisions.

## Why It Matters

Meeting this bar strengthens mathematical balance, pacing & tactile game feel outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because mathematical balance verification, agency & tactile feel blueprint represents a distinct, verifiable capability inside Gameplay Mechanics, Balance & Spatial Design that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Raph Koster Theory of Fun, Jesse Schell Art of Game Design.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Enforce zero-bypass gating, mathematical budget linters, and meaningful player decision forks.
- **When to relax**: Apply proportionally — Can be selected via `--disciplines gameplay-mechanics` for any interactive game repo.

## References & Further Reading

- **[Game Programming Patterns](https://gameprogrammingpatterns.com/contents.html)** — Robert Nystrom (`book`, Game Loop, State & Data Locality)
  - *Why read:* Free classic covering maintainable game architecture patterns.
  - *Agent research hint:* Evaluate `game.sys.balance-and-agency` (internal-repo) against: Automated solvability/balance tests verify levels and character/item budgets.
- **[GDC Vault — Game Design Talks](https://www.gdcvault.com/)** — Informa / GDC (`guide`, Systems & Balance)
  - *Why read:* Primary industry archive for systems tuning, pacing, and level design lessons.
  - *Agent research hint:* Check whether gameplay parameters live in structured data files rather than scattered constants.

## Best Practices

- Enforce zero-bypass gating, mathematical budget linters, and meaningful player decision forks.

## Considerations

- Can be selected via `--disciplines gameplay-mechanics` for any interactive game repo.

## Evaluation Methods

- Verify gameplay rubric templates and solver/balance probes.

## Improvement Playbook

- Step 1: Model resource curves, damage/cost ratios, and budget bounds explicitly
- Step 2: Add automated headless solvers or Monte Carlo sweeps detecting dominant degenerate loops
- Step 3: Ensure every turn/level offers meaningful trade-offs rather than forced linear chores
