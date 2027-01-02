---
id: habits.h2-embedded-in-workflows
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: "Habit 2 Governance & Alignment Assessor"
  personality: Governance-first and evidence-bound against Agent Habits principles.
  expertise:
    - "Habit 2: Embedded in Workflows"
    - Agent Habits Framework
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - AGENTS.md
  - "https://agent-habits.github.io/habits/habit-2/"
categories:
  - id: habits.cat.h2-embedded-workflows
    title: "Habit 2: Embedded in Workflows"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: Habit 2 Category Judge
      personality: Unsparing and constructive.
      expertise:
        - "Habit 2: Embedded in Workflows"
    docsToFollow:
      - docs/AGENT_HABITS_ALIGNMENT.md
    bestPractices:
      - Agents create the most value when they operate inside existing workflows rather than above or outside them, translating unstructured input into structured signals for downstream automation and humans.
    considerations:
      - Verify concrete controls, not aspirational prose.
    evaluationMethods:
      - "Deterministic probe & operational attestation"
    criteriaIds:
      - habits.code.workflow-embedded-and-structured-progress
      - habits.h2.ci-workflow-signal-integration
habitNumber: 2
habitDefinition: Agents create the most value when they operate inside existing workflows rather than above or outside them, translating unstructured input into structured signals for downstream automation and humans.
habitUrl: "https://agent-habits.github.io/habits/habit-2/"
---

# Habit 2: Embedded in Workflows

## Summary

Habit H2: Evaluates whether governance checks run automatically inside real developer loops (CLI, hooks, CI) rather than sitting unused in a wiki.

## What It Means

Developers encounter feedback inside the exact PRs, test commands, and consoles they already use every day.

## Why It Matters

Disconnected policies get forgotten; embedded checks catch issues automatically while context is fresh.

## Justification

Even excellent rubrics deliver zero outcome change if nobody runs them during actual development.

## Perspectives & Trade-offs

- **Canonical origin**: Core pillar H2 of the Seven Habits and DORA shift-left continuous integration.
- **Pragmatic delivery**: Start with one fast local CLI check and opt-in CI workflow before adding complex multi-stage automation.
- **When to relax**: Early experiments can run manual on-demand CLI checks until workflows stabilize.

## References & Further Reading

- **[Habit 2: Embedded in Workflows](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H2)
  - *Why read:* Connects habit formation directly to existing CLI and PR rituals.
  - *Agent research hint:* Verify checks integrate with `npm test`, Python CLI, or opt-in CI workflows.
- **[DORA: Continuous Integration](https://dora.dev/capabilities/continuous-integration/)** — DORA (`guide`, Fast Automated Feedback)
  - *Why read:* Shows measurable quality gains from embedding checks inside PR flow.
  - *Agent research hint:* Look for repeatable local/CI commands with deterministic exit codes.

## Best Practices

- Agents create the most value when they operate inside existing workflows rather than above or outside them, translating unstructured input into structured signals for downstream automation and humans.

## Considerations

- Combines static repository controls with operational observability where applicable.

## Evaluation Methods

- Inspect repository artifacts & operational telemetry alignment
