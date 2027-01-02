---
id: saas.arch.tenant-isolation-and-statelessness
weight: 1.0
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.5
evidenceSource: internal-repo
probeId: "probe:industry.saas.arch"
tierEvaluation:
  lite: "Verifies `.env.example` config externalization and reproducible startup (`Dockerfile`/`docker-compose.yml`)."
  standard: "Verifies healthchecks, `.dockerignore` build hygiene, and scoped data boundaries."
  comprehensive: Audits stateless worker readiness, zero local disk lock-in, and multi-tenant isolation tests.
persona:
  role: 12-Factor Architecture Judge
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - 12-Factor App
    - Container Parity
docsToFollow:
  - docker/docker-compose.yml
  - .env.example
slotAnchors:
  msp: App starts reproducibly via env config without hardcoded hosts or passwords.
  benchmark: "Containerized dev/prod parity with `.env.example`, `.dockerignore`, and DB migrations."
  aaa: Non-root hardened containers, graceful SIGTERM shutdown, and proven multi-tenant isolation tests.
  low: Hardcoded localhost DB credentials and 2GB node_modules copied into Docker builds.
  high: "Multi-stage non-root Dockerfile + `.dockerignore` + Alembic/Prisma migrations + tenant isolation tests."
---

# 12-Factor Parity, Container Hygiene & Isolation Boundaries

## Summary

Evaluates 12-factor parity, container hygiene & isolation boundaries within Statelessness, Tenant Boundaries & API Contracts (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Containerized dev/prod parity with `.env.example`, `.dockerignore`, and DB migrations. Weak posture looks like: Hardcoded localhost DB credentials and 2GB node_modules copied into Docker builds.

## Why It Matters

Meeting this bar strengthens statelessness, tenant boundaries & api contracts outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because 12-factor parity, container hygiene & isolation boundaries represents a distinct, verifiable capability inside SaaS Architecture, Cloud APIs & SRE Operations that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in 12-Factor App (Factors I–IV, VI, IX), CIS Docker Benchmark.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Keep secrets out of images via `.dockerignore` + env vars and define explicit healthchecks.
- **When to relax**: Apply proportionally — Essential for portable SaaS & on-prem deployments.

## References & Further Reading

- **[The Twelve-Factor App](https://12factor.net/)** — Adam Wiggins (`guide`, Factors I–XII)
  - *Why read:* Timeless checklist for portable, resilient cloud services.
  - *Agent research hint:* Evaluate `saas.arch.tenant-isolation-and-statelessness` (internal-repo) against: Containerized dev/prod parity with `.env.example`, `.dockerignore`, and DB migrations.
- **[Google SRE Workbook](https://sre.google/workbook/table-of-contents/)** — Google SRE (`book`, SLOs, Alerting & Releases)
  - *Why read:* Practical patterns for reliable SaaS operations and safe rollouts.
  - *Agent research hint:* Look for IaC specs, rollback playbooks, and SLO/error-budget docs.

## Best Practices

- Keep secrets out of images via `.dockerignore` + env vars and define explicit healthchecks.

## Considerations

- Essential for portable SaaS & on-prem deployments.

## Evaluation Methods

- Inspect `.env.example`, `.dockerignore`, `Dockerfile`, `docker-compose.yml`

## Improvement Playbook

- 1) Add `.dockerignore` + `.env.example`
- 2) Add non-root `USER` and `HEALTHCHECK` to `Dockerfile`
- 3) Externalize uploads/state to DB/object storage

## Action Item Templates

- Add `HEALTHCHECK` + non-root `USER` in `Dockerfile` and tenant isolation integration test

## Agent Instructions

Check container configs and state handling; provide exact `Dockerfile`/config improvements.
