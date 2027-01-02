---
id: game.prog.mastery-rewards-and-replayability
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:domain-catalog-coverage"
component: extended-gameplay
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: Audits post-clear mastery incentives (par medals, optional challenges, unlockable cosmetics, codex entries, or speedrun/replay loops).
persona:
  role: "Meta-Progression & Replayability Architect"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Mastery Tiering (Bronze/Silver/Gold)
    - "Codex & Cosmetic Unlockables"
    - Intrinsic Replayability Loops
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
  - examples/game-and-interactive-app/README.md
slotAnchors:
  msp: Completed stages record basic clear state or personal best scores locally.
  benchmark: Tiered mastery targets (par/time/medals) and optional replay objectives encourage return runs.
  aaa: Cohesive medal matrix, unlockable cosmetics/codex, ghost/replay comparisons, and zero dark-pattern retention hooks.
  low: No completion tracking or post-clear incentive, or manipulative FOMO grind loops.
  high: Schema-versioned mastery medals, personal bests, and optional collectible/codex milestones verified in tests.
---

# Mastery Rewards, Tiered Medals, Cosmetics & Codex Replayability

## Summary

Evaluates mastery rewards, tiered medals, cosmetics & codex replayability within Progression Pacing & Save Integrity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Tiered mastery targets (par/time/medals) and optional replay objectives encourage return runs. Weak posture looks like: No completion tracking or post-clear incentive, or manipulative FOMO grind loops.

## Why It Matters

Meeting this bar strengthens progression pacing & save integrity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because mastery rewards, tiered medals, cosmetics & codex replayability represents a distinct, verifiable capability inside Gameplay Mechanics, Balance & Spatial Design that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Intrinsic Mastery Loop & Ethical Retention Design, Deterministic Personal-Best & Achievement Persistence.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Keep mastery rewards intrinsically tied to skill, curiosity, or self-expression without predatory FOMO timers.
- **When to relax**: Apply proportionally — Avoid pay-to-win or manipulative streak penalties; reward return play through clean discovery and craft.

## References & Further Reading

- **[Game Programming Patterns](https://gameprogrammingpatterns.com/contents.html)** — Robert Nystrom (`book`, Game Loop, State & Data Locality)
  - *Why read:* Free classic covering maintainable game architecture patterns.
  - *Agent research hint:* Evaluate `game.prog.mastery-rewards-and-replayability` (internal-repo) against: Tiered mastery targets (par/time/medals) and optional replay objectives encourage return runs.
- **[GDC Vault — Game Design Talks](https://www.gdcvault.com/)** — Informa / GDC (`guide`, Systems & Balance)
  - *Why read:* Primary industry archive for systems tuning, pacing, and level design lessons.
  - *Agent research hint:* Check whether gameplay parameters live in structured data files rather than scattered constants.

## Best Practices

- Keep mastery rewards intrinsically tied to skill, curiosity, or self-expression without predatory FOMO timers.
- Persist personal bests, medals, and unlocked codex entries cleanly across sessions with schema versioning.

## Considerations

- Avoid pay-to-win or manipulative streak penalties; reward return play through clean discovery and craft.

## Evaluation Methods

- Inspect medal/par threshold schemas, unlockables/cosmetics catalogs, and persistent best-score tracking.

## Improvement Playbook

- Step 1: Define tiered par/mastery thresholds per stage or challenge
- Step 2: Add non-punitive collectible/codex or cosmetic milestones persisted cleanly
- Step 3: Cover medal upgrade and persistence migrations in automated unit tests
