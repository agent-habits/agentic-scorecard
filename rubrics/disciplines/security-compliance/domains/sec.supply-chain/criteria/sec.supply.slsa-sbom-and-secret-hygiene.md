---
id: sec.supply.slsa-sbom-and-secret-hygiene
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.5
evidenceSource: internal-repo
probeId: "probe:industry.sec.supply"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Verifies CI secret scanning (`gitleaks`/`trufflehog`), lockfiles, dependency audits, and CycloneDX/SPDX SBOM generation."
persona:
  role: Supply-Chain Verification Judge
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - NIST SSDF
    - SLSA L2
    - SBOM
docsToFollow:
  - .github/workflows/
  - SECURITY.md
slotAnchors:
  msp: "`.gitignore` blocks `.env`/keys and dependency manifests exist."
  benchmark: Locked dependencies plus automated CVE or secret scan in CI.
  aaa: "`gitleaks` + CVE gate + SLSA provenance + CycloneDX SBOM published on every release."
  low: "Unpinned dependencies, missing `.env` ignores, and no CI security steps."
  high: "`gitleaks` + `trivy` + CycloneDX SBOM + Dependabot enabled cleanly in `.github/`."
---

# Secret Scanning, Vulnerability Audits & SBOM Generation

## Summary

Evaluates secret scanning, vulnerability audits & sbom generation within Software Supply Chain, Secrets & SBOM Integrity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Locked dependencies plus automated CVE or secret scan in CI. Weak posture looks like: Unpinned dependencies, missing `.env` ignores, and no CI security steps.

## Why It Matters

Meeting this bar strengthens software supply chain, secrets & sbom integrity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because secret scanning, vulnerability audits & sbom generation represents a distinct, verifiable capability inside Security, AppSec & Supply-Chain Governance that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in SLSA Level 2, NIST SSDF.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Fail PRs on secret detections or critical CVEs and attach signed SBOMs to releases.
- **When to relax**: Apply proportionally — Evaluated cleanly from `.github/workflows/`, `.gitignore`, and lockfiles.

## References & Further Reading

- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Application Security Verification)
  - *Why read:* Authoritative verification baseline organized by application risk level.
  - *Agent research hint:* Evaluate `sec.supply.slsa-sbom-and-secret-hygiene` (internal-repo) against: Locked dependencies plus automated CVE or secret scan in CI.
- **[NIST SSDF (SP 800-218)](https://csrc.nist.gov/publications/detail/sp/800-218/final)** — NIST (`standard`, Secure Software Development)
  - *Why read:* Industry-standard practices for embedding security throughout the SDLC.
  - *Agent research hint:* Check CI security workflows, lockfiles, SECURITY.md, and vulnerability reporting.

## Best Practices

- Fail PRs on secret detections or critical CVEs and attach signed SBOMs to releases.

## Considerations

- Evaluated cleanly from `.github/workflows/`, `.gitignore`, and lockfiles.

## Evaluation Methods

- Scan CI workflows for security/SBOM steps

## Improvement Playbook

- 1) Add `gitleaks/gitleaks-action` to PR CI
- 2) Commit dependency lockfile (`package-lock.json`/`uv.lock`)
- 3) Emit CycloneDX SBOM artifact in release CI

## Action Item Templates

- Add `gitleaks` & `cyclonedx` CI steps to `.github/workflows/ci.yml`

## Agent Instructions

Provide a ready-to-paste GitHub Actions YAML snippet adding secret scanning and dependency/SBOM checks.
