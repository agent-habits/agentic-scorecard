---
id: prod.trace.record-first-plan-persistence
weight: 0.9
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:record-first-plans"
component: session-resilience
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies `docs/FRAMEWORK_ARCHITECTURE.md` stored plans exist and `AGENTS.md` enforces record-first before operating."
  comprehensive: "Audits complete 1-to-1 coverage of stored `PLAN-XX` markdown files against `PROMPT-XX` entries, commit-first protocol, and evaluation plan-locks."
persona:
  role: "Continuity & Session Resilience Auditor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Record-First Protocol
    - Stored Execution Plans
    - Crash Recovery
docsToFollow:
  - AGENTS.md
  - docs/FRAMEWORK_ARCHITECTURE.md
slotAnchors:
  msp: High-level design notes saved before large changes.
  benchmark: "Stored `docs/FRAMEWORK_ARCHITECTURE.md` files paired with ADRs for each initiative."
  aaa: "Strict record-first protocol enforced across `AGENTS.md`, `docs/FRAMEWORK_ARCHITECTURE.md`, git commit checkpoints, and SHA-verified evaluation plan-locks."
  low: Multi-file refactors started directly in code with plans trapped only inside ephemeral chat history.
  high: "Verbatim prompt + ADR + `PLAN-XX` committed to git prior to writing implementation code."
---

# Record-First Session Resilience & Stored Plan Artifacts

## Summary

Evaluates record-first session resilience & stored plan artifacts within ADR, Prompt Ledger & Backlog Traceability (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Stored `docs/FRAMEWORK_ARCHITECTURE.md` files paired with ADRs for each initiative. Weak posture looks like: Multi-file refactors started directly in code with plans trapped only inside ephemeral chat history.

## Why It Matters

Meeting this bar strengthens adr, prompt ledger & backlog traceability outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because record-first session resilience & stored plan artifacts represents a distinct, verifiable capability inside Product Vision, Agent Habits & Lifecycle Governance that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Record-First Engineering Discipline, Crash-Resilient State Persistence.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Write instructions, ADRs, and plans to repo Markdown and commit before writing implementation code.
- **When to relax**: Apply proportionally — Protects complex multi-hour engineering work against context truncation or network drops.

## References & Further Reading

- **[Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)** — Michael Nygard (`article`, ADR Format & Lifecycle)
  - *Why read:* Original lightweight pattern for capturing context, decision, and consequences next to code.
  - *Agent research hint:* Evaluate `prod.trace.record-first-plan-persistence` (internal-repo) against: Stored `docs/FRAMEWORK_ARCHITECTURE.md` files paired with ADRs for each initiative.
- **[Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, Human-Above-the-Loop Governance)
  - *Why read:* Core ecosystem framework connecting bounded roles, explicit constraints, and visible accountability.
  - *Agent research hint:* Verify whether product goals, policies, and prioritization rules align with human-led intent.

## Best Practices

- Write instructions, ADRs, and plans to repo Markdown and commit before writing implementation code.

## Considerations

- Protects complex multi-hour engineering work against context truncation or network drops.

## Evaluation Methods

- Inspect `docs/FRAMEWORK_ARCHITECTURE.md` completeness and structural discipline tests.

## Improvement Playbook

- Step 1: Persist verbatim prompts and active plans in git-tracked files before editing code
- Step 2: Record intermediate checkpoints on multi-step backlogs
- Step 3: Keep living plans compact and prune completed ones after landing commits
