---
id: game.progression-and-persistence
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: Game Systems Architect
  personality: Evidence-driven, anti-inflationary, and rigorous.
  expertise:
    - "Progression Pacing & Save Integrity"
    - Governance Verification
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: game.prog.pacing-and-saves
    title: "Progression Pacing & Save Integrity"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: Game Systems Architect
      personality: Concise and evidence-focused.
      expertise:
        - "Progression Pacing & Save Integrity"
    docsToFollow:
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
    bestPractices:
      - "Verify every criterion in progression pacing & save integrity."
    considerations:
      - Avoid redundant checks across sibling categories.
    evaluationMethods:
      - Automated probe check
    criteriaIds:
      - game.save.deterministic-state-and-recovery
      - game.prog.onboarding-and-difficulty-curve
      - game.prog.mastery-rewards-and-replayability
---

# Progression Pacing & Save Integrity

## Summary

Governs progression pacing & save integrity under Gameplay Mechanics, Balance & Spatial Design so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong progression pacing & save integrity means teams maintain verifiable standards across progression pacing & save integrity. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent progression pacing & save integrity reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about gameplay mechanics quality.

## Justification

Included under Gameplay Mechanics, Balance & Spatial Design because progression pacing & save integrity catches failure modes that generic code metrics miss, viewed through the lens of Game Systems Architect.

## Perspectives & Trade-offs

- **Canonical origin**: Informed by Jesse Schell's The Art of Game Design and Raph Koster's Theory of Fun.
- **Pragmatic delivery**: Start with the highest-signal baseline: Maintain verifiable standards across progression pacing & save integrity.
- **When to relax**: Adapt proportionality carefully — Balance depth and maintainability inside game.progression-and-persistence.

## References & Further Reading

- **[Game Programming Patterns](https://gameprogrammingpatterns.com/contents.html)** — Robert Nystrom (`book`, Game Loop, State & Data Locality)
  - *Why read:* Free classic covering maintainable game architecture patterns.
  - *Agent research hint:* Inspect simulation loops, decoupled balance data, and save/load contracts.
- **[GDC Vault — Game Design Talks](https://www.gdcvault.com/)** — Informa / GDC (`guide`, Systems & Balance)
  - *Why read:* Primary industry archive for systems tuning, pacing, and level design lessons.
  - *Agent research hint:* Check whether gameplay parameters live in structured data files rather than scattered constants.

## Best Practices

- Maintain verifiable standards across progression pacing & save integrity.

## Considerations

- Balance depth and maintainability inside game.progression-and-persistence.

## Evaluation Methods

- Deterministic probes and structured review.
