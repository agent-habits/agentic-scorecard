---
id: sec.priv.pii-minimization-and-audit-logging
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:sec.priv.pii-minimization-and-audit-logging"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full pii minimization & non-sensitive audit logs with strict evidence verification."
persona:
  role: Privacy Engineering Lead
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Privacy Engineering Lead
    - GDPR Data Minimization
docsToFollow:
  - SECURITY.md
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
slotAnchors:
  msp: Logs and reports avoid dumping raw environment secrets or PII.
  benchmark: Local workstation paths scrubbed from exported public artifacts.
  aaa: Automated PII classifiers and retention policies govern stored telemetry.
  low: Full local paths, tokens, or personal payloads embedded in public reports.
  high: Privacy-checked exports with clean relative paths and zero secret leaks.
---

# PII Minimization & Non-Sensitive Audit Logs

## Summary

Evaluates pii minimization & non-sensitive audit logs within Cryptography, Privacy & Audit Logging (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Local workstation paths scrubbed from exported public artifacts. Weak posture looks like: Full local paths, tokens, or personal payloads embedded in public reports.

## Why It Matters

Meeting this bar strengthens cryptography, privacy & audit logging outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because pii minimization & non-sensitive audit logs represents a distinct, verifiable capability inside Security, AppSec & Supply-Chain Governance that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in GDPR Data Minimization, OWASP Logging Cheat Sheet.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Local workstation paths scrubbed from exported public artifacts.
- **When to relax**: Apply proportionally — Verify concrete evidence for pii minimization & non-sensitive audit logs rather than aspirational prose.

## References & Further Reading

- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Application Security Verification)
  - *Why read:* Authoritative verification baseline organized by application risk level.
  - *Agent research hint:* Evaluate `sec.priv.pii-minimization-and-audit-logging` (internal-repo) against: Local workstation paths scrubbed from exported public artifacts.
- **[NIST SSDF (SP 800-218)](https://csrc.nist.gov/publications/detail/sp/800-218/final)** — NIST (`standard`, Secure Software Development)
  - *Why read:* Industry-standard practices for embedding security throughout the SDLC.
  - *Agent research hint:* Check CI security workflows, lockfiles, SECURITY.md, and vulnerability reporting.

## Best Practices

- Local workstation paths scrubbed from exported public artifacts.

## Considerations

- Verify concrete evidence for pii minimization & non-sensitive audit logs rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Normalize file paths to repository-relative POSIX paths
- Step 2: Block secrets and local paths in export privacy scanners
