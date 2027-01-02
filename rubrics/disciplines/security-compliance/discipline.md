---
id: security-compliance
weight: 1.4
scope: extended
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Principal Application Security & Zero-Trust Architect"
  personality: Threat-model obsessed, assumes breach by default, demands verifiable policy gates over README promises.
  expertise:
    - OWASP ASVS L2
    - NIST SSDF (SP 800-218)
    - SLSA L2 Supply Chain
    - CycloneDX SBOM
    - OPA/Rego Policy Gates
docsToFollow:
  - SECURITY.md
  - .github/workflows/
  - docs/
domainIds:
  - sec.application-security
  - sec.supply-chain
  - sec.cryptography-and-privacy
---

# Security, AppSec & Supply-Chain Governance

## Summary

Evaluates application security controls, supply-chain integrity, cryptography hygiene, and privacy readiness across software repositories.

## What It Means

Security-mature repos enforce input validation, least-privilege CI permissions, dependency lockfiles/scanning, safe crypto defaults, and explicit privacy boundaries.

## Why It Matters

Vulnerabilities, compromised dependencies, and exposed personal data carry severe legal, financial, and trust consequences.

## Justification

Dedicated AppSec and supply-chain checks surface structural risks that basic functional testing never probes.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in OWASP ASVS, NIST SSDF (SP 800-218), and the OpenSSF SLSA supply-chain framework.
- **Pragmatic delivery**: Automate secret scanning, dependency updates, minimal CI token permissions, and safe standard crypto libraries before pursuing formal certifications.
- **When to relax**: Air-gapped static educational samples still keep secret hygiene while skipping multi-tenant compliance controls.

## References & Further Reading

- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Application Security Verification)
  - *Why read:* Authoritative verification baseline organized by application risk level.
  - *Agent research hint:* Audit auth/validation, dependency pinning, crypto primitives, and privacy notes.
- **[NIST SSDF (SP 800-218)](https://csrc.nist.gov/publications/detail/sp/800-218/final)** — NIST (`standard`, Secure Software Development)
  - *Why read:* Industry-standard practices for embedding security throughout the SDLC.
  - *Agent research hint:* Check CI security workflows, lockfiles, SECURITY.md, and vulnerability reporting.

## Best Practices

- Enforce least-privilege RBAC and input schema validation at every boundary.
- Automate secret scanning, SAST, dependency audits, and signed SBOM artifacts in CI.

## Considerations

- Applicable across SaaS backends, guardrails, APIs, CLI tools, and AI agent sandboxes (`--disciplines security-compliance`).

## Evaluation Methods

- Static AST injection & unsafe call scans
- Rego/AuthZ policy boundary checks
- CI secret-scanning & SBOM verification

## Improvement Playbook

- Step 1: Add root `SECURITY.md` + strict `.gitignore` secret protection
- Step 2: Enable `gitleaks`, Trivy/pip-audit/npm-audit, and CycloneDX SBOM in CI
- Step 3: Add negative AuthZ bypass & injection tests in `tests/`

## Action Item Templates

- [P0] Add `gitleaks` & CycloneDX SBOM workflow job
- [P1] Add explicit negative permission/RBAC denial tests per sensitive route

## Agent Instructions

Inspect entrypoints, auth middleware, subprocess/shell calls, and CI workflows; cite exact files/lines and supply concrete remediation steps tied to OWASP ASVS.
