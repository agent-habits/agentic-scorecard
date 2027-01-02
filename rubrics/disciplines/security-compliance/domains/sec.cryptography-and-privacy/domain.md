---
id: sec.cryptography-and-privacy
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: Application Security Architect
  personality: Evidence-driven, anti-inflationary, and rigorous.
  expertise:
    - "Cryptography, Privacy & Audit Logging"
    - Governance Verification
docsToFollow:
  - SECURITY.md
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: sec.crypto.privacy
    title: "Cryptography, Privacy & Audit Logging"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: Application Security Architect
      personality: Concise and evidence-focused.
      expertise:
        - "Cryptography, Privacy & Audit Logging"
    docsToFollow:
      - SECURITY.md
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
    bestPractices:
      - "Verify every criterion in cryptography, privacy & audit logging."
    considerations:
      - Avoid redundant checks across sibling categories.
    evaluationMethods:
      - Automated probe check
    criteriaIds:
      - sec.crypto.modern-algorithms-and-key-management
      - sec.priv.pii-minimization-and-audit-logging
---

# Cryptography, Privacy & Audit Logging

## Summary

Governs cryptography, privacy & audit logging under Security, AppSec & Supply-Chain Governance so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong cryptography, privacy & audit logging means teams maintain verifiable standards across cryptography, privacy & audit logging. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent cryptography, privacy & audit logging reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about security compliance quality.

## Justification

Included under Security, AppSec & Supply-Chain Governance because cryptography, privacy & audit logging catches failure modes that generic code metrics miss, viewed through the lens of Application Security Architect.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in OWASP ASVS, NIST SSDF (SP 800-218), and the OpenSSF SLSA supply-chain framework.
- **Pragmatic delivery**: Start with the highest-signal baseline: Maintain verifiable standards across cryptography, privacy & audit logging.
- **When to relax**: Adapt proportionality carefully — Balance depth and maintainability inside sec.cryptography-and-privacy.

## References & Further Reading

- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Application Security Verification)
  - *Why read:* Authoritative verification baseline organized by application risk level.
  - *Agent research hint:* Audit auth/validation, dependency pinning, crypto primitives, and privacy notes.
- **[NIST SSDF (SP 800-218)](https://csrc.nist.gov/publications/detail/sp/800-218/final)** — NIST (`standard`, Secure Software Development)
  - *Why read:* Industry-standard practices for embedding security throughout the SDLC.
  - *Agent research hint:* Check CI security workflows, lockfiles, SECURITY.md, and vulnerability reporting.

## Best Practices

- Maintain verifiable standards across cryptography, privacy & audit logging.

## Considerations

- Balance depth and maintainability inside sec.cryptography-and-privacy.

## Evaluation Methods

- Deterministic probes and structured review.
