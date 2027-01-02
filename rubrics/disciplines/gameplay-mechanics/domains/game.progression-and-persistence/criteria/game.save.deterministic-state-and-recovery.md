---
id: game.save.deterministic-state-and-recovery
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:game.save.deterministic-state-and-recovery"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full deterministic save state & corruption recovery with strict evidence verification."
persona:
  role: Game Persistence Engineer
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Game Persistence Engineer
    - Game State Persistence
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
slotAnchors:
  msp: Save files serialize deterministically and load cleanly.
  benchmark: Versioned save schemas handle migrations and corrupted-save fallback safely.
  aaa: Automated fuzz tests validate save/load integrity across version upgrades.
  low: Unversioned fragile save blobs crash on minor schema updates.
  high: Schema-versioned deterministic serialization with tested rollback.
---

# Deterministic Save State & Corruption Recovery

## Summary

Evaluates deterministic save state & corruption recovery within Progression Pacing & Save Integrity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Versioned save schemas handle migrations and corrupted-save fallback safely. Weak posture looks like: Unversioned fragile save blobs crash on minor schema updates.

## Why It Matters

Meeting this bar strengthens progression pacing & save integrity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because deterministic save state & corruption recovery represents a distinct, verifiable capability inside Gameplay Mechanics, Balance & Spatial Design that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Game State Persistence, Schema Versioning.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Versioned save schemas handle migrations and corrupted-save fallback safely.
- **When to relax**: Apply proportionally — Verify concrete evidence for deterministic save state & corruption recovery rather than aspirational prose.

## References & Further Reading

- **[Game Programming Patterns](https://gameprogrammingpatterns.com/contents.html)** — Robert Nystrom (`book`, Game Loop, State & Data Locality)
  - *Why read:* Free classic covering maintainable game architecture patterns.
  - *Agent research hint:* Evaluate `game.save.deterministic-state-and-recovery` (internal-repo) against: Versioned save schemas handle migrations and corrupted-save fallback safely.
- **[GDC Vault — Game Design Talks](https://www.gdcvault.com/)** — Informa / GDC (`guide`, Systems & Balance)
  - *Why read:* Primary industry archive for systems tuning, pacing, and level design lessons.
  - *Agent research hint:* Check whether gameplay parameters live in structured data files rather than scattered constants.

## Best Practices

- Versioned save schemas handle migrations and corrupted-save fallback safely.

## Considerations

- Verify concrete evidence for deterministic save state & corruption recovery rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Version save payloads explicitly
- Step 2: Add round-trip and corrupt-input recovery tests
