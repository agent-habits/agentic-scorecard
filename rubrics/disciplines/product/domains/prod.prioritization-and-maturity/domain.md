---
id: prod.prioritization-and-maturity
weight: 0.9
origin: core
tiers:
  - comprehensive
persona:
  role: "Product Delivery & Risk Prioritization Director"
  personality: Ensures high-severity security/reliability detractors always outrank low-value polish items.
  expertise:
    - SDLC Maturity Inference
    - Risk-Weighted Prioritization
    - "Proposal Triage (`AUTO_ACCEPTED` vs `HUMAN_REVIEW`)"
docsToFollow:
  - src/node/core/prioritization-engine.mjs
  - src/python/agentic_scorecard/knowledge.py
  - docs/AGENT_HABITS_ALIGNMENT.md
categories:
  - id: prod.prio.sdlc-and-proposals
    title: "SDLC Risk Weighting & Proposal Triage Fidelity"
    weight: 1.0
    tiers:
      - comprehensive
    origin: core
    persona:
      role: "SDLC Prioritization & Scope Fidelity Judge"
      personality: Audits mathematically that ranked next steps reflect risk, maturity, and human authority.
      expertise:
        - Risk-Weighted Queues
        - Proposal Triage Governance
    docsToFollow:
      - src/node/core/prioritization-engine.mjs
      - docs/KNOWLEDGE_AND_PROPOSALS_REGISTER.md
    bestPractices:
      - "Classify every improvement proposal cleanly as `AUTO_ACCEPTED_INLINE` or `SURFACED_FOR_HUMAN_REVIEW`."
    considerations:
      - Keeps humans firmly Above the Loop on strategic/scope decisions.
    evaluationMethods:
      - "Inspect prioritization unit tests and `reports/proposals-ledger.json`"
    criteriaIds:
      - prod.prio.sdlc-maturity-and-risk-ranking
      - prod.gov.proposal-triage-and-scope-fidelity
---

# SDLC Risk Ranking & Proposal Governance

## Summary

Evaluates whether findings and proposals are ranked by real risk, effort, and maturity impact rather than raw count or cosmetic noise.

## What It Means

Low-effort, high-value fixes for security or reliability flaws float to the top ahead of tedious cosmetic cleanups.

## Why It Matters

Protects scarce human and agent attention so every sprint produces measurable posture improvement.

## Justification

Unranked backlogs bury critical risks underneath hundreds of low-value nitpicks.

## Perspectives & Trade-offs

- **Canonical origin**: Draws from WSJF / Cost of Delay (Reinertsen) and risk-based prioritization in NIST/SRE governance.
- **Pragmatic delivery**: Hide trivial low-delta findings by default and surface a focused Top 10 next-action queue.
- **When to relax**: Small repos with fewer than 10 total findings can review all items directly without complex weighting.

## References & Further Reading

- **[SAFe / Reinertsen: Cost of Delay & WSJF](https://scaledagileframework.com/wsjf/)** — Don Reinertsen (`guide`, Economic Prioritization)
  - *Why read:* Frames ranking work by value delivered divided by effort/duration.
  - *Agent research hint:* Inspect whether prioritization weights risk, gatekeepers, and quick wins fairly.
- **[NIST Risk Management Framework](https://csrc.nist.gov/projects/risk-management)** — NIST (`standard`, Prioritize & Respond)
  - *Why read:* Links remediation urgency directly to severity and blast radius.
  - *Agent research hint:* Check how findings separate critical/high-ROI work from cosmetic noise.

## Best Practices

- Weight security, reliability, and gatekeeper deficits dynamically by SDLC maturity stage.
- Route ambiguous scope proposals for human review.

## Considerations

- Prevents agents from fixing easy cosmetic bugs while leaving critical architecture/security gaps untouched.

## Evaluation Methods

- Verify prioritization engine formulas and knowledge/proposal triage ledger
