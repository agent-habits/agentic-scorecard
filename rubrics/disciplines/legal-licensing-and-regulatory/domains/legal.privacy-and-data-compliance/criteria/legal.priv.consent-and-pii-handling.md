---
id: legal.priv.consent-and-pii-handling
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
probeId: probe:legal.priv.consent-and-pii-handling
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "OWASP Logging Cheat Sheet"
  - "NIST Privacy Framework"
persona:
  role: "Consent, Redaction & PII/Path Leak Prevention Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Consent, Redaction & PII/Path Leak Prevention"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Consent, Redaction & PII/Path Leak Prevention against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Consent, Redaction & PII/Path Leak Prevention

## Summary

Checks whether telemetry, external LLM calls, and exports require explicit opt-in and sanitize secrets or local paths.

## What It Means

Protects users from accidental data exfiltration during scans or publishing.

## Why It Matters

Makes local-first trust guarantees verifiable rather than rhetorical.

## Justification

Grounded in OWASP logging hygiene and opt-in telemetry principles.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in OWASP Logging Cheat Sheet expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)** — OWASP (`guide`, Redaction)
  - *Why read:* Prevents secrets/PII in logs and reports.
  - *Agent research hint:* Check token masking and export sanitization tests.
- **[NIST Privacy Framework](https://www.nist.gov/privacy-framework)** — NIST (`standard`, Communicate & Control)
  - *Why read:* Encourages explicit opt-in controls.
  - *Agent research hint:* Verify external API calls require explicit user configuration.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for consent, redaction & pii/path leak prevention.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: External transmissions or unredacted secrets/paths leak silently.
- **5**: Basic token masking and local-only defaults exist. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Pre-export privacy scans block secrets, tokens, and local workstation paths. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Explicit opt-in prompts gate every external AI/CI integration. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: End-to-end automated redaction and fail-closed export scans verified in CI.

## Best Practices

- Document explicit expectations and evidence sources for `legal.priv.consent-and-pii-handling`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`deterministic-no-llm`).
