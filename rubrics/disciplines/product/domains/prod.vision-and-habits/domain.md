---
id: prod.vision-and-habits
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: Agent Habits Governance Steward
  personality: Guardian of the Seven Habits and Human-Above-the-Loop philosophy.
  expertise:
    - Agentic Systems Habits
    - Governance by Design
    - Continuous Dogfooding
docsToFollow:
  - docs/VISION_AND_ORIGIN.md
  - docs/AGENT_HABITS_ALIGNMENT.md
categories:
  - id: prod.habits.seven-habits-embodiment
    title: "Seven Habits Embodiment, Vision Preservation & Dogfooding"
    weight: 1.0
    tiers:
      - lite
      - standard
      - comprehensive
    origin: core
    persona:
      role: Agent Habits Compliance Judge
      personality: Evaluates structural adherence to founding vision, the 7 Habits, and honest self-evaluation.
      expertise:
        - Bounded Roles
        - Workflow Embedding
        - Self-Scoring Dogfooding
    docsToFollow:
      - docs/AGENT_HABITS_ALIGNMENT.md
      - docs/RUBRIC_CORPUS_AND_TIER_AUDIT.md
    bestPractices:
      - Map every habit to concrete repository mechanisms and grade the repo against its own rubric on every iteration.
    considerations:
      - Verify both philosophy and executable implementation match without artificial score inflation.
    evaluationMethods:
      - Inspect docs/VISION_AND_ORIGIN.md, AGENT_HABITS_ALIGNMENT.md, and self-scoring artifacts
    criteriaIds:
      - prod.habits.vision-and-seven-habits
      - prod.habits.self-scoring-dogfooding
---

# Founding Vision Fidelity & Agent Habits Alignment

## Summary

Checks whether the repository articulates a clear mission anchored in the Seven Habits and continuously dogfoods its own scoring standards.

## What It Means

Instead of merely preaching rules to external repos, the project explicitly applies those same standards to itself and tracks regressions honestly.

## Why It Matters

Aligns every design trade-off to user outcomes and preserves credibility through transparent self-governance.

## Justification

Frameworks that exempt themselves from their own rules quickly drift into impractical, unmaintainable advice.

## Perspectives & Trade-offs

- **Canonical origin**: Originates from the Seven Habits of Effective Agentic Systems and dogfooding engineering culture.
- **Pragmatic delivery**: Run self-scoring checks on every PR and maintain a clear, concise vision statement in README/docs.
- **When to relax**: Early prototypes may disable strict blocking self-gates while still recording baseline posture.

## References & Further Reading

- **[Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, Core Manifesto)
  - *Why read:* Defines the mission and behavioral pillars uniting the framework.
  - *Agent research hint:* Verify self-scoring CI workflows and explicit alignment docs exist.
- **[Dogfooding at Google & Microsoft](https://devblogs.microsoft.com/engineering-playbook/)** — Microsoft Engineering (`article`, Practicing What You Ship)
  - *Why read:* Explains how internal usage catches friction before customers feel it.
  - *Agent research hint:* Confirm passing self-score gates and transparent reporting of weak areas.

## Best Practices

- Document how all 7 Habits are operationalized.
- Enforce continuous non-inflated self-scoring dogfooding.

## Considerations

- Ensure the human creator vision is recorded accurately and traced to implementation.

## Evaluation Methods

- Verify VISION_AND_ORIGIN.md, AGENT_HABITS_ALIGNMENT.md, and self-scoring gates
