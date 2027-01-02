---
id: habits.h1.blast-radius-isolation
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:habits.h1.blast-radius-isolation"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Audits baseline habit 1 blast-radius isolation & read-only defaults."
  comprehensive: "Audits full habit 1 blast-radius isolation & read-only defaults with strict evidence verification."
persona:
  role: Agent Habits Assessor
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Agent Habits Assessor
    - Agent Habits Habit 1
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - AGENTS.md
slotAnchors:
  msp: Assessment tools avoid mutating analyzed target repositories by default.
  benchmark: "Read-only probes and isolated git-ignored `.repo-scoring/` workspaces bound writes."
  aaa: "Containerized read-only target mounts (`:ro`) enforced structurally by runtime."
  low: Agent scripts write freely across arbitrary host or target repository paths.
  high: Strict read-only inspection defaults with isolated workspace storage.
---

# Habit 1 Blast-Radius Isolation & Read-Only Defaults

## Summary

Evaluates habit 1 blast-radius isolation & read-only defaults within Habit 1: Clearly Bounded Role (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Read-only probes and isolated git-ignored `.repo-scoring/` workspaces bound writes. Weak posture looks like: Agent scripts write freely across arbitrary host or target repository paths.

## Why It Matters

Meeting this bar strengthens habit 1: clearly bounded role outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because habit 1 blast-radius isolation & read-only defaults represents a distinct, verifiable capability inside Agentic Systems Habits & Governance (`agent-habits.github.io`) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Agent Habits Habit 1, Principle of Least Privilege.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Read-only probes and isolated git-ignored `.repo-scoring/` workspaces bound writes.
- **When to relax**: Apply proportionally — Verify concrete evidence for habit 1 blast-radius isolation & read-only defaults rather than aspirational prose.

## References & Further Reading

- **[The Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H1 through H7 Overview)
  - *Why read:* Canonical definition and rationale for all seven behavioral habits evaluated across this discipline.
  - *Agent research hint:* Evaluate `habits.h1.blast-radius-isolation` (internal-repo) against: Read-only probes and isolated git-ignored `.repo-scoring/` workspaces bound writes.
- **[Human-in-the-Loop & Operational Safety — Google SRE](https://sre.google/sre-book/automation-at-google/)** — Google SRE (`guide`, Automation & Toil Reduction)
  - *Why read:* Explains why safe automation preserves operator visibility, overrides, and gradual autonomy.
  - *Agent research hint:* Check both static configuration signals and operational evidence tracks separately without conflating them.

## Best Practices

- Read-only probes and isolated git-ignored `.repo-scoring/` workspaces bound writes.

## Considerations

- Verify concrete evidence for habit 1 blast-radius isolation & read-only defaults rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Keep static probes read-only on target repositories
- Step 2: Store runtime state inside a dedicated git-ignored workspace
