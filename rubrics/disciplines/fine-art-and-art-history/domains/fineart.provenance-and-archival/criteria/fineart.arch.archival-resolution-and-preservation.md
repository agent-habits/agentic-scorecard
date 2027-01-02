---
id: fineart.arch.archival-resolution-and-preservation
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
probeId: probe:fineart.arch.archival-resolution-and-preservation
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "IIIF Archival Standards"
  - "Digital Preservation Practices"
persona:
  role: "Archival Resolution & Lossless Preservation Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Archival Resolution & Lossless Preservation"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Archival Resolution & Lossless Preservation against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Archival Resolution & Lossless Preservation

## Summary

Checks whether repositories separate lossless archival masters from web derivatives with checksums and format notes.

## What It Means

Protects original image fidelity across future migrations.

## Why It Matters

Prevents generational compression loss and silent bit rot.

## Justification

Grounded in IIIF and digital preservation best practices.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in IIIF Archival Standards expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[IIIF Specifications](https://iiif.io/api/)** — IIIF (`standard`, Image Delivery)
  - *Why read:* Separates master archives from web tiles.
  - *Agent research hint:* Check asset layout for masters vs optimized exports.
- **[Library of Congress Digital Preservation](https://www.digitalpreservation.gov/)** — Library of Congress (`standard`, Fixity & Formats)
  - *Why read:* Recommends open lossless formats and checksums.
  - *Agent research hint:* Look for SHA-256 manifests and format policies.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for archival resolution & lossless preservation.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Only low-resolution lossy copies exist with no preservation notes.
- **5**: Original assets are stored cleanly apart from thumbnails. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Open formats, dimensions, and derivative pipelines are documented. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Fixity checksums verify integrity of archived masters. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Museum-grade digital preservation workflow with reproducible derivatives.

## Best Practices

- Document explicit expectations and evidence sources for `fineart.arch.archival-resolution-and-preservation`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`deterministic-no-llm`).
