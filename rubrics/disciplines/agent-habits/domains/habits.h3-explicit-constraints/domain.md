---
id: habits.h3-explicit-constraints
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: "Habit 3 Governance & Alignment Assessor"
  personality: Governance-first and evidence-bound against Agent Habits principles.
  expertise:
    - "Habit 3: Explicit Constraints"
    - Agent Habits Framework
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - AGENTS.md
  - "https://agent-habits.github.io/habits/habit-3/"
categories:
  - id: habits.cat.h3-explicit-constraints
    title: "Habit 3: Explicit Constraints"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: Habit 3 Category Judge
      personality: Unsparing and constructive.
      expertise:
        - "Habit 3: Explicit Constraints"
    docsToFollow:
      - docs/AGENT_HABITS_ALIGNMENT.md
    bestPractices:
      - Effective agents operate under clearly defined permissions, limitations, and escalation paths built directly into the interface rather than left implicit.
    considerations:
      - Verify concrete controls, not aspirational prose.
    evaluationMethods:
      - "Deterministic probe & operational attestation"
    criteriaIds:
      - habits.h3.explicit-permission-boundaries
      - habits.h3.escalation-path-enforcement
habitNumber: 3
habitDefinition: Effective agents operate under clearly defined permissions, limitations, and escalation paths built directly into the interface rather than left implicit.
habitUrl: "https://agent-habits.github.io/habits/habit-3/"
---

# Habit 3: Explicit Constraints

## Summary

Habit H3: Evaluates whether hard limits, permission boundaries, policy thresholds, and escalation paths are written explicitly in code and config.

## What It Means

Constraints like max file size, read-only probes, secret blocking, and escalation rules live in enforced configuration rather than vague verbal norms.

## Why It Matters

Prevents silent drift and ensures both humans and agents share identical non-negotiable guardrails.

## Justification

Unspoken constraints are invisible to AI agents and inconsistently enforced across human reviewers.

## Perspectives & Trade-offs

- **Canonical origin**: Core pillar H3 of the Seven Habits paired with Policy-as-Code engineering.
- **Pragmatic delivery**: Keep hard constraints few, transparent, rationale-backed, and configurable by org/repo policy.
- **When to relax**: Relaxed presets like `prototype-solo` may run advisory warnings instead of hard blocking constraints.

## References & Further Reading

- **[Habit 3: Explicit Constraints](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H3)
  - *Why read:* Details why visible, explicit guardrails enable safe autonomy.
  - *Agent research hint:* Inspect permission checks, policy schemas, and escalation paths.
- **[Open Policy Agent Concepts](https://www.openpolicyagent.org/docs/latest/)** — OPA / CNCF (`guide`, Policy as Code)
  - *Why read:* Shows how declarative policies stay testable, auditable, and versioned.
  - *Agent research hint:* Confirm constraints are readable, configurable, and enforced deterministically.

## Best Practices

- Effective agents operate under clearly defined permissions, limitations, and escalation paths built directly into the interface rather than left implicit.

## Considerations

- Combines static repository controls with operational observability where applicable.

## Evaluation Methods

- Inspect repository artifacts & operational telemetry alignment
