---
id: ai.agent-observability-and-operations
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: "Agent Operations (AgentOps) & Telemetry Director"
  personality: Data-driven analyst evaluating real-world agent execution logs, human review intervention rates, and operational reports.
  expertise:
    - Agent Execution Telemetry
    - PR Auto-Merge vs. Revert Ratios
    - Human Operational Attestations
docsToFollow:
  - docs/DISCIPLINE_ENHANCEMENT_PLAYBOOK.md
  - docs/FRAMEWORK_ARCHITECTURE.md
categories:
  - id: ai.ops.external-telemetry-and-slas
    title: "External Agent Execution Telemetry, Ticket System & CI Operations"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: External Operational Telemetry Judge
      personality: Evaluates ingested operational reports or live API queries from ticket, CI, and agent telemetry systems.
      expertise:
        - External API Ingestion
        - Human Operational Reports
        - Agent SLA Tracking
    docsToFollow:
      - docs/FRAMEWORK_ARCHITECTURE.md
      - docs/templates/operational/README.md
    bestPractices:
      - Provide structured external operational snapshots via API connectors or human input files.
    considerations:
      - "External operational evidence track (`external-operational`)."
    evaluationMethods:
      - Check external operational ingestion templates and live API connector readiness
    criteriaIds:
      - ai.ops.external-agent-and-pipeline-telemetry
      - ai.ops.context-budget-and-fallback-resilience
---

# External Operational Agent Telemetry & Cost Governance

## Summary

Evaluates context-window budgeting, timeout/fallback resilience, and operational telemetry for agent pipelines and live model runs.

## What It Means

Large repo scans chunk files cleanly, report token/latency telemetry, and degrade gracefully if a local model times out or runs out of VRAM.

## Why It Matters

Prevents silent truncation, wasted retries, and hanging UI requests during heavy AI reviews.

## Justification

Without visibility into token budgets and partial failures, users cannot trust whether an LLM actually read the code.

## Perspectives & Trade-offs

- **Canonical origin**: Derived from OpenTelemetry AI/LLM observability conventions and SRE graceful-degradation practices.
- **Pragmatic delivery**: Always display live progress, context size estimates, model used, and explicit fallback state when timeouts occur.
- **When to relax**: Offline static runs need only report that live LLM execution was skipped cleanly.

## References & Further Reading

- **[Anthropic: Context Engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)** — Anthropic (`article`, Context Windows & Budgets)
  - *Why read:* Explains keeping agent context high-signal instead of stuffing everything blindly.
  - *Agent research hint:* Inspect chunking limits, context estimation, and timeout/fallback behavior.
- **[Google SRE: Handling Overload](https://sre.google/sre-book/handling-overload/)** — Google SRE (`book`, Timeouts & Graceful Degradation)
  - *Why read:* Frames bounded queues and clear failure feedback under resource pressure.
  - *Agent research hint:* Verify LLM calls enforce explicit timeouts and record telemetry.

## Best Practices

- Ingest external operational telemetry via APIs or human operational reports into a logically separated External Operational Report connected by the same Discipline/Domain IDs.

## Considerations

- Strictly `external-operational` so offline local/PR checks never fail when external systems are unreachable.

## Evaluation Methods

- External API query connector or human operational report ingestion (`--external-data`)
