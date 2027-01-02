---
id: habits.h4-defers-irreversibility
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: "Habit 4 Governance & Alignment Assessor"
  personality: Governance-first and evidence-bound against Agent Habits principles.
  expertise:
    - "Habit 4: Defers Irreversibility"
    - Agent Habits Framework
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - AGENTS.md
  - "https://agent-habits.github.io/habits/habit-4/"
categories:
  - id: habits.cat.h4-defers-irreversibility
    title: "Habit 4: Defers Irreversibility"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: Habit 4 Category Judge
      personality: Unsparing and constructive.
      expertise:
        - "Habit 4: Defers Irreversibility"
    docsToFollow:
      - docs/AGENT_HABITS_ALIGNMENT.md
    bestPractices:
      - Agents propose, recommend, summarize, and explain, deferring irreversible actions to humans or policy-controlled systems when uncertainty or impact is high.
    considerations:
      - Verify concrete controls, not aspirational prose.
    evaluationMethods:
      - "Deterministic probe & operational attestation"
    criteriaIds:
      - habits.gov.irreversibility-deferral-gates
      - habits.h4.reversible-dry-run-defaults
habitNumber: 4
habitDefinition: Agents propose, recommend, summarize, and explain, deferring irreversible actions to humans or policy-controlled systems when uncertainty or impact is high.
habitUrl: "https://agent-habits.github.io/habits/habit-4/"
---

# Habit 4: Defers Irreversibility

## Summary

Habit H4: Evaluates whether destructive, public, costly, or irreversible actions default to dry-run/preview and require explicit human approval.

## What It Means

Publishing to `main`, deleting files, pushing public repos, or mutating org policy shows a preview/diff first and waits for a human yes.

## Why It Matters

Eliminates catastrophic automated mistakes while keeping low-risk reversible work fast and fluid.

## Justification

AI confidence does not equal correctness; irreversible errors carry massive recovery cost.

## Perspectives & Trade-offs

- **Canonical origin**: Core pillar H4 of the Seven Habits and human-above-the-loop safety design.
- **Pragmatic delivery**: Make dry-run the default, protect `main` via PRs, and gate risky mutations with explicit diff-and-approve steps.
- **When to relax**: Fully reversible local formatting or read-only checks do not need manual approval prompts.

## References & Further Reading

- **[Habit 4: Defers Irreversibility](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H4)
  - *Why read:* Separates safe reversible autonomy from human-approved commitments.
  - *Agent research hint:* Verify dry-run flags, PR-only branch protection, and approval gates.
- **[Reversible vs Irreversible Decisions](https://aws.amazon.com/executive-insights/content/how-amazon-defines-and-responds-to-a-culture-of-innovation/)** — Jeff Bezos / AWS (`guide`, Two-Way vs One-Way Doors)
  - *Why read:* Practical heuristic for sizing review rigor to reversibility.
  - *Agent research hint:* Check whether destructive/external mutations preview diffs before applying.

## Best Practices

- Agents propose, recommend, summarize, and explain, deferring irreversible actions to humans or policy-controlled systems when uncertainty or impact is high.

## Considerations

- Combines static repository controls with operational observability where applicable.

## Evaluation Methods

- Inspect repository artifacts & operational telemetry alignment
