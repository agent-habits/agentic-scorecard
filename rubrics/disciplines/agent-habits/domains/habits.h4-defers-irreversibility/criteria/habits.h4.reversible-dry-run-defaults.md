---
id: habits.h4.reversible-dry-run-defaults
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:habits.h4.reversible-dry-run-defaults"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full habit 4 dry-run defaults & reversible proposals with strict evidence verification."
persona:
  role: Agent Habits Assessor
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Agent Habits Assessor
    - Agent Habits Habit 4
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - docs/FRAMEWORK_ARCHITECTURE.md
slotAnchors:
  msp: Destructive or external-sync commands offer preview or dry-run output.
  benchmark: "Sync plans, PR gates, and mirror scripts default to dry-run requiring explicit `--apply`."
  aaa: Signed human sign-off required before any irreversible state mutation.
  low: Scripts immediately overwrite repositories or push remote changes with no preview.
  high: Default dry-run previews and atomic reversible changes across tools.
---

# Habit 4 Dry-Run Defaults & Reversible Proposals

## Summary

Evaluates habit 4 dry-run defaults & reversible proposals within Habit 4: Defers Irreversibility (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Sync plans, PR gates, and mirror scripts default to dry-run requiring explicit `--apply`. Weak posture looks like: Scripts immediately overwrite repositories or push remote changes with no preview.

## Why It Matters

Meeting this bar strengthens habit 4: defers irreversibility outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because habit 4 dry-run defaults & reversible proposals represents a distinct, verifiable capability inside Agentic Systems Habits & Governance (`agent-habits.github.io`) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Agent Habits Habit 4, Human-Above-the-Loop Safety.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Sync plans, PR gates, and mirror scripts default to dry-run requiring explicit `--apply`.
- **When to relax**: Apply proportionally — Verify concrete evidence for habit 4 dry-run defaults & reversible proposals rather than aspirational prose.

## References & Further Reading

- **[The Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H1 through H7 Overview)
  - *Why read:* Canonical definition and rationale for all seven behavioral habits evaluated across this discipline.
  - *Agent research hint:* Evaluate `habits.h4.reversible-dry-run-defaults` (internal-repo) against: Sync plans, PR gates, and mirror scripts default to dry-run requiring explicit `--apply`.
- **[Human-in-the-Loop & Operational Safety — Google SRE](https://sre.google/sre-book/automation-at-google/)** — Google SRE (`guide`, Automation & Toil Reduction)
  - *Why read:* Explains why safe automation preserves operator visibility, overrides, and gradual autonomy.
  - *Agent research hint:* Check both static configuration signals and operational evidence tracks separately without conflating them.

## Best Practices

- Sync plans, PR gates, and mirror scripts default to dry-run requiring explicit `--apply`.

## Considerations

- Verify concrete evidence for habit 4 dry-run defaults & reversible proposals rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Default mutation scripts to --dry-run preview mode
- Step 2: Require explicit --apply flag and human review for irreversible ops
