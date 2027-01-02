---
id: med.phi.deidentification-and-clinical-privacy
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
probeId: probe:med.phi.deidentification-and-clinical-privacy
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "HIPAA Safe Harbor Guidance"
  - "HHS Privacy Standards"
persona:
  role: "PHI De-Identification & Synthetic Fixture Safety Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "PHI De-Identification & Synthetic Fixture Safety"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits PHI De-Identification & Synthetic Fixture Safety against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# PHI De-Identification & Synthetic Fixture Safety

## Summary

Checks whether biomedical repositories document non-diagnostic scope and use strictly synthetic or de-identified fixtures.

## What It Means

Keeps real patient identifiers completely out of source control and logs.

## Why It Matters

Prevents catastrophic privacy breaches in clinical software.

## Justification

Grounded in HIPAA Safe Harbor de-identification guidance.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in HIPAA Safe Harbor Guidance expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[HHS De-Identification](https://www.hhs.gov/hipaa/for-professionals/privacy/special-topics/de-identification/index.html)** — U.S. HHS (`standard`, Identifiers)
  - *Why read:* Lists 18 identifier categories to strip.
  - *Agent research hint:* Scan fixtures and docs for explicit synthetic data statements.
- **[HL7 FHIR Privacy](https://hl7.org/fhir/security.html)** — HL7 (`standard`, Security & Privacy)
  - *Why read:* Access and privacy expectations for clinical APIs.
  - *Agent research hint:* Check logs and error handlers for PHI redaction.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for phi de-identification & synthetic fixture safety.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Sample data lacks de-identification notes or risks containing real PHI.
- **5**: README notes research/non-diagnostic scope and synthetic test data. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Explicit de-identification policy and synthetic fixtures guard all tests. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Automated scanning checks commits and logs for identifier patterns. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Verified zero-PHI repository pipeline with formal governance sign-off notes.

## Best Practices

- Document explicit expectations and evidence sources for `med.phi.deidentification-and-clinical-privacy`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`deterministic-no-llm`).
