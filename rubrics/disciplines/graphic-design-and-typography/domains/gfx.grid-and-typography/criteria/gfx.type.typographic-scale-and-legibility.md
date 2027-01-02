---
id: gfx.type.typographic-scale-and-legibility
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:gfx.type.typographic-scale-and-legibility
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "Practical Typography"
  - "WCAG 2.2 Text Spacing"
persona:
  role: "Typographic Scale, Measure & Legibility Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Typographic Scale, Measure & Legibility"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Typographic Scale, Measure & Legibility against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Typographic Scale, Measure & Legibility

## Summary

Checks whether font families, weights, line height, and reading measure stay cohesive and self-hosted where offline matters.

## What It Means

Pairs clear display, body, and mono scales with comfortable line length.

## Why It Matters

Readable typography directly improves comprehension of dense technical data.

## Justification

Grounded in Matthew Butterick and RISD typography fundamentals.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in Practical Typography expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[Practical Typography](https://practicaltypography.com/)** — Matthew Butterick (`book`, Type Scale)
  - *Why read:* Explains point size, leading, and measure.
  - *Agent research hint:* Check font declarations, weights, and line-height rules.
- **[WCAG Text Spacing](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html)** — W3C WAI (`standard`, Legibility)
  - *Why read:* Prevents clipped or cramped text.
  - *Agent research hint:* Inspect CSS for font-size floors and readable contrast.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for typographic scale, measure & legibility.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Mixed ad-hoc fonts or cramped tiny text reduce legibility.
- **5**: Defined serif/sans/mono roles exist with sensible body size. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Consistent typographic scale, leading, and self-hosted font fallbacks are enforced. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Visual checks verify tabular numerals, kerning, and zero text clipping. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Publication-grade typographic hierarchy working cleanly offline and in print.

## Best Practices

- Document explicit expectations and evidence sources for `gfx.type.typographic-scale-and-legibility`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
