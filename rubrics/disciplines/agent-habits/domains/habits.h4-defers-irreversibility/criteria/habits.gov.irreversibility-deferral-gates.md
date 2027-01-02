---
id: habits.gov.irreversibility-deferral-gates
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:habit4-deferral"
component: deferral-and-triage
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies non-zero exit codes on `--check` gatekeeper/regression failures and explicit PR review deferral rules."
  comprehensive: "Audits gatekeeper blocking in `engine.py`/`rollup-engine.mjs`, `trend-analyzer.mjs` regression blockers, and `SURFACED_FOR_HUMAN_REVIEW` escalation in `knowledge.py`."
persona:
  role: Habit 4 Deferral Gate Assessor
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - "Habit 4: Defers Irreversibility"
    - PR Review Escalation
    - Regression Blocking
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - src/python/agentic_scorecard/knowledge.py
  - src/node/core/trend-analyzer.mjs
slotAnchors:
  msp: CI exits non-zero when tests fail before merge.
  benchmark: Deterministic gatekeepers, regression blockers, and human review escalations defer risky merges cleanly.
  aaa: Complete Habit 4 enforcement across PR-diff gatekeepers, trend regression blockers, plan-lock drift halts, and interactive approval workflows.
  low: Auto-pushing straight to main and bypassing failing gates or swallowing exceptions.
  high: "`isGatekeeper` blocking + `SURFACED_FOR_HUMAN_REVIEW` triage + `--check` non-zero CI exits."
---

# Habit 4 Deferral of Irreversible Actions & Escalation Gates

## Summary

Evaluates habit 4 deferral of irreversible actions & escalation gates within Habit 4: Defers Irreversibility (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Deterministic gatekeepers, regression blockers, and human review escalations defer risky merges cleanly. Weak posture looks like: Auto-pushing straight to main and bypassing failing gates or swallowing exceptions.

## Why It Matters

Meeting this bar strengthens habit 4: defers irreversibility outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because habit 4 deferral of irreversible actions & escalation gates represents a distinct, verifiable capability inside Agentic Systems Habits & Governance (`agent-habits.github.io`) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Agent Habit 4 (Defer Irreversible Actions), Human-in-the-Loop Escalation Gates.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Gate irreversible merges/publishes on non-bypassable checks and route non-trivial design choices to human approval.
- **When to relax**: Apply proportionally — Agents never silently merge broken gates or override human authority.

## References & Further Reading

- **[The Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H1 through H7 Overview)
  - *Why read:* Canonical definition and rationale for all seven behavioral habits evaluated across this discipline.
  - *Agent research hint:* Evaluate `habits.gov.irreversibility-deferral-gates` (internal-repo) against: Deterministic gatekeepers, regression blockers, and human review escalations defer risky merges cleanly.
- **[Human-in-the-Loop & Operational Safety — Google SRE](https://sre.google/sre-book/automation-at-google/)** — Google SRE (`guide`, Automation & Toil Reduction)
  - *Why read:* Explains why safe automation preserves operator visibility, overrides, and gradual autonomy.
  - *Agent research hint:* Check both static configuration signals and operational evidence tracks separately without conflating them.

## Best Practices

- Gate irreversible merges/publishes on non-bypassable checks and route non-trivial design choices to human approval.

## Considerations

- Agents never silently merge broken gates or override human authority.

## Evaluation Methods

- Inspect gatekeeper failure tests, trend regression blocking tests, and proposal triage states.

## Improvement Playbook

- Step 1: Identify irreversible actions (deploy, force-push, publish, auto-merge) and enforce hard gates
- Step 2: Route ambiguous architectural or scope changes explicitly to human review
- Step 3: Verify blocked gates trigger crisp non-zero exit codes in CI and CLI
