---
id: ux.a11y.wcag-semantics-and-contrast
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ux-accessibility"
component: accessibility-reporters
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies semantic `<main>`/`<section>`/`<details>` markup, ARIA attributes, and text+badge tier labels in generated HTML dashboard and static site."
  comprehensive: Audits WCAG semantics across HTML dashboard and docs/site src/portal plus automated contrast/axe-core headless verification readiness.
persona:
  role: "Accessibility & Inclusive Design Judge"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - WCAG 2.2 AA
    - ARIA Semantics
    - Color+Shape Encoding
docsToFollow:
  - src/node/reporters/html-dashboard-reporter.mjs
  - src/node/reporters/static-site-generator.mjs
  - docs/site/index.html
industryStandards:
  - W3C WCAG 2.2 Level AA
  - WAI-ARIA Authoring Practices Guide
  - Non-Color Visual Status Encoding
slotAnchors:
  msp: Legible HTML structure with standard headings and readable font sizing.
  benchmark: "Semantic HTML landmarks, ARIA labels, keyboard-expandable `<details>`, and text+color tier indicators."
  aaa: "Full WCAG 2.2 AA semantic HTML across dashboard and docs/site verified in CI via automated accessibility (`axe-core` / Playwright) assertions."
  low: "Unlabeled `<div>` clickable badges distinguishing PASS vs FAIL solely via red vs green dots."
  high: "Semantic `<main>`, `aria-label` regions, accessible `<details>` accordions, and explicit `[PASS]` / `A-Tier` text+shape badges."
---

# WCAG 2.2 AA Semantic Markup, ARIA Landmarks & Non-Color Encoding

## Summary

Checks WCAG 2.2 AA contrast ratios, semantic HTML landmarks, accessible labels, and automated accessibility verification.

## What It Means

Good: `>= 4.5:1` text contrast, proper headings/landmarks, labeled form controls, and zero serious/critical axe violations. Bad: unreadable muted gray text on dark cards or clickable `<div>` elements lacking roles.

## Why It Matters

Ensures governance screens remain readable and operable for all users across lighting conditions and assistive technologies.

## Justification

Contrast and semantic bugs are objectively testable and easy to prevent when baked into design tokens and Playwright CI.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in W3C WCAG 2.2 Level AA success criteria (1.4.3 Contrast, 1.3.1 Info and Relationships, 4.1.2 Name/Role/Value).
- **Pragmatic delivery**: Fix shared CSS color tokens and native element semantics first to solve dozens of violations at once.
- **When to relax**: Non-UI backend libraries only need accessible Markdown/text output formatting rather than DOM checks.

## References & Further Reading

- **[WCAG 2.2 Quick Reference](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, Contrast & Semantics)
  - *Why read:* Filterable official reference for AA contrast and semantic markup rules.
  - *Agent research hint:* Inspect CSS tokens, form labels, landmarks, and `@axe-core/playwright` results.
- **[axe-core Rule Descriptions](https://dequeuniversity.com/rules/axe/)** — Deque (`documentation`, Automated Accessibility Checks)
  - *Why read:* Explains remediation for common serious and critical DOM accessibility issues.
  - *Agent research hint:* Verify automated axe checks run cleanly across primary routes.

## Best Practices

- Include `aria-label` / `role` landmarks, semantic headings (`h1`..`h4`), and text+shape status badges.

## Considerations

- Zero-dependency HTML should still achieve high semantic accessibility without JS frameworks.

## Evaluation Methods

- Inspect HTML reporter templates and generated HTML files for ARIA and semantic landmarks.

## Improvement Playbook

- Step 1: Audit all HTML portals with automated contrast, landmark, and keyboard-focus checks
- Step 2: Pair every tier/gate color with explicit text labels (`PASS`, `BLOCKED`, `S`..`D`)
- Step 3: Respect `prefers-reduced-motion` and high-contrast `:focus-visible` outlines
