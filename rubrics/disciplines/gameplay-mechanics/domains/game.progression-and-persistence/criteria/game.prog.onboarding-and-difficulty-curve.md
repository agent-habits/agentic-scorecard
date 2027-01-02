---
id: game.prog.onboarding-and-difficulty-curve
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:game.prog.onboarding-and-difficulty-curve"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full onboarding clarity & difficulty curve pacing with strict evidence verification."
persona:
  role: Game Experience Designer
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Game Experience Designer
    - Flow Theory
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
slotAnchors:
  msp: Core rules are introduced progressively rather than all at once.
  benchmark: Structured difficulty curve balances challenge, skill ramp, and recovery.
  aaa: Telemetry-calibrated progression keeps frustration and boredom minimal.
  low: Difficulty spikes abruptly without introducing mechanics safely.
  high: Gradual safe-space onboarding followed by fair escalating challenges.
---

# Onboarding Clarity & Difficulty Curve Pacing

## Summary

Evaluates onboarding clarity & difficulty curve pacing within Progression Pacing & Save Integrity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Structured difficulty curve balances challenge, skill ramp, and recovery. Weak posture looks like: Difficulty spikes abruptly without introducing mechanics safely.

## Why It Matters

Meeting this bar strengthens progression pacing & save integrity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because onboarding clarity & difficulty curve pacing represents a distinct, verifiable capability inside Gameplay Mechanics, Balance & Spatial Design that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Flow Theory, Progressive Disclosure.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Structured difficulty curve balances challenge, skill ramp, and recovery.
- **When to relax**: Apply proportionally — Verify concrete evidence for onboarding clarity & difficulty curve pacing rather than aspirational prose.

## References & Further Reading

- **[Game Programming Patterns](https://gameprogrammingpatterns.com/contents.html)** — Robert Nystrom (`book`, Game Loop, State & Data Locality)
  - *Why read:* Free classic covering maintainable game architecture patterns.
  - *Agent research hint:* Evaluate `game.prog.onboarding-and-difficulty-curve` (internal-repo) against: Structured difficulty curve balances challenge, skill ramp, and recovery.
- **[GDC Vault — Game Design Talks](https://www.gdcvault.com/)** — Informa / GDC (`guide`, Systems & Balance)
  - *Why read:* Primary industry archive for systems tuning, pacing, and level design lessons.
  - *Agent research hint:* Check whether gameplay parameters live in structured data files rather than scattered constants.

## Best Practices

- Structured difficulty curve balances challenge, skill ramp, and recovery.

## Considerations

- Verify concrete evidence for onboarding clarity & difficulty curve pacing rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Document intended mechanic introduction order
- Step 2: Validate difficulty curve via automated or human playtests
