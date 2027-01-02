---
id: gfx.asset.vector-and-print-hygiene
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
probeId: probe:gfx.asset.vector-and-print-hygiene
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "Core Web Vitals (CLS)"
  - "SVG Specification"
persona:
  role: "Vector Asset, Image Dimension & Print Hygiene Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Vector Asset, Image Dimension & Print Hygiene"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Vector Asset, Image Dimension & Print Hygiene against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Vector Asset, Image Dimension & Print Hygiene

## Summary

Checks whether SVGs declare viewBox/accessibility labels, images include dimensions, and print styles stay readable.

## What It Means

Prevents layout shift, broken icons, and wasted asset weight.

## Why It Matters

Clean assets load fast locally and print cleanly for executive audits.

## Justification

Grounded in web performance (CLS) and digital/print production craft.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in Core Web Vitals (CLS) expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[MDN SVG Guide](https://developer.mozilla.org/en-US/docs/Web/SVG)** — MDN (`documentation`, Vector Hygiene)
  - *Why read:* Defines scalable accessible SVG patterns.
  - *Agent research hint:* Check SVGs for viewBox and role/aria-label attributes.
- **[web.dev Optimize CLS](https://web.dev/articles/cls)** — Google web.dev (`guide`, Layout Stability)
  - *Why read:* Explicit width/height prevents jumping layouts.
  - *Agent research hint:* Inspect img tags for width, height, and alt attributes.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for vector asset, image dimension & print hygiene.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Blurry or unlabelled images without dimensions cause layout shift.
- **5**: Core brand marks are SVGs and images carry alt text. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Images specify width/height, SVGs carry viewBox/ARIA, and @media print exists. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Optimized compressed assets meet strict page-weight budgets. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Crisp zero-CLS vector/media pipeline verified for web, offline, and print.

## Best Practices

- Document explicit expectations and evidence sources for `gfx.asset.vector-and-print-hygiene`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`deterministic-no-llm`).
