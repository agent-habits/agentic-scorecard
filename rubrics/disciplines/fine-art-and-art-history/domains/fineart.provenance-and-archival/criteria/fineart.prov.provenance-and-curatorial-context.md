---
id: fineart.prov.provenance-and-curatorial-context
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:fineart.prov.provenance-and-curatorial-context
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "Dublin Core Metadata"
  - "Museum Cataloging Practice"
persona:
  role: "Provenance Metadata & Curatorial Context Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Provenance Metadata & Curatorial Context"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Provenance Metadata & Curatorial Context against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Provenance Metadata & Curatorial Context

## Summary

Checks whether visual works document creator, date, medium, provenance, rights, and curatorial notes.

## What It Means

Preserves accurate historical and authorship metadata alongside assets.

## Why It Matters

Prevents orphaned or misattributed creative works.

## Justification

Derived from Dublin Core and museum cataloging standards.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in Dublin Core Metadata expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[Dublin Core Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/)** — DCMI (`standard`, Descriptive Fields)
  - *Why read:* Defines creator, date, rights, and provenance fields.
  - *Agent research hint:* Check catalog JSON/YAML/MD for consistent metadata fields.
- **[Getty Vocabularies](https://www.getty.edu/research/tools/vocabularies/)** — Getty Research Institute (`standard`, Controlled Terms)
  - *Why read:* Standardizes artist, medium, and style labels.
  - *Agent research hint:* Look for consistent taxonomy naming across records.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for provenance metadata & curatorial context.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Assets lack creator, date, rights, or curatorial context.
- **5**: Basic filenames and partial attribution notes exist. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Structured metadata records creator, date, medium, rights, and context. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Follows recognized schemas (Dublin Core) with verified provenance links. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Exemplary archival catalog suitable for long-term curatorial research.

## Best Practices

- Document explicit expectations and evidence sources for `fineart.prov.provenance-and-curatorial-context`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
