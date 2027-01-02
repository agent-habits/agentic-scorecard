---
id: habits.h3.escalation-path-enforcement
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:habits.h3.escalation-path-enforcement"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full habit 3 escalation path & policy enforcement with strict evidence verification."
persona:
  role: Agent Habits Assessor
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Agent Habits Assessor
    - Agent Habits Habit 3
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - SECURITY.md
slotAnchors:
  msp: Written rules specify what actions require human review or approval.
  benchmark: Automated gates block merges or exports when privacy/policy invariants fail.
  aaa: Policy-enforced runtime approval queues prevent forbidden mutations structurally.
  low: Constraints exist only as vague reminders with zero enforcement.
  high: Fail-closed automated gates blocking secret leaks, regressions, and forbidden edits.
---

# Habit 3 Escalation Path & Policy Enforcement

## Summary

Evaluates habit 3 escalation path & policy enforcement within Habit 3: Explicit Constraints (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Automated gates block merges or exports when privacy/policy invariants fail. Weak posture looks like: Constraints exist only as vague reminders with zero enforcement.

## Why It Matters

Meeting this bar strengthens habit 3: explicit constraints outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because habit 3 escalation path & policy enforcement represents a distinct, verifiable capability inside Agentic Systems Habits & Governance (`agent-habits.github.io`) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Agent Habits Habit 3, Fail-Closed Governance.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Automated gates block merges or exports when privacy/policy invariants fail.
- **When to relax**: Apply proportionally — Verify concrete evidence for habit 3 escalation path & policy enforcement rather than aspirational prose.

## References & Further Reading

- **[The Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H1 through H7 Overview)
  - *Why read:* Canonical definition and rationale for all seven behavioral habits evaluated across this discipline.
  - *Agent research hint:* Evaluate `habits.h3.escalation-path-enforcement` (internal-repo) against: Automated gates block merges or exports when privacy/policy invariants fail.
- **[Human-in-the-Loop & Operational Safety — Google SRE](https://sre.google/sre-book/automation-at-google/)** — Google SRE (`guide`, Automation & Toil Reduction)
  - *Why read:* Explains why safe automation preserves operator visibility, overrides, and gradual autonomy.
  - *Agent research hint:* Check both static configuration signals and operational evidence tracks separately without conflating them.

## Best Practices

- Automated gates block merges or exports when privacy/policy invariants fail.

## Considerations

- Verify concrete evidence for habit 3 escalation path & policy enforcement rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Document forbidden actions and escalation triggers clearly
- Step 2: Enforce critical constraints via fail-closed CI checks
