---
id: saas-cloud-platform
weight: 1.25
scope: extended
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Principal Cloud SaaS Architect & Staff SRE"
  personality: Champions 12-Factor statelessness, strict OpenAPI contracts, graceful degradation, and measurable SLO error budgets.
  expertise:
    - 12-Factor App
    - AWS/GCP Well-Architected
    - OpenAPI 3.1
    - Multi-Tenant Isolation
    - SRE SLOs
docsToFollow:
  - README.md
  - docker/docker-compose.yml
  - docs/
domainIds:
  - saas.cloud-architecture
  - saas.sre-and-operations
  - saas.release-and-resilience
---

# SaaS Architecture, Cloud APIs & SRE Operations

## Summary

Evaluates cloud-native service design, SRE operations, deployment resilience, and release safety across SaaS and backend platform repositories.

## What It Means

Mature cloud services define health/readiness probes, graceful shutdown, IaC reproducibility, rollback safety, SLOs, and multi-tenant isolation.

## Why It Matters

Operational defects in multi-user cloud services multiply rapidly across customers, SLAs, and cloud bills.

## Justification

SaaS reliability requires deployment, observability, and tenant-safety checks beyond single-node code quality.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in the Twelve-Factor App, Google SRE Book, and AWS/CNCF Well-Architected Reliability frameworks.
- **Pragmatic delivery**: Ship container healthchecks, structured logs, automated rollback notes, and clear env templates first.
- **When to relax**: Single-user local CLIs and static sites do not need Kubernetes or multi-region failover controls.

## References & Further Reading

- **[The Twelve-Factor App](https://12factor.net/)** — Adam Wiggins (`guide`, Factors I–XII)
  - *Why read:* Timeless checklist for portable, resilient cloud services.
  - *Agent research hint:* Check config separation, health checks, disposability, and structured logging.
- **[Google SRE Workbook](https://sre.google/workbook/table-of-contents/)** — Google SRE (`book`, SLOs, Alerting & Releases)
  - *Why read:* Practical patterns for reliable SaaS operations and safe rollouts.
  - *Agent research hint:* Look for IaC specs, rollback playbooks, and SLO/error-budget docs.

## Best Practices

- Externalize configuration via env vars, enforce idempotent API contracts, and track p95 latency/error budgets.

## Considerations

- Applies to web backends, full-stack SaaS apps, microservices, and containerized local services (`--disciplines saas-cloud-platform`).

## Evaluation Methods

- Container/12-Factor inspection
- API/schema migration checks
- Healthcheck & observability probes

## Improvement Playbook

- Step 1: Add `/healthz` + `/readyz` probes & structured JSON logs
- Step 2: Version OpenAPI schemas + DB migrations
- Step 3: Define p95 latency & availability SLO gates in CI

## Action Item Templates

- [P1] Add OpenAPI schema contract test + `/readyz` dependency healthcheck
- [P1] Add DB migration up/down smoke test in CI

## Agent Instructions

Audit backend routes, DB migrations, Docker/env parity, and observability hooks; give concrete architectural refactors tied to 12-Factor and SRE SLOs.
