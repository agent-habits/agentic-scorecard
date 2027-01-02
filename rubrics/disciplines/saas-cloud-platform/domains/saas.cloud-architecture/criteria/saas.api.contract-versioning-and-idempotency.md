---
id: saas.api.contract-versioning-and-idempotency
weight: 1.0
origin: extended
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.5
evidenceSource: internal-repo
probeId: "probe:industry.saas.api"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Verifies typed request/response models and schema migration tracking.
  comprehensive: Audits OpenAPI contract snapshot tests, bounded pagination, and idempotency/retry semantics.
persona:
  role: "API Contract & Data Lead"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - OpenAPI 3.1
    - Schema Evolution
    - Idempotency
docsToFollow:
  - README.md
slotAnchors:
  msp: Consistent JSON response shapes and HTTP status codes on main routes.
  benchmark: Typed request/response schemas and versioned DB migration scripts.
  aaa: CI-enforced OpenAPI backward-compatibility checks, cursor pagination, and idempotency tests.
  low: "Unbounded `SELECT *` endpoints returning inconsistent ad-hoc dicts."
  high: Strict FastAPI/Zod OpenAPI spec + Alembic CI migration test + typed client generation.
---

# API Contracts, Migrations & Pagination Discipline

## Summary

Evaluates api contracts, migrations & pagination discipline within Statelessness, Tenant Boundaries & API Contracts (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Typed request/response schemas and versioned DB migration scripts. Weak posture looks like: Unbounded `SELECT *` endpoints returning inconsistent ad-hoc dicts.

## Why It Matters

Meeting this bar strengthens statelessness, tenant boundaries & api contracts outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because api contracts, migrations & pagination discipline represents a distinct, verifiable capability inside SaaS Architecture, Cloud APIs & SRE Operations that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in OpenAPI 3.1, Stripe/Google API Design Guide.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Validate API responses against OpenAPI contracts and bound all list endpoints with pagination.
- **When to relax**: Apply proportionally — Prevents silent frontend/client breakages.

## References & Further Reading

- **[The Twelve-Factor App](https://12factor.net/)** — Adam Wiggins (`guide`, Factors I–XII)
  - *Why read:* Timeless checklist for portable, resilient cloud services.
  - *Agent research hint:* Evaluate `saas.api.contract-versioning-and-idempotency` (internal-repo) against: Typed request/response schemas and versioned DB migration scripts.
- **[Google SRE Workbook](https://sre.google/workbook/table-of-contents/)** — Google SRE (`book`, SLOs, Alerting & Releases)
  - *Why read:* Practical patterns for reliable SaaS operations and safe rollouts.
  - *Agent research hint:* Look for IaC specs, rollback playbooks, and SLO/error-budget docs.

## Best Practices

- Validate API responses against OpenAPI contracts and bound all list endpoints with pagination.

## Considerations

- Prevents silent frontend/client breakages.

## Evaluation Methods

- Check models, migrations, and API contract tests

## Improvement Playbook

- 1) Export versioned OpenAPI spec in CI
- 2) Add schema snapshot & error-envelope tests
- 3) Enforce pagination + `Idempotency-Key` on writes

## Action Item Templates

- Add API contract regression & standardized error-envelope tests

## Agent Instructions

Inspect API routers/schemas and list concrete missing pagination, versioning, or contract tests.
