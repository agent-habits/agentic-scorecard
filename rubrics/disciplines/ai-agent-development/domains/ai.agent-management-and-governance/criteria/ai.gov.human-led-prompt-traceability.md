---
id: ai.gov.human-led-prompt-traceability
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ai-human-prompt-traceability"
component: prompt-ledger-traceability
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies `VISION_AND_ORIGIN.md`, `FRAMEWORK_ARCHITECTURE.md`, and `VISION_AND_ORIGIN.md` stay synchronized."
  comprehensive: Audits unbroken CI-verified tracing from verbatim human prompts through every ADR, Initiative, Epic, Story, Task, and stored Execution Plan.
persona:
  role: Human-Above-the-Loop Traceability Steward
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Human-Led Governance
    - Prompt Ledgers
    - "ADR & PM Lineage"
docsToFollow:
  - docs/VISION_AND_ORIGIN.md
  - docs/FRAMEWORK_ARCHITECTURE.md
slotAnchors:
  msp: Human requirements are summarized in README or issue descriptions.
  benchmark: ADRs and backlog items document major architectural choices cleanly.
  aaa: "Verbatim `VISION_AND_ORIGIN.md` tracing every human prompt to ADRs, PM hierarchy, stored plans, and git pre-commit hook verification."
  low: Agents invent features autonomously with zero record of what the human governor actually asked for.
  high: "`docs/VISION_AND_ORIGIN.md` + `docs/FRAMEWORK_ARCHITECTURE.md` verified by CI structural-discipline tests."
---

# Human-Led Verbatim Prompt Ledger & Decision Traceability (`PROMPT -> ADR -> PM`)

## Summary

Evaluates human-led verbatim prompt ledger & decision traceability (`prompt -> adr -> pm`) within Agent Instructions, Skills & Human-Led Traceability (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: ADRs and backlog items document major architectural choices cleanly. Weak posture looks like: Agents invent features autonomously with zero record of what the human governor actually asked for.

## Why It Matters

Meeting this bar strengthens agent instructions, skills & human-led traceability outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because human-led verbatim prompt ledger & decision traceability (`prompt -> adr -> pm`) represents a distinct, verifiable capability inside AI & Agentic Development Governance that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Intent-to-Code Traceability, Human-Above-the-Loop Audit Trails.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Record every human instruction verbatim and trace it to ADRs, Initiatives, Epics, Stories, and Tasks.
- **When to relax**: Apply proportionally — Prevents unrequested agent drift and preserves complete decision accountability (Habit 7).

## References & Further Reading

- **[NIST AI Risk Management Framework (AI RMF 1.0)](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Govern, Map, Measure, Manage)
  - *Why read:* Establishes structured lifecycle accountability and measurement for AI-assisted systems.
  - *Agent research hint:* Evaluate `ai.gov.human-led-prompt-traceability` (internal-repo) against: ADRs and backlog items document major architectural choices cleanly.
- **[Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)** — Anthropic (`article`, Workflows, Guardrails & Simplicity)
  - *Why read:* Advocates simple, composable, inspectable agent workflows over opaque autonomous loops.
  - *Agent research hint:* Inspect agent instruction files, tool permissions, retry bounds, and fallback paths for simplicity and safety.

## Best Practices

- Record every human instruction verbatim and trace it to ADRs, Initiatives, Epics, Stories, and Tasks.

## Considerations

- Prevents unrequested agent drift and preserves complete decision accountability (Habit 7).

## Evaluation Methods

- Verify `VISION_AND_ORIGIN.md`, `FRAMEWORK_ARCHITECTURE.md`, and `structural-discipline.test.mjs`.

## Improvement Playbook

- Step 1: Capture every human directive verbatim before translating into engineering plans
- Step 2: Cross-link prompts -> ADRs -> backlog epics cleanly
- Step 3: Verify traceability integrity via structural tests and clean shard pruning
