---
id: lit.text.primary-source-and-edition-provenance
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:lit.text.primary-source-and-edition-provenance
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "MLA Edition Standards"
  - "Archival Text Provenance"
persona:
  role: "Primary Source & Edition Provenance Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Primary Source & Edition Provenance"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Primary Source & Edition Provenance against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Primary Source & Edition Provenance

## Summary

Checks whether literary texts and corpora document exact edition, translation, and archival provenance.

## What It Means

Identifies source versions so readers can verify quotations accurately.

## Why It Matters

Prevents conflating variant editions or undocumented OCR transcriptions.

## Justification

Derived from textual scholarship and MLA citation norms.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in MLA Edition Standards expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[MLA Style Center](https://style.mla.org/)** — MLA (`standard`, Works Cited)
  - *Why read:* Standardizes edition citations.
  - *Agent research hint:* Inspect corpus manifests for edition, year, and translator.
- **[Yale ENGL 300](https://oyc.yale.edu/english/engl-300)** — Yale University (`course`, Primary Texts)
  - *Why read:* Emphasizes grounded reading of canonical editions.
  - *Agent research hint:* Check essays for consistent edition references.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for primary source & edition provenance.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Sources lack edition, translator, or archival provenance.
- **5**: Primary works are named with basic publication info. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Exact editions, translators, and archival sources are documented consistently. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Digitized corpora include checksums and transcription notes. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Exemplary critical edition provenance suitable for scholarly reuse.

## Best Practices

- Document explicit expectations and evidence sources for `lit.text.primary-source-and-edition-provenance`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
