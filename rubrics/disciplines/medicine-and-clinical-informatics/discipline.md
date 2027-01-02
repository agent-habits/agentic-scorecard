---
id: medicine-and-clinical-informatics
weight: 0.9
scope: extended
origin: extended
maturityStatus: stub
tiers:
  - comprehensive
curriculumSources:
  - "AAMC & Stanford Biomedical Informatics"
  - "HL7 FHIR R4/R5 Specification"
  - "HIPAA Safe Harbor De-Identification"
disclaimer: "Non-diagnostic informational stub only. This framework does not provide medical advice, clinical validation, or regulatory certification."
enhancementUrl: "https://github.com/agent-habits/agentic-scorecard/issues/new?template=rubric_proposal.yml"
persona:
  role: "Clinical Informatics & Biomedical Data Governance Stub Reviewer"
  personality: "Safety-first, strictly non-diagnostic, focused on PHI hygiene and interoperability."
  expertise:
    - "PHI De-Identification"
    - "HL7 FHIR Schemas"
    - "Biostatistical Reporting"
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
domainIds:
  - med.clinical-data-and-safety
industryStandards:
  - "HL7 FHIR Interoperability"
  - "HIPAA De-Identification Guidance"
  - "CONSORT / STROBE Reporting"
---

# Medicine & Clinical Informatics

## Summary

Opt-in biomedical informatics stub acknowledging PHI de-identification, HL7/FHIR data interoperability, and biostatistical reporting hygiene.

## What It Means

Checks repository data schemas and privacy notes for healthcare/research software without asserting clinical safety.

## Why It Matters

Healthcare data carries acute privacy and patient-safety consequences that deserve explicit structural hygiene.

## Justification

Acknowledges clinical informatics transparently while keeping non-diagnostic disclaimers prominent.

## Perspectives & Trade-offs

- **Privacy & safety**: Never commit identifiable patient health information (PHI); use synthetic or de-identified fixtures.
- **Strict boundary**: Automated repository scoring cannot replace clinical trials, IRB review, or regulatory clearance.

## References & Further Reading

- **[HL7 FHIR Specification](https://hl7.org/fhir/)** — HL7 International (`standard`, Clinical Interoperability)
  - *Why read:* Canonical data exchange standard for clinical systems.
  - *Agent research hint:* Inspect schemas for FHIR resource mappings or profiles.
- **[HHS De-Identification Guidance](https://www.hhs.gov/hipaa/for-professionals/privacy/special-topics/de-identification/index.html)** — U.S. HHS (`standard`, HIPAA Safe Harbor)
  - *Why read:* Defines baseline criteria for removing PHI identifiers.
  - *Agent research hint:* Check sample datasets and fixtures for synthetic/de-identified markers.

## Best Practices

- Document explicit scope, assumptions, and authoritative curriculum references for Medicine & Clinical Informatics and tie claims to inspectable repository artifacts.

## Considerations

- Opt-in evaluation (`--disciplines medicine-and-clinical-informatics`). Apply proportionally to repository scope and risk; consult domain disclaimers where regulated.

## Evaluation Methods

- Repository artifact and metadata inspection
- Primary-source citation and scope review
- Structured domain peer review

## Improvement Playbook

- Step 1: Document explicit scope, assumptions, and primary syllabus references in repository docs.
- Step 2: Add repeatable verification checks or structured peer-review records tied to concrete files.

## Action Item Templates

- Add missing provenance, scope, or verification artifacts for `medicine-and-clinical-informatics`.

## Agent Instructions

- Evaluate `medicine-and-clinical-informatics` strictly against concrete repository evidence; note any missing primary references or disclaimers clearly.
