---
id: gfx.color.token-systems-and-contrast
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:gfx.color.token-systems-and-contrast
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "WCAG 2.2 AA Contrast"
  - "Design Token Patterns"
persona:
  role: "Semantic Color Tokens & Contrast Systems Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Semantic Color Tokens & Contrast Systems"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Semantic Color Tokens & Contrast Systems against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Semantic Color Tokens & Contrast Systems

## Summary

Checks whether palettes use semantic CSS custom properties with accessible contrast across light and dark themes.

## What It Means

Centralizes ink, surface, border, and accent tokens in one source.

## Why It Matters

Makes theming reliable and prevents unreadable low-contrast text.

## Justification

Derived from design-token engineering and WCAG 2.2 contrast standards.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in WCAG 2.2 AA Contrast expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[WCAG 2.2 Contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)** — W3C WAI (`standard`, 4.5:1 Ratio)
  - *Why read:* Minimum text contrast benchmark.
  - *Agent research hint:* Run contrast checks on light and dark theme variables.
- **[MDN CSS Custom Properties](https://developer.mozilla.org/en-US/docs/Web/CSS/Using_CSS_custom_properties)** — MDN (`documentation`, Variables)
  - *Why read:* Standard token implementation.
  - *Agent research hint:* Check stylesheets for undefined or stray hardcoded colors.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for semantic color tokens & contrast systems.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Scattered raw hex colors with poor contrast appear.
- **5**: Core palette variables exist for one theme. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Dual-theme semantic tokens pass variable-integrity and contrast checks. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Automated axe-core checks verify zero contrast violations across routes. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Cohesive accessible token system synchronized across web, portal, and docs.

## Best Practices

- Document explicit expectations and evidence sources for `gfx.color.token-systems-and-contrast`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
