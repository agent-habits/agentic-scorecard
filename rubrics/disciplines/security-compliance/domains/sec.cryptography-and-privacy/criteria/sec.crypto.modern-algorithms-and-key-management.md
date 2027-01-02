---
id: sec.crypto.modern-algorithms-and-key-management
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:sec.crypto.modern-algorithms-and-key-management"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full modern hashing & safe secret management with strict evidence verification."
persona:
  role: Cryptography Reviewer
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Cryptography Reviewer
    - OWASP Cryptographic Storage
docsToFollow:
  - SECURITY.md
  - .env.example
slotAnchors:
  msp: No hardcoded credentials or weak hashes in production paths.
  benchmark: "SHA-256 integrity digests and git-ignored `.env` secret templates."
  aaa: Automated secret scanning, rotation docs, and signed attestations in CI.
  low: Plaintext API keys committed to source or MD5 used for integrity.
  high: "SHA-256 digests everywhere, `.env` git-ignored, zero hardcoded secrets."
---

# Modern Hashing & Safe Secret Management

## Summary

Evaluates modern hashing & safe secret management within Cryptography, Privacy & Audit Logging (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: SHA-256 integrity digests and git-ignored `.env` secret templates. Weak posture looks like: Plaintext API keys committed to source or MD5 used for integrity.

## Why It Matters

Meeting this bar strengthens cryptography, privacy & audit logging outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because modern hashing & safe secret management represents a distinct, verifiable capability inside Security, AppSec & Supply-Chain Governance that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in OWASP Cryptographic Storage, NIST SP 800-57.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: SHA-256 integrity digests and git-ignored `.env` secret templates.
- **When to relax**: Apply proportionally — Verify concrete evidence for modern hashing & safe secret management rather than aspirational prose.

## References & Further Reading

- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Application Security Verification)
  - *Why read:* Authoritative verification baseline organized by application risk level.
  - *Agent research hint:* Evaluate `sec.crypto.modern-algorithms-and-key-management` (internal-repo) against: SHA-256 integrity digests and git-ignored `.env` secret templates.
- **[NIST SSDF (SP 800-218)](https://csrc.nist.gov/publications/detail/sp/800-218/final)** — NIST (`standard`, Secure Software Development)
  - *Why read:* Industry-standard practices for embedding security throughout the SDLC.
  - *Agent research hint:* Check CI security workflows, lockfiles, SECURITY.md, and vulnerability reporting.

## Best Practices

- SHA-256 integrity digests and git-ignored `.env` secret templates.

## Considerations

- Verify concrete evidence for modern hashing & safe secret management rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Use SHA-256 for manifests, caches, and locks
- Step 2: Keep secrets strictly in git-ignored environment variables
