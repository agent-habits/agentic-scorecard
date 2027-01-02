---
id: sec.authz.least-privilege-and-policy-gates
weight: 1.0
origin: extended
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.5
evidenceSource: internal-repo
probeId: "probe:industry.sec.authz"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies policy/auth definitions (`policy`, `auth`, `.rego`) and deny-path tests."
  comprehensive: Audits default-deny isolation, cross-tenant authorization boundaries, and Rego/unit policy suites.
persona:
  role: Zero-Trust Authorization Assessor
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - OWASP ASVS V4
    - OPA/Rego
    - Tenant Isolation
docsToFollow:
  - SECURITY.md
slotAnchors:
  msp: Basic authentication or policy module exists on core routes.
  benchmark: Explicit deny-by-default checks backed by automated allow/deny tests.
  aaa: "Declarative policy-as-code (OPA/Cedar/RBAC) with 100% route authorization test coverage."
  low: Admin endpoints callable without token or role assertions.
  high: "Declarative `.rego` / RBAC policy tests verifying every privileged and cross-tenant boundary."
---

# Least-Privilege Authorization & Guardrail Policy Tests

## Summary

Evaluates least-privilege authorization & guardrail policy tests within Application & Authorization Integrity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Explicit deny-by-default checks backed by automated allow/deny tests. Weak posture looks like: Admin endpoints callable without token or role assertions.

## Why It Matters

Meeting this bar strengthens application & authorization integrity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because least-privilege authorization & guardrail policy tests represents a distinct, verifiable capability inside Security, AppSec & Supply-Chain Governance that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in OWASP ASVS V4 Access Control, NIST Zero Trust SP 800-207.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Deny by default and assert authorization failures explicitly in automated tests.
- **When to relax**: Apply proportionally — Critical for SaaS APIs and agent guardrails.

## References & Further Reading

- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Application Security Verification)
  - *Why read:* Authoritative verification baseline organized by application risk level.
  - *Agent research hint:* Evaluate `sec.authz.least-privilege-and-policy-gates` (internal-repo) against: Explicit deny-by-default checks backed by automated allow/deny tests.
- **[NIST SSDF (SP 800-218)](https://csrc.nist.gov/publications/detail/sp/800-218/final)** — NIST (`standard`, Secure Software Development)
  - *Why read:* Industry-standard practices for embedding security throughout the SDLC.
  - *Agent research hint:* Check CI security workflows, lockfiles, SECURITY.md, and vulnerability reporting.

## Best Practices

- Deny by default and assert authorization failures explicitly in automated tests.

## Considerations

- Critical for SaaS APIs and agent guardrails.

## Evaluation Methods

- Policy module & negative AuthZ test verification

## Improvement Playbook

- 1) Centralize AuthZ policy decision helper
- 2) Enforce deny-by-default middleware
- 3) Add cross-tenant & role-escalation unit tests

## Action Item Templates

- Add deny-by-default authorization regression tests covering unauthenticated & cross-tenant access

## Agent Instructions

Trace routes/tools and ensure every privileged action checks explicit scoped permissions before mutation.
