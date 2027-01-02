---
id: ai.ops.external-agent-and-pipeline-telemetry
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: external-operational
probeId: "probe:external-agent-ops-telemetry"
component: external-api-connectors
externalConnector:
  system: agent-telemetry-and-ticket-ops
  ingestionModes:
    - api-query
    - human-report-ingestion
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies `evidenceSource: external-operational` track isolation and `docs/templates/operational/*` payload ingestion into `.repo-scoring/reports/external-operational.report.json`."
  comprehensive: Audits live external API query connectors vs. static JSON templates honestly.
persona:
  role: "External AgentOps & Pipeline Telemetry Assessor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - External Ticket/CI APIs
    - Agent Session Telemetry
    - Human Operational Reports
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - docs/DISCIPLINE_ENHANCEMENT_PLAYBOOK.md
  - docs/templates/operational/README.md
slotAnchors:
  msp: Basic human operational summary or manual ticket/CI status check is recorded.
  benchmark: Periodic operational report ingested with verified CI pass rates and ticket completion metrics.
  aaa: Live read-only REST/GraphQL operational connectors linking real ticket velocity, CI stability, and agent PR quality automatically.
  low: No visibility into external ticket status, cloud CI flake rates, or agent operational failures.
  high: "Automated REST/GraphQL external telemetry connectors feeding `.repo-scoring/reports/external-operational.report.json`."
---

# External Agent Telemetry, Ticket System Sync & Operational SLA Attestation

## Summary

Evaluates external agent telemetry, ticket system sync & operational sla attestation within External Operational Agent Telemetry & Cost Governance (external-operational) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Periodic operational report ingested with verified CI pass rates and ticket completion metrics. Weak posture looks like: No visibility into external ticket status, cloud CI flake rates, or agent operational failures.

## Why It Matters

Meeting this bar strengthens external operational agent telemetry & cost governance outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because external agent telemetry, ticket system sync & operational sla attestation represents a distinct, verifiable capability inside AI & Agentic Development Governance that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in OpenTelemetry GenAI Semantic Conventions, Operational Agent SLA Governance.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Connect external ticket/CI/agent telemetry via API query or ingest structured human operational reports cleanly.
- **When to relax**: Apply proportionally — Strictly `external-operational`; logically separated into `.repo-scoring/reports/external-operational.report.json`.

## References & Further Reading

- **[NIST AI Risk Management Framework (AI RMF 1.0)](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Govern, Map, Measure, Manage)
  - *Why read:* Establishes structured lifecycle accountability and measurement for AI-assisted systems.
  - *Agent research hint:* Evaluate `ai.ops.external-agent-and-pipeline-telemetry` (external-operational) against: Periodic operational report ingested with verified CI pass rates and ticket completion metrics.
- **[Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)** — Anthropic (`article`, Workflows, Guardrails & Simplicity)
  - *Why read:* Advocates simple, composable, inspectable agent workflows over opaque autonomous loops.
  - *Agent research hint:* Inspect agent instruction files, tool permissions, retry bounds, and fallback paths for simplicity and safety.

## Best Practices

- Connect external ticket/CI/agent telemetry via API query or ingest structured human operational reports cleanly.

## Considerations

- Strictly `external-operational`; logically separated into `.repo-scoring/reports/external-operational.report.json`.

## Evaluation Methods

- Ingest external operational JSON/Markdown report or query external ticket/CI telemetry endpoint.

## Improvement Playbook

- Step 1: Ingest external agent runtime costs, error rates, and PR rework ratios via REST/JSON feeds
- Step 2: Store operational evidence cleanly in SQLite/JSON separate from static code scores
- Step 3: Reconcile predicted agent readiness against real delivery outcomes
