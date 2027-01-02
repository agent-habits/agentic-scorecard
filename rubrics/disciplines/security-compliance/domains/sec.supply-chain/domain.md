---
id: sec.supply-chain
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: "Supply-Chain & Secrets Governance Lead"
  personality: Zero tolerance for leaked tokens or unverified dependency trees.
  expertise:
    - SLSA Provenance
    - CycloneDX SBOM
    - Gitleaks
docsToFollow:
  - SECURITY.md
  - .github/workflows/
categories:
  - id: sec.cat.supply-hygiene
    title: "Secret Scanning & Provenance Attestation"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: Release Integrity Auditor
      personality: Verifies reproducible builds and clean secret history.
      expertise:
        - SLSA L2
        - CycloneDX
        - Secret Hygiene
    docsToFollow:
      - .github/workflows/
    bestPractices:
      - Pin dependencies and publish SBOM artifacts in CI.
    considerations:
      - Applies to Python, JS/TS, and containerized stacks.
    evaluationMethods:
      - "CI workflow & lockfile inspection"
    criteriaIds:
      - sec.supply.slsa-sbom-and-secret-hygiene
      - sec.supply.dependency-pinning-and-vuln-triage
---

# Software Supply Chain, Secrets & SBOM Integrity

## Summary

Governs software supply chain, secrets & sbom integrity under Security, AppSec & Supply-Chain Governance so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong software supply chain, secrets & sbom integrity means teams automate `gitleaks`, lockfiles, vulnerability scanning, and SBOM generation on every release. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent software supply chain, secrets & sbom integrity reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about security compliance quality.

## Justification

Included under Security, AppSec & Supply-Chain Governance because software supply chain, secrets & sbom integrity catches failure modes that generic code metrics miss, viewed through the lens of Supply-Chain & Secrets Governance Lead.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in OWASP ASVS, NIST SSDF (SP 800-218), and the OpenSSF SLSA supply-chain framework.
- **Pragmatic delivery**: Start with the highest-signal baseline: Automate `gitleaks`, lockfiles, vulnerability scanning, and SBOM generation on every release.
- **When to relax**: Adapt proportionality carefully — Protects contributors and downstream consumers identically.

## References & Further Reading

- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Application Security Verification)
  - *Why read:* Authoritative verification baseline organized by application risk level.
  - *Agent research hint:* Audit auth/validation, dependency pinning, crypto primitives, and privacy notes.
- **[NIST SSDF (SP 800-218)](https://csrc.nist.gov/publications/detail/sp/800-218/final)** — NIST (`standard`, Secure Software Development)
  - *Why read:* Industry-standard practices for embedding security throughout the SDLC.
  - *Agent research hint:* Check CI security workflows, lockfiles, SECURITY.md, and vulnerability reporting.

## Best Practices

- Automate `gitleaks`, lockfiles, vulnerability scanning, and SBOM generation on every release.

## Considerations

- Protects contributors and downstream consumers identically.

## Evaluation Methods

- Lockfile, secret-scan CI step, and SBOM inspection
