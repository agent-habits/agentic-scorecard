---
id: legal-licensing-and-regulatory
weight: 1.15
scope: extended
origin: extended
maturityStatus: beta
tiers:
  - comprehensive
curriculumSources:
  - "SPDX License List & ISO/IEC 5962"
  - "OpenChain ISO/IEC 5230"
  - "GDPR Data Minimization Principles"
disclaimer: "Engineering hygiene checks only; not formal legal advice. Consult qualified counsel for legal decisions."
enhancementUrl: "https://github.com/agent-habits/agentic-scorecard/issues/new?template=rubric_proposal.yml"
persona:
  role: "Open-Source Licensing & Privacy Hygiene Auditor"
  personality: "Careful, factual, never giving legal advice—focused on concrete repo hygiene."
  expertise:
    - "SPDX Licenses"
    - "SBOM & Notices"
    - "Privacy & Data Minimization"
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
domainIds:
  - legal.oss-licensing-and-attribution
  - legal.privacy-and-data-compliance
industryStandards:
  - "SPDX License Standard"
  - "OpenChain ISO/IEC 5230"
  - "GDPR Privacy by Design"
---

# OSS Licensing, IP & Privacy Compliance

## Summary

Evaluates SPDX license declarations, third-party notices, SBOM transparency, data minimization, and PII/secret handling hygiene.

## What It Means

Checks concrete software artifacts that reduce legal and privacy surprises during distribution or enterprise adoption.

## Why It Matters

Missing license headers, undeclared copyleft dependencies, or unnecessary PII storage can block adoption abruptly.

## Justification

Operationalizes OpenChain ISO/IEC 5230 and GDPR privacy-by-design engineering practices.

## Perspectives & Trade-offs

- **Compliance readiness**: Clear LICENSE, SPDX identifiers, and minimal data collection save legal review cycles.
- **Engineering reality**: Keep zero-dependency tools lean so license and privacy footprints stay naturally small.

## References & Further Reading

- **[SPDX Specification](https://spdx.dev/specifications/)** — Linux Foundation (`standard`, License Expressions)
  - *Why read:* Machine-readable license identifiers for packages and files.
  - *Agent research hint:* Check package manifests and LICENSE files for SPDX ids.
- **[GDPR Key Principles](https://gdpr-info.eu/art-5-gdpr/)** — EU GDPR (`standard`, Article 5 Data Minimization)
  - *Why read:* Collect only strictly necessary data with defined retention.
  - *Agent research hint:* Inspect storage code for unnecessary PII collection.

## Best Practices

- Document explicit scope, assumptions, and authoritative curriculum references for OSS Licensing, IP & Privacy Compliance and tie claims to inspectable repository artifacts.

## Considerations

- Opt-in evaluation (`--disciplines legal-licensing-and-regulatory`). Apply proportionally to repository scope and risk; consult domain disclaimers where regulated.

## Evaluation Methods

- Repository artifact and metadata inspection
- Primary-source citation and scope review
- Structured domain peer review

## Improvement Playbook

- Step 1: Document explicit scope, assumptions, and primary syllabus references in repository docs.
- Step 2: Add repeatable verification checks or structured peer-review records tied to concrete files.

## Action Item Templates

- Add missing provenance, scope, or verification artifacts for `legal-licensing-and-regulatory`.

## Agent Instructions

- Evaluate `legal-licensing-and-regulatory` strictly against concrete repository evidence; note any missing primary references or disclaimers clearly.
