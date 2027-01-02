---
id: legal.priv.data-minimization-and-retention
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:legal.priv.data-minimization-and-retention
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "GDPR Article 5"
  - "Privacy by Design"
persona:
  role: "Data Minimization & Local Retention Controls Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Data Minimization & Local Retention Controls"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Data Minimization & Local Retention Controls against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Data Minimization & Local Retention Controls

## Summary

Checks whether persisted stores collect only needed operational fields and provide clear retention or deletion controls.

## What It Means

Documents what gets saved locally and keeps outputs git-ignored.

## Why It Matters

Reduces breach blast radius and eases compliance audits.

## Justification

Derived from GDPR Article 5 data minimization and storage limitation.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in GDPR Article 5 expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[GDPR Article 5](https://gdpr-info.eu/art-5-gdpr/)** — EU GDPR (`standard`, Minimization)
  - *Why read:* Avoid unnecessary personal data retention.
  - *Agent research hint:* Inspect SQLite/JSON stores for unnecessary personal fields.
- **[OWASP Privacy Risks](https://owasp.org/www-project-top-10-privacy-risks/)** — OWASP (`standard`, Retention)
  - *Why read:* Highlights over-retention risks.
  - *Agent research hint:* Look for documented workspace cleanup or reset commands.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for data minimization & local retention controls.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Collects unnecessary personal data with no clear retention policy.
- **5**: State stays local and git-ignored with basic documentation. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Minimal operational fields are stored with clear deletion/reset guidance. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Automated retention pruning and schema audits run cleanly. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Exemplary zero-telemetry privacy-by-design with verified retention controls.

## Best Practices

- Document explicit expectations and evidence sources for `legal.priv.data-minimization-and-retention`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
