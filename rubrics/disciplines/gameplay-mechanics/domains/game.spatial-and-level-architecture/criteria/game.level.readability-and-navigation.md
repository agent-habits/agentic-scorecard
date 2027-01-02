---
id: game.level.readability-and-navigation
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:game.level.readability-and-navigation"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full spatial readability, sightlines & signposting with strict evidence verification."
persona:
  role: Level Design Director
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Level Design Director
    - Level Design Principles
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
slotAnchors:
  msp: Players can distinguish playable paths from hazards and goals.
  benchmark: Consistent visual affordances, sightlines, and safe onboarding teaching spaces.
  aaa: Playtest telemetry confirms zero navigation dead-ends or unintended skips.
  low: Confusing clutter hides exits and causes frustrating blind guesses.
  high: Clear figure-ground separation and diegetic spatial affordances.
---

# Spatial Readability, Sightlines & Signposting

## Summary

Evaluates spatial readability, sightlines & signposting within Level Pacing, Spatial Design & Anti-Bypass Integrity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Consistent visual affordances, sightlines, and safe onboarding teaching spaces. Weak posture looks like: Confusing clutter hides exits and causes frustrating blind guesses.

## Why It Matters

Meeting this bar strengthens level pacing, spatial design & anti-bypass integrity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because spatial readability, sightlines & signposting represents a distinct, verifiable capability inside Gameplay Mechanics, Balance & Spatial Design that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Level Design Principles, MDA Framework.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Consistent visual affordances, sightlines, and safe onboarding teaching spaces.
- **When to relax**: Apply proportionally — Verify concrete evidence for spatial readability, sightlines & signposting rather than aspirational prose.

## References & Further Reading

- **[Game Programming Patterns](https://gameprogrammingpatterns.com/contents.html)** — Robert Nystrom (`book`, Game Loop, State & Data Locality)
  - *Why read:* Free classic covering maintainable game architecture patterns.
  - *Agent research hint:* Evaluate `game.level.readability-and-navigation` (internal-repo) against: Consistent visual affordances, sightlines, and safe onboarding teaching spaces.
- **[GDC Vault — Game Design Talks](https://www.gdcvault.com/)** — Informa / GDC (`guide`, Systems & Balance)
  - *Why read:* Primary industry archive for systems tuning, pacing, and level design lessons.
  - *Agent research hint:* Check whether gameplay parameters live in structured data files rather than scattered constants.

## Best Practices

- Consistent visual affordances, sightlines, and safe onboarding teaching spaces.

## Considerations

- Verify concrete evidence for spatial readability, sightlines & signposting rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Audit contrast between interactive surfaces and backgrounds
- Step 2: Test first-time player navigation without verbal hints
