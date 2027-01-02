---
id: rel.sec.supply-chain-and-secret-scanning
weight: 0.9
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:sec-supply-chain"
component: ci-security
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Inspects `.github/workflows/` and repo manifests for dedicated secret scanning (`gitleaks`/`trufflehog`), SAST (`bandit`/`semgrep`), Dependabot, and signed provenance SBOMs."
persona:
  role: "Supply-Chain & DevSecOps Auditor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Secret Scanning CI
    - Dependabot / SAST
    - Cryptographic SBOMs
docsToFollow:
  - .github/workflows/ci.yml
  - pyproject.toml
  - package.json
slotAnchors:
  msp: "Manual dependency review and `.gitignore` exclusion of local secrets."
  benchmark: "AST lint + `.env` separation paired with automated PR CI workflow checks."
  aaa: "Dedicated secret scanning (`gitleaks`), SAST (`bandit`/`semgrep`), Dependabot alerts, and signed SLSA/SBOM artifacts on releases."
  low: No secret scanning, stale lockfiles, and unpinned third-party GitHub Action SHAs.
  high: PR CI running secret-scan + SAST + SBOM generation alongside AST lint gates.
---

# Automated Secret Scanning, SAST & Supply-Chain Attestation

## Summary

Evaluates automated secret scanning, sast & supply-chain attestation within Security Hygiene, Permission Boundaries & Safe Execution (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: AST lint + `.env` separation paired with automated PR CI workflow checks. Weak posture looks like: No secret scanning, stale lockfiles, and unpinned third-party GitHub Action SHAs.

## Why It Matters

Meeting this bar strengthens security hygiene, permission boundaries & safe execution outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because automated secret scanning, sast & supply-chain attestation represents a distinct, verifiable capability inside Reliability, Observability & Operational Safety that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in NIST SSDF (SP 800-218), SLSA Build Provenance.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Automate secret scanning, SAST, and dependency update policies on every PR to main.
- **When to relax**: Apply proportionally — Surfacing missing CI secret scanners honestly prevents false S-Tier security confidence.

## References & Further Reading

- **[Site Reliability Engineering](https://sre.google/sre-book/table-of-contents/)** — Betsy Beyer, Chris Jones, Jennifer Petoff, Niall Murphy (`book`, Embracing Risk & Effective Troubleshooting)
  - *Why read:* Establishes practical engineering habits for SLOs, error budgets, observability, and calm incident recovery.
  - *Agent research hint:* Evaluate `rel.sec.supply-chain-and-secret-scanning` (internal-repo) against: AST lint + `.env` separation paired with automated PR CI workflow checks.
- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Configuration, Secrets & Validation)
  - *Why read:* Provides concrete, verifiable security controls aligned to repository risk tiers.
  - *Agent research hint:* Audit input validation, credential handling, subprocess safety, and boundary trust assumptions.

## Best Practices

- Automate secret scanning, SAST, and dependency update policies on every PR to main.

## Considerations

- Surfacing missing CI secret scanners honestly prevents false S-Tier security confidence.

## Evaluation Methods

- Check `.github/workflows/` and `.github/` for automated security scanners and Dependabot configs.

## Improvement Playbook

- Step 1: Enable automated secret scanning (Gitleaks/TruffleHog) on every PR workflow
- Step 2: Add CycloneDX SBOM export for public release workflows
- Step 3: Pin third-party GitHub Actions to commit SHAs and enable Dependabot
