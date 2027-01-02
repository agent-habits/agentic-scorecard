---
id: habits.gov.progress-through-structure-escalation
weight: 0.95
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:habit6-structure"
component: structural-compiler-and-linter
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Verifies expanding criteria/capabilities produces *stricter* formal structure (single-source Markdown grammar, JSON schemas, AST structural linter, plan-locks) rather than ad-hoc prompts."
persona:
  role: Habit 6 Structural Evolution Auditor
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - "Habit 6: Progress Through Structure"
    - Single-Source Compilers
    - Formal Schemas
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - rubrics/source/RUBRIC_FORMAT_SPEC.md
  - src/python/agentic_scorecard/structural_linter.py
slotAnchors:
  msp: Project uses basic configuration schemas alongside Markdown docs.
  benchmark: Automated AST structural lint, JSON schemas, and single-source compilers govern repository growth.
  aaa: Formal Markdown-to-JSON compiler + cryptographic plan locks + AST complexity linter scaling structure automatically with capability.
  low: Growing from 10 checks to 75 checks via copy-pasted src/scripts with no schema or structural enforcement.
  high: "Single-source `rubrics/source/disciplines/*.md` + `rubric_compiler.py` + `structural_linter.py`."
---

# Habit 6 Progress Through Structure (Tighter Schemas with Higher Autonomy)

## Summary

Evaluates habit 6 progress through structure (tighter schemas with higher autonomy) within Habit 6: Progress Through Structure (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Automated AST structural lint, JSON schemas, and single-source compilers govern repository growth. Weak posture looks like: Growing from 10 checks to 75 checks via copy-pasted src/scripts with no schema or structural enforcement.

## Why It Matters

Meeting this bar strengthens habit 6: progress through structure outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because habit 6 progress through structure (tighter schemas with higher autonomy) represents a distinct, verifiable capability inside Agentic Systems Habits & Governance (`agent-habits.github.io`) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Agent Habit 6 (Progress Through Structure), Schema-Tightened Autonomy Scaling.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Every increase in scoring scope or automation must be matched by formal schemas, compilers, and automated structural tests.
- **When to relax**: Apply proportionally — Captures the core Agent Habits insight that structured artifacts compound agent reliability.

## References & Further Reading

- **[The Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H1 through H7 Overview)
  - *Why read:* Canonical definition and rationale for all seven behavioral habits evaluated across this discipline.
  - *Agent research hint:* Evaluate `habits.gov.progress-through-structure-escalation` (internal-repo) against: Automated AST structural lint, JSON schemas, and single-source compilers govern repository growth.
- **[Human-in-the-Loop & Operational Safety — Google SRE](https://sre.google/sre-book/automation-at-google/)** — Google SRE (`guide`, Automation & Toil Reduction)
  - *Why read:* Explains why safe automation preserves operator visibility, overrides, and gradual autonomy.
  - *Agent research hint:* Check both static configuration signals and operational evidence tracks separately without conflating them.

## Best Practices

- Every increase in scoring scope or automation must be matched by formal schemas, compilers, and automated structural tests.

## Considerations

- Captures the core Agent Habits insight that structured artifacts compound agent reliability.

## Evaluation Methods

- Inspect growth from schemas -> structural AST linter -> single-source compiler -> plan-locks.

## Improvement Playbook

- Step 1: Match every increase in autonomous agent scope with tighter schemas and AST linters
- Step 2: Require plan locks and drift checks before higher-tier execution
- Step 3: Audit structural compliance continuously in pre-commit and PR gates
