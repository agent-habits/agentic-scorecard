---
id: habits.h6.schema-enforced-playbooks
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:habits.h6.schema-enforced-playbooks"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full habit 6 schema-enforced playbooks & format linting with strict evidence verification."
persona:
  role: Agent Habits Assessor
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Agent Habits Assessor
    - Agent Habits Habit 6
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - rubrics/source/RUBRIC_FORMAT_SPEC.md
slotAnchors:
  msp: Rubrics and configs follow a documented structure across modules.
  benchmark: Commented YAML rubrics, JSON Schemas, and automated linters verify every shard.
  aaa: Cryptographic plan locks and CI gates prevent unstructured policy drift.
  low: Unstructured prose docs grow unchecked without schemas or linting.
  high: Modular YAML corpus verified by automated schema, link, and plan-lock linters.
---

# Habit 6 Schema-Enforced Playbooks & Format Linting

## Summary

Evaluates habit 6 schema-enforced playbooks & format linting within Habit 6: Progress Through Structure (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Commented YAML rubrics, JSON Schemas, and automated linters verify every shard. Weak posture looks like: Unstructured prose docs grow unchecked without schemas or linting.

## Why It Matters

Meeting this bar strengthens habit 6: progress through structure outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because habit 6 schema-enforced playbooks & format linting represents a distinct, verifiable capability inside Agentic Systems Habits & Governance (`agent-habits.github.io`) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Agent Habits Habit 6, Policy-as-Code.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Commented YAML rubrics, JSON Schemas, and automated linters verify every shard.
- **When to relax**: Apply proportionally — Verify concrete evidence for habit 6 schema-enforced playbooks & format linting rather than aspirational prose.

## References & Further Reading

- **[The Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H1 through H7 Overview)
  - *Why read:* Canonical definition and rationale for all seven behavioral habits evaluated across this discipline.
  - *Agent research hint:* Evaluate `habits.h6.schema-enforced-playbooks` (internal-repo) against: Commented YAML rubrics, JSON Schemas, and automated linters verify every shard.
- **[Human-in-the-Loop & Operational Safety — Google SRE](https://sre.google/sre-book/automation-at-google/)** — Google SRE (`guide`, Automation & Toil Reduction)
  - *Why read:* Explains why safe automation preserves operator visibility, overrides, and gradual autonomy.
  - *Agent research hint:* Check both static configuration signals and operational evidence tracks separately without conflating them.

## Best Practices

- Commented YAML rubrics, JSON Schemas, and automated linters verify every shard.

## Considerations

- Verify concrete evidence for habit 6 schema-enforced playbooks & format linting rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Store rubric definitions in schema-validated YAML files
- Step 2: Enforce linter and plan-lock checks in CI
