---
id: rel.ops.external-ci-stability-and-slas
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: external-operational
probeId: "probe:external-ci-stability"
component: external-api-connectors
externalConnector:
  system: ci-workflow-telemetry-feed
  ingestionModes:
    - api-query
    - human-report-ingestion
    - custom-provider
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: Evaluates external CI workflow pass rates, flake history, and rollback telemetry via API connector or external operational JSON templates.
persona:
  role: "CI Stability & Operational Resilience Assessor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - CI Run Telemetry
    - Flake Detection
    - External Operational Connectors
docsToFollow:
  - docs/templates/operational/ci-test-telemetry-api.template.json
  - docs/templates/operational/README.md
slotAnchors:
  msp: Manual inspection confirms recent CI runs pass on main.
  benchmark: Structured CI telemetry JSON payload records pass rate and flake metrics.
  aaa: Live read-only CI API connector polling workflow flake rates, retry frequency, and MTTR automatically.
  low: Flaky CI tests ignored with blind re-runs and zero visibility into workflow failure trends.
  high: "Automated GitHub Actions API telemetry feeding real-time stability metrics into `external-operational.report.json`."
---

# External CI Workflow Pass Rate, Flake History & Incident Recovery SLAs

## Summary

Evaluates external ci workflow pass rate, flake history & incident recovery slas within External CI Stability & Operational SLAs (external-operational) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Structured CI telemetry JSON payload records pass rate and flake metrics. Weak posture looks like: Flaky CI tests ignored with blind re-runs and zero visibility into workflow failure trends.

## Why It Matters

Meeting this bar strengthens external ci stability & operational slas outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because external ci workflow pass rate, flake history & incident recovery slas represents a distinct, verifiable capability inside Reliability, Observability & Operational Safety that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Google SRE Reliability Engineering, GitHub Actions Check-Run Telemetry.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Poll or ingest verified CI workflow success rates and flake ratios across main and PR branches.
- **When to relax**: Apply proportionally — Logically separated as `external-operational` so offline static runs stay clean.

## References & Further Reading

- **[Site Reliability Engineering](https://sre.google/sre-book/table-of-contents/)** — Betsy Beyer, Chris Jones, Jennifer Petoff, Niall Murphy (`book`, Embracing Risk & Effective Troubleshooting)
  - *Why read:* Establishes practical engineering habits for SLOs, error budgets, observability, and calm incident recovery.
  - *Agent research hint:* Evaluate `rel.ops.external-ci-stability-and-slas` (external-operational) against: Structured CI telemetry JSON payload records pass rate and flake metrics.
- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Configuration, Secrets & Validation)
  - *Why read:* Provides concrete, verifiable security controls aligned to repository risk tiers.
  - *Agent research hint:* Audit input validation, credential handling, subprocess safety, and boundary trust assumptions.

## Best Practices

- Poll or ingest verified CI workflow success rates and flake ratios across main and PR branches.

## Considerations

- Logically separated as `external-operational` so offline static runs stay clean.

## Evaluation Methods

- Check live GitHub Actions telemetry connector readiness and ingested external CI reports.

## Improvement Playbook

- Step 1: Keep external CI/operational connectors strictly separate from static offline probes
- Step 2: Ingest real workflow pass rate and flake statistics via `/v1/operational` or CLI flags
- Step 3: Reinforce composite reliability confidence only from signed CI evidence
