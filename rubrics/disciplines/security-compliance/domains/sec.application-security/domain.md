---
id: sec.application-security
weight: 1.1
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "AppSec Boundary & AuthZ Lead"
  personality: Refuses implicit trust, raw string SQL/shell interpolation, or untested permission checks.
  expertise:
    - Input Validation
    - RBAC / ABAC Policy
    - "Secret & PII Redaction"
docsToFollow:
  - SECURITY.md
categories:
  - id: sec.cat.appsec-controls
    title: "Input Hygiene & Least-Privilege Policy"
    weight: 1.0
    tiers:
      - lite
      - standard
      - comprehensive
    origin: extended
    persona:
      role: AppSec Reviewer
      personality: Demands concrete deny-by-default evidence.
      expertise:
        - OWASP Top 10
        - Policy-as-Code
    docsToFollow:
      - SECURITY.md
    bestPractices:
      - Pair strict schema parsing with declarative Rego/RBAC authorization tests.
    considerations:
      - Applies to both runtime services and agent tool wrappers.
    evaluationMethods:
      - Schema, AST, and AuthZ test audit
    criteriaIds:
      - sec.appsec.owasp-asvs-and-input-validation
      - sec.authz.least-privilege-and-policy-gates
---

# Application & Authorization Integrity

## Summary

Governs application & authorization integrity under Security, AppSec & Supply-Chain Governance so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong application & authorization integrity means teams validate all external inputs strictly via typed schemas and test AuthZ deny paths alongside allow paths. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent application & authorization integrity reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about security compliance quality.

## Justification

Included under Security, AppSec & Supply-Chain Governance because application & authorization integrity catches failure modes that generic code metrics miss, viewed through the lens of AppSec Boundary & AuthZ Lead.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in OWASP ASVS, NIST SSDF (SP 800-218), and the OpenSSF SLSA supply-chain framework.
- **Pragmatic delivery**: Start with the highest-signal baseline: Validate all external inputs strictly via typed schemas and test AuthZ deny paths alongside allow paths.
- **When to relax**: Adapt proportionality carefully — Covers HTTP APIs, MCP/agent tool execution, and CLI subprocess invocation.

## References & Further Reading

- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Application Security Verification)
  - *Why read:* Authoritative verification baseline organized by application risk level.
  - *Agent research hint:* Audit auth/validation, dependency pinning, crypto primitives, and privacy notes.
- **[NIST SSDF (SP 800-218)](https://csrc.nist.gov/publications/detail/sp/800-218/final)** — NIST (`standard`, Secure Software Development)
  - *Why read:* Industry-standard practices for embedding security throughout the SDLC.
  - *Agent research hint:* Check CI security workflows, lockfiles, SECURITY.md, and vulnerability reporting.

## Best Practices

- Validate all external inputs strictly via typed schemas and test AuthZ deny paths alongside allow paths.

## Considerations

- Covers HTTP APIs, MCP/agent tool execution, and CLI subprocess invocation.

## Evaluation Methods

- Negative AuthZ test scan
- Unsafe API/subprocess AST check
