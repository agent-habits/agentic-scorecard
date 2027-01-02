---
id: habits.ops.system-outcomes-and-deferral-telemetry
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: external-operational
probeId: "probe:external-agent-habits-ops"
component: external-api-connectors
externalConnector:
  system: agent-habits-operational-governance-feed
  ingestionModes:
    - api-query
    - human-report-ingestion
    - custom-provider
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies `docs/templates/operational/*` contracts and `.repo-scoring/reports/external-operational.report.json` ingestion."
  comprehensive: Audits live external deferral/rollback telemetry connectors vs. static templates honestly.
persona:
  role: Agent Habits Operational Telemetry Assessor
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Operational Deferral Audits
    - System-Level Outcome Measurement
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - docs/templates/operational/README.md
slotAnchors:
  msp: Human maintainer periodically reviews operational PR history for agent compliance.
  benchmark: Structured operational attestation or template tracks PR deferral compliance and rollback rates.
  aaa: "Live external operational feeds verifying 100% deferral compliance, 0 unauthorized irreversible actions, and measurable system-level outcomes."
  low: Agents silently push breaking changes to production with no operational audit trail.
  high: "Live `agent-habits` operational feed feeding real deferral & rollback telemetry into `external-operational.report.json`."
operationalNote: "Operational by nature: system-wide outcomes, rollback frequency, and cognitive load cannot be proven from static repository files alone."
---

# Operational Evidence: Live Deferral Compliance & System Outcomes

## Summary

Evaluates operational evidence: live deferral compliance & system outcomes within Habit 5: Optimizes for System Outcomes (external-operational) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Structured operational attestation or template tracks PR deferral compliance and rollback rates. Weak posture looks like: Agents silently push breaking changes to production with no operational audit trail.

## Why It Matters

Meeting this bar strengthens habit 5: optimizes for system outcomes outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because operational evidence: live deferral compliance & system outcomes represents a distinct, verifiable capability inside Agentic Systems Habits & Governance (`agent-habits.github.io`) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Agent Habits Operational Attestation, Live Telemetry Reinforcement.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Register operational data via `docs/templates/operational/` to verify live Habit 4, 5 & 7 compliance.
- **When to relax**: Apply proportionally — Logically separated into `.repo-scoring/reports/external-operational.report.json` and connected under `agent-habits`.

## References & Further Reading

- **[The Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H1 through H7 Overview)
  - *Why read:* Canonical definition and rationale for all seven behavioral habits evaluated across this discipline.
  - *Agent research hint:* Evaluate `habits.ops.system-outcomes-and-deferral-telemetry` (external-operational) against: Structured operational attestation or template tracks PR deferral compliance and rollback rates.
- **[Human-in-the-Loop & Operational Safety — Google SRE](https://sre.google/sre-book/automation-at-google/)** — Google SRE (`guide`, Automation & Toil Reduction)
  - *Why read:* Explains why safe automation preserves operator visibility, overrides, and gradual autonomy.
  - *Agent research hint:* Check both static configuration signals and operational evidence tracks separately without conflating them.

## Best Practices

- Register operational data via `docs/templates/operational/` to verify live Habit 4, 5 & 7 compliance.

## Considerations

- Logically separated into `.repo-scoring/reports/external-operational.report.json` and connected under `agent-habits`.

## Evaluation Methods

- Ingest external operational telemetry or human attestation payload.

## Improvement Playbook

- Step 1: Export operational deferral, rollback, and review-turn stats from runtime pipelines
- Step 2: Ingest signed summaries via `docs/templates/operational/` or `/v1/operational`
- Step 3: Reconcile static Habit 1-7 scores against observed production behavior
