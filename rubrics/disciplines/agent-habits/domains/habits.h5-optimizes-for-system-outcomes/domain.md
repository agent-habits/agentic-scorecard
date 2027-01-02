---
id: habits.h5-optimizes-for-system-outcomes
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: "Habit 5 Governance & Alignment Assessor"
  personality: Governance-first and evidence-bound against Agent Habits principles.
  expertise:
    - "Habit 5: Optimizes for System Outcomes"
    - Agent Habits Framework
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - AGENTS.md
  - "https://agent-habits.github.io/habits/habit-5/"
categories:
  - id: habits.cat.h5-system-outcomes
    title: "Habit 5: Optimizes for System Outcomes (Repo Readiness + Operational)"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: Habit 5 Category Judge
      personality: Unsparing and constructive.
      expertise:
        - "Habit 5: Optimizes for System Outcomes (Operational)"
    docsToFollow:
      - docs/AGENT_HABITS_ALIGNMENT.md
    bestPractices:
      - Effective agents are evaluated on system-level reliability, cognitive load, and safe handoffs rather than isolated task speed.
    considerations:
      - "Combines repository readiness & configuration checks with optional external operational telemetry."
    evaluationMethods:
      - "Deterministic probe & operational attestation"
    criteriaIds:
      - habits.ops.system-outcomes-and-deferral-telemetry
      - habits.h5.system-health-and-handoff-clarity
      - habits.h5.outcome-config-and-planning
habitNumber: 5
habitDefinition: Effective agents are evaluated on system-level reliability, cognitive load, and safe handoffs rather than isolated task speed.
habitUrl: "https://agent-habits.github.io/habits/habit-5/"
---

# Habit 5: Optimizes for System Outcomes

## Summary

Habit H5: Evaluates both config/planning readiness and operational evidence showing teams optimize holistic system outcomes instead of gaming one metric.

## What It Means

Balances reliability, security, cost, UX, and velocity together — rewarding repos that plan for outcome tracking even before live telemetry accumulates.

## Why It Matters

Stops local metric gaming where raising one number quietly breaks another discipline.

## Justification

Goodhart's Law guarantees single-metric scoring gets gamed; multi-discipline outcome tracking protects real user value.

## Perspectives & Trade-offs

- **Canonical origin**: Core pillar H5 of the Seven Habits and systems-thinking engineering governance.
- **Pragmatic delivery**: Evaluate static outcome-planning signals immediately (config, SLO docs, balance rules) and layer live ops telemetry separately.
- **When to relax**: Small repos without live production users should score cleanly on planning readiness rather than failing unfairly for lacking SaaS telemetry.

## References & Further Reading

- **[Habit 5: Optimizes for System Outcomes](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H5)
  - *Why read:* Explains balancing system health over isolated vanity metrics.
  - *Agent research hint:* Check both static outcome-planning configs and external operational telemetry.
- **[Goodhart's Law & Metrics](https://sre.google/sre-book/service-level-objectives/)** — Google SRE (`book`, Service Level Objectives)
  - *Why read:* Frames balanced outcome measures that reflect real user experience.
  - *Agent research hint:* Look for cross-discipline regression checks and documented outcome goals.

## Best Practices

- Effective agents are evaluated on system-level reliability, cognitive load, and safe handoffs rather than isolated task speed.

## Considerations

- Combines repository readiness & configuration checks with optional external operational telemetry for live runtime outcomes.

## Evaluation Methods

- Inspect repository artifacts & operational telemetry alignment
