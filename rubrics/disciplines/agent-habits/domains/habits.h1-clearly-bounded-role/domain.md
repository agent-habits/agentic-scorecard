---
id: habits.h1-clearly-bounded-role
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Habit 1 Governance & Alignment Assessor"
  personality: Governance-first and evidence-bound against Agent Habits principles.
  expertise:
    - "Habit 1: Clearly Bounded Role"
    - Agent Habits Framework
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - AGENTS.md
  - "https://agent-habits.github.io/habits/habit-1/"
categories:
  - id: habits.cat.h1-bounded-role
    title: "Habit 1: Clearly Bounded Role"
    weight: 1.0
    tiers:
      - lite
      - standard
      - comprehensive
    origin: core
    persona:
      role: Habit 1 Category Judge
      personality: Unsparing and constructive.
      expertise:
        - "Habit 1: Clearly Bounded Role"
    docsToFollow:
      - docs/AGENT_HABITS_ALIGNMENT.md
    bestPractices:
      - Effective agents serve a narrowly defined function within a larger system. They reduce ambiguity in a specific domain, limit blast radius, clarify expectations, and make failures observable.
    considerations:
      - Verify concrete controls, not aspirational prose.
    evaluationMethods:
      - "Deterministic probe & operational attestation"
    criteriaIds:
      - habits.cfg.bounded-role-and-explicit-constraints
      - habits.h1.blast-radius-isolation
habitNumber: 1
habitDefinition: Effective agents serve a narrowly defined function within a larger system. They reduce ambiguity in a specific domain, limit blast radius, clarify expectations, and make failures observable.
habitUrl: "https://agent-habits.github.io/habits/habit-1/"
---

# Habit 1: Clearly Bounded Role

## Summary

Habit H1: Evaluates whether agents and automated tools operate inside explicitly declared scopes, personas, and blast-radius boundaries.

## What It Means

Every agent knows what directories it owns, what tools it may invoke, and which subsystems remain off-limits.

## Why It Matters

Clear role boundaries reduce accidental side effects and make multi-agent collaboration predictable.

## Justification

Jack-of-all-trades agents with unrestricted write access create subtle cross-cutting regressions.

## Perspectives & Trade-offs

- **Canonical origin**: Core pillar H1 of the Seven Habits of Effective Agentic Systems (`agent-habits.github.io`).
- **Pragmatic delivery**: Define crisp role scopes in `AGENTS.md`, config `moduleScopes`, and rubric personas rather than giant rulebooks.
- **When to relax**: Solo read-only analysis scripts require lighter scoping than autonomous write-capable coding agents.

## References & Further Reading

- **[Habit 1: Clearly Bounded Role](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H1)
  - *Why read:* Explains why well-scoped agents outperform unconstrained generalists.
  - *Agent research hint:* Inspect declared personas, directory scopes, and blast-radius isolation rules.
- **[Principle of Least Privilege](https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final)** — NIST SP 800-53 (`standard`, AC-6)
  - *Why read:* Security foundation for restricting agent/process permissions to task scope.
  - *Agent research hint:* Check whether write tools and scopes are explicitly bounded.

## Best Practices

- Effective agents serve a narrowly defined function within a larger system. They reduce ambiguity in a specific domain, limit blast radius, clarify expectations, and make failures observable.

## Considerations

- Combines static repository controls with operational observability where applicable.

## Evaluation Methods

- Inspect repository artifacts & operational telemetry alignment
