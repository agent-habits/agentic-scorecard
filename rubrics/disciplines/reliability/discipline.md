---
id: reliability
weight: 1.2
scope: core
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Principal Site Reliability & Governance Safety Engineer"
  personality: Cautious, observability-driven, focused on preventing silent regressions, unmeasured execution, and security leaks.
  expertise:
    - Longitudinal Telemetry
    - Regression Blocking
    - "SRE Latency & Coverage"
    - Safe Failure Modes
    - Permission Boundaries
    - Plan-Lock Persistence
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - docs/AGENT_HABITS_ALIGNMENT.md
  - docs/SRE_OBSERVABILITY_AND_COVERAGE.md
domainIds:
  - rel.observability-and-trends
  - rel.security-and-constraints
  - rel.persistence-and-recovery
  - rel.incident-and-resilience
industryStandards:
  - Google SRE Book (SLIs/SLOs/Error Budgets)
  - OWASP Secrets Management
  - OpenTelemetry Conventions
---

# Reliability, Observability & Operational Safety

## Summary

Evaluates whether the system behaves safely under real-world faults, exposes actionable diagnostics, protects secrets and boundaries, and recovers cleanly from failures.

## What It Means

A reliable system validates inputs, uses atomic writes and explicit timeouts, fails gracefully when dependencies go offline, and logs clear diagnostics explaining what broke and why. An unreliable system crashes silently, leaks credentials, corrupts state on interruption, or hangs indefinitely.

## Why It Matters

Downtime, data corruption, and secret leaks carry asymmetric cost: one bad failure can erase weeks of feature work and user trust. Clear telemetry and recovery paths also cut mean time to recovery (MTTR) when incidents inevitably happen.

## Justification

Correctness on the happy path hides fragile assumptions until production load, network blips, or bad config hit. Reliability governance surfaces those latent failure modes while they are cheap to fix.

## Perspectives & Trade-offs

- **Canonical origin**: Draws from the Google SRE Workbook, the OWASP Application Security Verification Standard (ASVS), and the Twelve-Factor App principles on disposability, config, and logs.
- **Pragmatic delivery**: Start with atomic saves, timeouts, secret scanning, and structured error messages before investing in multi-region failover or heavy enterprise SIEM pipelines.
- **When to relax**: Local read-only CLI tools with no persistent state or external network calls need minimal recovery machinery compared to stateful multi-tenant services.

## References & Further Reading

- **[Site Reliability Engineering](https://sre.google/sre-book/table-of-contents/)** — Betsy Beyer, Chris Jones, Jennifer Petoff, Niall Murphy (`book`, Embracing Risk & Effective Troubleshooting)
  - *Why read:* Establishes practical engineering habits for SLOs, error budgets, observability, and calm incident recovery.
  - *Agent research hint:* Look for atomic state updates, bounded timeouts, health checks, and actionable diagnostic error payloads.
- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Configuration, Secrets & Validation)
  - *Why read:* Provides concrete, verifiable security controls aligned to repository risk tiers.
  - *Agent research hint:* Audit input validation, credential handling, subprocess safety, and boundary trust assumptions.

## Best Practices

- Track score history over time and block regressions automatically.
- Instrument scan latency and repo coverage telemetry.
- Maintain strict permission, secret, and plan-lock hygiene.

## Considerations

- Habit 4 (Defers Irreversibility) and Habit 7 (Visible Accountability).

## Evaluation Methods

- History ledger & trend analyzer verification
- SRE observability scan
- Security boundary & supply-chain audit

## Improvement Playbook

- Step 1: Record longitudinal runs in SQLite/history ledger to catch score regressions
- Step 2: Instrument phase latency & authored repo coverage
- Step 3: Enforce `gitleaks` & zero hardcoded secrets in CI

## Action Item Templates

- [P0] Enable regression blocker gate against `main` baseline
- [P1] Wire read-only live CI & secret-scanning telemetry

## Agent Instructions

Verify failure recovery, observability telemetry, secret hygiene, and regression gating with exact line/workflow citations.
