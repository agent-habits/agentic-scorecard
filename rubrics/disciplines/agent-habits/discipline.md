---
id: agent-habits
weight: 1.5
scope: core
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Agent Habits Principal Steward & Governance Architect"
  personality: Governance-first, system-outcome oriented; evaluates whether agents are governed components rather than unbounded autonomous actors.
  expertise:
    - "Habit 1: Clearly Bounded Role"
    - "Habit 2: Embedded in Workflows"
    - "Habit 3: Explicit Constraints"
    - "Habit 4: Defers Irreversibility"
    - "Habit 5: Optimizes for System Outcomes"
    - "Habit 6: Progress Through Structure"
    - "Habit 7: Visible Accountability"
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - AGENTS.md
  - "https://agent-habits.github.io/habits/"
  - "https://agent-habits.github.io/governance/"
domainIds:
  - habits.h1-clearly-bounded-role
  - habits.h2-embedded-in-workflows
  - habits.h3-explicit-constraints
  - habits.h4-defers-irreversibility
  - habits.h5-optimizes-for-system-outcomes
  - habits.h6-progress-through-structure
  - habits.h7-visible-accountability
industryStandards:
  - Seven Agent Habits (agent-habits.github.io)
  - Human-Above-the-Loop Governance
  - Earned Autonomy Progression
---

# Agentic Systems Habits & Governance (`agent-habits.github.io`)

## Summary

Maps repository posture directly to the Seven Habits of Effective Agentic Systems: bounded roles, workflow embedding, explicit constraints, deferred irreversibility, system outcomes, structured progress, and visible accountability.

## What It Means

A repo practicing all seven habits defines clear roles (H1), embeds checks in CI/CLI (H2), enforces explicit guardrails (H3), requires human approval for risky changes (H4), tracks system-level outcomes (H5), progresses via structured rubrics/plans (H6), and exposes auditable evidence (H7). Both configuration readiness and operational evidence are evaluated cleanly.

## Why It Matters

Individual technical checks can all pass while the overall human-agent system remains unsafe or opaque. The seven habits provide a single holistic mental model that keeps autonomy earned, reversible, and accountable.

## Justification

Scoring tools can inadvertently encourage metric gaming if they lack a behavioral compass. Anchoring governance to the seven habits keeps every rule tied to real human-above-the-loop outcomes.

## Perspectives & Trade-offs

- **Canonical origin**: Originates directly from the Seven Habits of Effective Agentic Systems (`agent-habits.github.io`), synthesizing reliability engineering, safety governance, and human-factors design.
- **Pragmatic delivery**: Measure configuration readiness first (plans, policies, escalation rules), then layer live operational evidence (CI pass trends, override logs) as repositories mature.
- **When to relax**: Low-stakes personal experiments can satisfy H4 and H5 with simple local backups and manual review rather than enterprise-grade approval workflows.

## References & Further Reading

- **[The Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H1 through H7 Overview)
  - *Why read:* Canonical definition and rationale for all seven behavioral habits evaluated across this discipline.
  - *Agent research hint:* Map each repo guardrail, workflow gate, and evidence artifact explicitly to its corresponding habit (H1-H7).
- **[Human-in-the-Loop & Operational Safety — Google SRE](https://sre.google/sre-book/automation-at-google/)** — Google SRE (`guide`, Automation & Toil Reduction)
  - *Why read:* Explains why safe automation preserves operator visibility, overrides, and gradual autonomy.
  - *Agent research hint:* Check both static configuration signals and operational evidence tracks separately without conflating them.

## Best Practices

- Combine Configuration, Governance, Codified, and Operational evidence across all Seven Habits.
- Ensure governance tightens into clearer structure as agent capability increases (Habit 6).

## Considerations

- A system that becomes less governable or less accountable as it becomes more automated is regressing.

## Evaluation Methods

- Internal audit of Configuration, Governance, and Codified evidence
- External operational ingestion of deferral compliance and system outcomes

## Improvement Playbook

- Step 1: Bound roles & permissions explicitly (Habits 1 & 3)
- Step 2: Embed checks directly in deterministic CI workflows (Habits 2 & 6)
- Step 3: Defer irreversible actions to human approval with SHA-256 provenance (Habits 4 & 7)

## Action Item Templates

- [P0] Enforce PR gatekeeper & non-regression blockers in `.github/workflows/`
- [P1] Connect live CI & deferral operational telemetry

## Agent Instructions

Inspect both explicit policies and codified CI gates; reward structural guarantees over prose aspirations.
