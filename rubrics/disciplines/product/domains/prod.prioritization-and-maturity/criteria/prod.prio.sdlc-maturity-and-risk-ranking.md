---
id: prod.prio.sdlc-maturity-and-risk-ranking
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:sdlc-prioritization"
component: prioritization-engine
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Verifies both Python (`engine.py`) and Node (`prioritization-engine.mjs`) compute maturity inference and risk-weighted `priorityIndex` rankings (`Horizon 2` vs `Horizon 3`)."
persona:
  role: "SDLC Risk & Maturity Assessor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - SDLC Stage Modeling
    - Risk Multipliers
    - Horizon Planning
docsToFollow:
  - src/node/core/prioritization-engine.mjs
  - src/python/agentic_scorecard/engine.py
  - tests/node/prioritization-engine.test.mjs
slotAnchors:
  msp: Next steps are listed alongside low-scoring criteria.
  benchmark: Next steps sorted by expected score delta and severity.
  aaa: "Dual-runtime SDLC maturity inference + risk-weighted `priorityIndex` matrix tested across all SDLC stages (`inception` through `evolution`)."
  low: Sorting next steps randomly so trivial typo fixes appear above security gatekeeper failures.
  high: "Security detractor weighted 2.0x * 1.8x * gatekeeper multiplier ranked `#1` in Horizon 2."
---

# SDLC Stage Maturity Inference & Risk-Weighted Remediation Engine

## Summary

Evaluates sdlc stage maturity inference & risk-weighted remediation engine within SDLC Risk Ranking & Proposal Governance (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Next steps sorted by expected score delta and severity. Weak posture looks like: Sorting next steps randomly so trivial typo fixes appear above security gatekeeper failures.

## Why It Matters

Meeting this bar strengthens sdlc risk ranking & proposal governance outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because sdlc stage maturity inference & risk-weighted remediation engine represents a distinct, verifiable capability inside Product Vision, Agent Habits & Lifecycle Governance that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in WSJF (Weighted Shortest Job First) Prioritization, NIST Risk-Weighted Remediation.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Multiply expected delta by discipline weight, gatekeeper multiplier, risk category, and SDLC stage multiplier.
- **When to relax**: Apply proportionally — Ranks blocked security/reliability items ahead of cosmetic polish.

## References & Further Reading

- **[Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)** — Michael Nygard (`article`, ADR Format & Lifecycle)
  - *Why read:* Original lightweight pattern for capturing context, decision, and consequences next to code.
  - *Agent research hint:* Evaluate `prod.prio.sdlc-maturity-and-risk-ranking` (internal-repo) against: Next steps sorted by expected score delta and severity.
- **[Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, Human-Above-the-Loop Governance)
  - *Why read:* Core ecosystem framework connecting bounded roles, explicit constraints, and visible accountability.
  - *Agent research hint:* Verify whether product goals, policies, and prioritization rules align with human-led intent.

## Best Practices

- Multiply expected delta by discipline weight, gatekeeper multiplier, risk category, and SDLC stage multiplier.

## Considerations

- Ranks blocked security/reliability items ahead of cosmetic polish.

## Evaluation Methods

- Check `prioritizeNextSteps()` / `prioritize_next_steps()` and unit test assertions.

## Improvement Playbook

- Step 1: Infer repository SDLC stage accurately from existing artifact maturity
- Step 2: Weight expected delta by risk tier, gatekeeper urgency, and horizon target
- Step 3: Surface realistic single-increment action plans rather than overwhelming wishlists
