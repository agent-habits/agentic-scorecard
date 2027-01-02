---
id: habits.code.workflow-embedded-and-structured-progress
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: true
minRequiredScore: 8.5
evidenceSource: internal-repo
probeId: "probe:agent-habits-codified"
component: workflow-routines
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies executable scoring routines (`once`, `periodic`, `pr-diff`, `ticket-intent`), schema validation, and CI workflow gating."
  comprehensive: Audits multi-dimensional collateral impact matrix (Habit 5), compiled single-source rubrics, plan-lock workflow hooks, and PR CI enforcement.
persona:
  role: "Habits 2 & 5 Codified Workflow Judge"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Workflow Embedding
    - Multi-Dimensional Collateral Checks
    - "Schema & Test Structure"
docsToFollow:
  - src/node/core/routine-runner.mjs
  - .github/workflows/ci.yml
  - rubrics/schema/rubric-pack.schema.json
industryStandards:
  - "Agent Habits 2 & 5 (Workflow-Embedded Routines & Collateral Outcomes)"
  - CI Policy-as-Code
  - Automated Regression Prevention
slotAnchors:
  msp: Basic linter or test script runs in the repository workflow.
  benchmark: Automated CI workflow, executable scoring routines, and schema validation enforce rules on PRs.
  aaa: "Complete Codified Evidence: 4 executable routines (Habit 2), multi-dimensional collateral impact matrix optimizing global outcomes (Habit 5), and strict CI PR gates."
  low: Philosophy written in markdown with zero executable code or CI enforcement.
  high: "`src/node/core/routine-runner.mjs` + `src/python/agentic_scorecard/engine.py` + `.github/workflows/ci.yml`."
---

# Habit 2 Workflow-Embedded Routines & CI Integration

## Summary

Habit H2 & H6 Anchor: Verifies governance runs inside real developer workflows (CLI/tests/CI) and guides multi-step work through structured rubrics and plans.

## What It Means

Good: checks execute via `npm test`/CLI/CI and complex changes follow concise phased plans with measurable exit criteria. Bad: PDF checklists forgotten in a drive folder.

## Why It Matters

Embedded workflows guarantee feedback arrives automatically while structured plans reduce dropped requirements and drift.

## Justification

Even great standards fail if disconnected from daily commands or improvised differently on every task.

## Perspectives & Trade-offs

- **Canonical origin**: Core anchor criterion uniting H2 (Embedded in Workflows) and H6 (Progress Through Structure) of the Seven Habits.
- **Pragmatic delivery**: Embed one fast local command plus structured PR/plan templates before layering heavier orchestration.
- **When to relax**: Quick single-line fixes should stay nimble without heavyweight multi-phase plan documents.

## References & Further Reading

- **[Seven Habits — H2 & H6](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, Workflow Embedding & Structure)
  - *Why read:* Links habit persistence to real workflows and lightweight structure.
  - *Agent research hint:* Inspect CLI scripts, CI triggers, plan/checklist conventions, and rubric schemas.
- **[The Checklist Manifesto](https://atulgawande.com/book/the-checklist-manifesto/)** — Atul Gawande (`guide`, Structured Execution)
  - *Why read:* Empirical evidence that short structured checklists prevent costly misses.
  - *Agent research hint:* Verify workflows are repeatable, concise, and verified in CI.

## Best Practices

- Codify habits into executable CLI routines, formal JSON schemas, collateral impact guards, and CI gates.

## Considerations

- Evaluates Codified evidence—proving the habits are enforced in code, not just prose.

## Evaluation Methods

- Verify executable routines (`routine-runner.mjs`), collateral impact matrix, and CI workflow.

## Improvement Playbook

- Step 1: Replace prose-only checklists with executable CLI and CI gatekeepers
- Step 2: Guard unrelated subsystems with cross-module structural tests
- Step 3: Measure collateral breakage rate cleanly across commits
