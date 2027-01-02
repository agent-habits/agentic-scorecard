---
id: prod.habits.vision-and-seven-habits
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: true
minRequiredScore: 8.5
evidenceSource: internal-repo
probeId: "probe:agent-habits-alignment"
component: agent-habits-charter
tierEvaluation:
  lite: "Verifies presence of `docs/VISION_AND_ORIGIN.md` and `docs/AGENT_HABITS_ALIGNMENT.md` preserving human thesis verbatim."
  standard: "Verifies verbatim founding vision, pioneer repo origin commit citations (`reference repositories`), and complete 7-Habit self-evaluation."
  comprehensive: "Audits depth of all 7 Habit architectural mappings, `agent-habits.github.io` badges/attribution, and Earned Autonomy linkage across docs and code."
persona:
  role: Agent Habits Principal Assessor
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - The 7 Agent Habits
    - Human-Above-the-Loop Thesis
    - "Creator & Lineage Attribution"
docsToFollow:
  - docs/VISION_AND_ORIGIN.md
  - docs/AGENT_HABITS_ALIGNMENT.md
industryStandards:
  - Seven Agent Habits Framework
  - Product Vision Charter Governance
  - Traceable Origin Provenance
slotAnchors:
  msp: README mentions project goals and agent usage guidelines.
  benchmark: Dedicated governance doc explains how agents are constrained and aligned with project philosophy.
  aaa: "Complete verbatim founding vision + `reference repositories` origin commit citation + full 7-Habit architectural mapping + verified operational feedback loop."
  low: No documentation of project philosophy or agent governance boundaries.
  high: "`docs/VISION_AND_ORIGIN.md` + `docs/AGENT_HABITS_ALIGNMENT.md` + `reference repositories` PR #26/#30 origin lineage."
---

# Founding Vision Preservation & Seven Agent Habits Operationalization

## Summary

Confirms the repository articulates a clear mission grounded in the Seven Habits of Effective Agentic Systems rather than disconnected checklists.

## What It Means

Good: README and architecture docs explicitly map core features, guardrails, and scorecards to human-above-the-loop outcomes and H1–H7. Bad: arbitrary lint rules with no unifying purpose.

## Why It Matters

Gives contributors a shared compass when deciding trade-offs between speed, safety, and structure.

## Justification

Unanchored governance decays into red tape because nobody remembers what real risk a rule was meant to prevent.

## Perspectives & Trade-offs

- **Canonical origin**: Originates directly from the Seven Habits of Effective Agentic Systems (`agent-habits.github.io`).
- **Pragmatic delivery**: Keep the vision brief, concrete, and visibly reflected in actual schemas, CLI workflows, and docs.
- **When to relax**: External repos adopting this tool need only link their own domain goals rather than rewriting the Seven Habits.

## References & Further Reading

- **[The Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, Framework Overview)
  - *Why read:* Canonical source describing all seven behavioral habits.
  - *Agent research hint:* Check README, AGENTS.md, and architecture docs for explicit outcome alignment.
- **[Good Strategy Bad Strategy (Kernel)](https://www.goodreads.com/book/show/11721966-good-strategy-bad-strategy)** — Richard Rumelt (`guide`, Guiding Policy & Coherent Action)
  - *Why read:* Clarifies tying daily rules back to a coherent problem diagnosis.
  - *Agent research hint:* Verify product rules trace cleanly to stated user goals.

## Best Practices

- Record founding vision verbatim, map all 7 habits to architecture, cite pioneer origin commit/PR, and complete official self-evaluation.

## Considerations

- Part of the `agent-habits` GitHub family standard (`agent-habits.github.io` / `inbarrose.com`).

## Evaluation Methods

- Verify presence and depth of VISION_AND_ORIGIN.md, AGENT_HABITS_ALIGNMENT.md, and origin attribution.

## Improvement Playbook

- Step 1: Preserve founding problem statement and pioneer origin references verbatim
- Step 2: Map each of the 7 Agent Habits to concrete code/CI safeguards
- Step 3: Verify habit alignment during every self-score baseline update
