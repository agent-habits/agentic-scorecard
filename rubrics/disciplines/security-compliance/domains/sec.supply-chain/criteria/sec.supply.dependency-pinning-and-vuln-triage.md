---
id: sec.supply.dependency-pinning-and-vuln-triage
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:sec.supply.dependency-pinning-and-vuln-triage"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full dependency pinning & vulnerability triage with strict evidence verification."
persona:
  role: Supply-Chain Security Lead
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Supply-Chain Security Lead
    - SLSA Supply-Chain Levels
docsToFollow:
  - SECURITY.md
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
slotAnchors:
  msp: Project documents dependency policy and vulnerability reporting.
  benchmark: Zero unnecessary dependencies or lockfiles pin transitive versions.
  aaa: Automated SCA scanning, signed SBOMs, and SLSA provenance in CI.
  low: Unpinned floating dependencies with no vulnerability reporting policy.
  high: Zero runtime dependencies plus SECURITY.md disclosure workflow.
---

# Dependency Pinning & Vulnerability Triage

## Summary

Evaluates dependency pinning & vulnerability triage within Software Supply Chain, Secrets & SBOM Integrity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Zero unnecessary dependencies or lockfiles pin transitive versions. Weak posture looks like: Unpinned floating dependencies with no vulnerability reporting policy.

## Why It Matters

Meeting this bar strengthens software supply chain, secrets & sbom integrity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because dependency pinning & vulnerability triage represents a distinct, verifiable capability inside Security, AppSec & Supply-Chain Governance that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in SLSA Supply-Chain Levels, NIST SSDF.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Zero unnecessary dependencies or lockfiles pin transitive versions.
- **When to relax**: Apply proportionally — Verify concrete evidence for dependency pinning & vulnerability triage rather than aspirational prose.

## References & Further Reading

- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Application Security Verification)
  - *Why read:* Authoritative verification baseline organized by application risk level.
  - *Agent research hint:* Evaluate `sec.supply.dependency-pinning-and-vuln-triage` (internal-repo) against: Zero unnecessary dependencies or lockfiles pin transitive versions.
- **[NIST SSDF (SP 800-218)](https://csrc.nist.gov/publications/detail/sp/800-218/final)** — NIST (`standard`, Secure Software Development)
  - *Why read:* Industry-standard practices for embedding security throughout the SDLC.
  - *Agent research hint:* Check CI security workflows, lockfiles, SECURITY.md, and vulnerability reporting.

## Best Practices

- Zero unnecessary dependencies or lockfiles pin transitive versions.

## Considerations

- Verify concrete evidence for dependency pinning & vulnerability triage rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Maintain SECURITY.md and lock dependency trees
- Step 2: Minimize external runtime packages to reduce attack surface
