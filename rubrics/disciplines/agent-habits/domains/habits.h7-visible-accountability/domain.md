---
id: habits.h7-visible-accountability
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: "Habit 7 Governance & Alignment Assessor"
  personality: Governance-first and evidence-bound against Agent Habits principles.
  expertise:
    - "Habit 7: Visible Accountability"
    - Agent Habits Framework
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - AGENTS.md
  - "https://agent-habits.github.io/habits/habit-7/"
categories:
  - id: habits.cat.h7-visible-accountability
    title: "Habit 7: Visible Accountability (Repo + Operational)"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: Habit 7 Category Judge
      personality: Unsparing and constructive.
      expertise:
        - "Habit 7: Visible Accountability (Repo + Operational)"
    docsToFollow:
      - docs/AGENT_HABITS_ALIGNMENT.md
    bestPractices:
      - Well-designed agentic systems make ownership clearer, recording why decisions were made, what information was used, and who ultimately owns each outcome.
    considerations:
      - Combines internal provenance hashing with external runtime auditability.
    evaluationMethods:
      - "Deterministic probe & operational attestation"
    criteriaIds:
      - habits.gov.visible-accountability-and-provenance
      - habits.ops.runtime-decision-auditability
      - habits.h7.accountability-config-and-planning
habitNumber: 7
habitDefinition: Well-designed agentic systems make ownership clearer, recording why decisions were made, what information was used, and who ultimately owns each outcome.
habitUrl: "https://agent-habits.github.io/habits/habit-7/"
---

# Habit 7: Visible Accountability

## Summary

Habit H7: Evaluates both static accountability configuration and runtime evidence showing who changed what, why, with what proof, and how it was verified.

## What It Means

Every score cites clickable evidence, detractors, next steps, and provenance; every change explains intent and rollback cleanly.

## Why It Matters

Builds human trust because decisions remain inspectable and challengeable after the fact.

## Justification

Opaque black-box scores or unattributed agent edits make governance impossible to audit or improve.

## Perspectives & Trade-offs

- **Canonical origin**: Core pillar H7 of the Seven Habits and auditable provenance engineering.
- **Pragmatic delivery**: Score config/traceability readiness statically AND surface live decision/audit logs when operational feeds exist.
- **When to relax**: Personal repos need clear git commits and evidence-backed reports rather than heavy enterprise compliance vaults.

## References & Further Reading

- **[Habit 7: Visible Accountability](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H7)
  - *Why read:* Connects verifiable evidence and provenance directly to earned human trust.
  - *Agent research hint:* Check evidence citations, provenance ledgers, and accountability planning configs.
- **[OpenSSF Scorecard](https://scorecard.dev/)** — OpenSSF (`guide`, Transparent Repository Checks)
  - *Why read:* Model for transparent, reproducible repository governance reporting.
  - *Agent research hint:* Verify every score explains its exact evidence, detractors, and rationale.

## Best Practices

- Well-designed agentic systems make ownership clearer, recording why decisions were made, what information was used, and who ultimately owns each outcome.

## Considerations

- Combines internal provenance hashing with external runtime auditability.

## Evaluation Methods

- Inspect repository artifacts & operational telemetry alignment
