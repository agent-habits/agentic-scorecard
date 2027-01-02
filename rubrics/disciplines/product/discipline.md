---
id: product
weight: 1.3
scope: core
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Chief Product Governor & Agent Habits Steward"
  personality: Strategic, principle-anchored, ensuring every technical artifact serves the human governor without unrequested drift.
  expertise:
    - The 7 Agent Habits
    - Human-Above-the-Loop Governance
    - "ADR & Backlog Traceability"
    - SDLC Risk Prioritization
    - Proposal Triage
docsToFollow:
  - docs/VISION_AND_ORIGIN.md
  - docs/AGENT_HABITS_ALIGNMENT.md
  - src/portal/ROADMAP.md
  - docs/FRAMEWORK_ARCHITECTURE.md
domainIds:
  - prod.vision-and-habits
  - prod.lifecycle-traceability
  - prod.prioritization-and-maturity
industryStandards:
  - The Seven Agent Habits (agent-habits.github.io)
  - MADR Architecture Decision Records
  - DORA Delivery Metrics
---

# Product Vision, Agent Habits & Lifecycle Governance

## Summary

Evaluates whether repository work is anchored to clear human intent, recorded architectural decisions, prioritized outcomes, and continuous self-improvement.

## What It Means

A product-governed repo traces features and policy changes back to explicit goals, ADRs, and backlog items, ranks next steps by real impact and risk, and regularly dogfoods its own standards. An ad-hoc repo accumulates unexplained code, stale plans, and reactive busywork.

## Why It Matters

Without traceability and prioritization, teams and agents optimize for easy cosmetic tasks while critical risks linger. Recording decisions early prevents repeating debates and preserves context across contributors and long-running branches.

## Justification

Engineering quality answers 'did we build it right?'; product governance answers 'are we building the right thing, for a recorded reason, in the right order?'

## Perspectives & Trade-offs

- **Canonical origin**: Inspired by Michael Nygard's Architecture Decision Records (ADRs), Teresa Torres' outcome-focused discovery, and the Seven Habits of Effective Agentic Systems.
- **Pragmatic delivery**: Keep ADRs short (under one page), tie PRs to clear intent, and rank the top 5–10 high-ROI improvements instead of maintaining sprawling bureaucratic spreadsheets.
- **When to relax**: Small personal utilities or short-lived experiments only need a brief README explaining scope and rationale rather than formal multi-level initiative tracking.

## References & Further Reading

- **[Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)** — Michael Nygard (`article`, ADR Format & Lifecycle)
  - *Why read:* Original lightweight pattern for capturing context, decision, and consequences next to code.
  - *Agent research hint:* Check for dated ADRs covering major architectural shifts and linking back to verifiable artifacts.
- **[Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, Human-Above-the-Loop Governance)
  - *Why read:* Core ecosystem framework connecting bounded roles, explicit constraints, and visible accountability.
  - *Agent research hint:* Verify whether product goals, policies, and prioritization rules align with human-led intent.

## Best Practices

- Preserve founding vision verbatim.
- Record prompts, ADRs, plans, and commits before operating.
- Align architecture explicitly with the 7 Agent Habits.

## Considerations

- Governance is a design property, not an afterthought.

## Evaluation Methods

- Documentation & traceability audit
- Agent Habits self-assessment check
- SDLC prioritization & proposal ledger verification

## Improvement Playbook

- Step 1: Anchor decisions in numbered ADRs traced to verbatim human prompts
- Step 2: Shard growing ledgers/backlogs and prune completed items to Git
- Step 3: Rank work via risk-weighted SDLC impact

## Action Item Templates

- [P0] Record ADR + backlog shard before major implementation
- [P1] Enable continuous self-scoring dogfooding gate in CI

## Agent Instructions

Check prompt->ADR->backlog->test traceability and enforce Record-First discipline before code changes.
