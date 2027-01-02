---
id: med.clinical-data-and-safety
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: "Clinical Informatics & Biomedical Data Governance Stub Reviewer"
  personality: "Safety-first, strictly non-diagnostic, focused on PHI hygiene and interoperability."
  expertise:
    - "Clinical Data Privacy, Standards & Reporting"
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: med.data.cat
    title: "Clinical Data Privacy, Standards & Reporting"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: "Clinical Informatics & Biomedical Data Governance Stub Reviewer"
      personality: Concise and evidence-focused.
      expertise:
        - "Clinical Data Privacy, Standards & Reporting"
    docsToFollow:
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
    bestPractices:
      - "Verify concrete repository evidence for every criterion in Clinical Data Privacy, Standards & Reporting."
    considerations:
      - Avoid redundant checks across sibling categories.
    evaluationMethods:
      - Structured artifact and primary-source review
    criteriaIds:
      - med.phi.deidentification-and-clinical-privacy
      - med.inter.fhir-standards-and-biostatistics
---

# Clinical Data Privacy, Standards & Reporting

## Summary

Checks PHI de-identification hygiene, FHIR schema alignment, and statistical reporting rigor.

## What It Means

Focuses on safe healthcare software fixtures and transparent biomedical reporting.

## Why It Matters

Protects patient privacy and clarifies study limitations early.

## Justification

Derived from biomedical informatics curricula (AAMC/Stanford).

## Perspectives & Trade-offs

- **Data protection**: Treat all health fixtures as sensitive unless proven synthetic.
- **Interoperability**: Prefer recognized standards (FHIR/LOINC/SNOMED) over proprietary payloads.

## References & Further Reading

- **[HL7 FHIR](https://hl7.org/fhir/)** — HL7 (`standard`, Resources)
  - *Why read:* Standard clinical data models.
  - *Agent research hint:* Check API schemas for FHIR profile references.
- **[CONSORT Reporting](https://www.equator-network.org/reporting-guidelines/consort/)** — EQUATOR Network (`standard`, Biostatistics)
  - *Why read:* Transparent clinical study reporting guideline.
  - *Agent research hint:* Check documentation for sample sizes, exclusions, and uncertainty.

## Best Practices

- Maintain verifiable standards, explicit assumptions, and primary-source citations across Clinical Data Privacy, Standards & Reporting.

## Considerations

- Balance depth and maintainability inside `med.clinical-data-and-safety`; adapt proportionality to repository maturity.

## Evaluation Methods

- Deterministic checks where applicable and structured artifact review.
