---
id: ux.accessibility-and-inclusivity
weight: 0.9
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: "Accessibility (WCAG 2.2 AA) & Inclusive UX Architect"
  personality: Ensures dashboards and docs/site portals never rely on color alone and respect keyboard/screen-reader navigation.
  expertise:
    - WCAG 2.2 AA
    - "ARIA Landmarks & Roles"
    - Color+Shape Status Encoding
    - Keyboard Focus Navigation
docsToFollow:
  - src/node/reporters/html-dashboard-reporter.mjs
  - src/node/reporters/static-site-generator.mjs
categories:
  - id: ux.a11y.wcag-and-semantics
    title: "Semantic HTML, ARIA Landmarks & Color+Shape Indicators"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: Accessibility Conformance Auditor
      personality: Rejects div-soup and color-only status dots.
      expertise:
        - Semantic HTML5
        - ARIA Landmarks
        - Colorblind-Safe UI
    docsToFollow:
      - src/node/reporters/html-dashboard-reporter.mjs
      - docs/site/index.html
    bestPractices:
      - "Use semantic `<main>`, `<header>`, `<section>`, `<details>`, `aria-label`, and `role=` attributes."
    considerations:
      - Verify generated HTML contains high-contrast CSS tokens and shape/text tier badges.
    evaluationMethods:
      - "Scan HTML reporters and generated `docs/site/index.html` for semantic landmarks and ARIA markup"
    criteriaIds:
      - ux.a11y.wcag-semantics-and-contrast
      - ux.a11y.keyboard-and-aria-semantics
      - ux.input.multi-input-and-hotkey-safety
---

# Accessibility, Semantics & Colorblind-Safe Telemetry

## Summary

Checks WCAG contrast, semantic HTML landmarks, keyboard navigation, ARIA labels, and safe hotkey/multi-input ergonomics.

## What It Means

Every button, filter, modal, and tab should work smoothly via keyboard alone, announce properly to screen readers, and remain readable under low contrast.

## Why It Matters

Inclusive design ensures governance tools remain usable for everyone while simultaneously improving keyboard efficiency for power users.

## Justification

Accessibility defects silently lock out users and are far cheaper to prevent with semantic markup than to retrofit later.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in W3C WCAG 2.2 AA and WAI-ARIA Authoring Practices.
- **Pragmatic delivery**: Use native HTML buttons/links, test focus traps and contrast tokens, and run automated axe checks in CI.
- **When to relax**: Pure backend/CLI tools focus on plain text/screen-reader-friendly output rather than visual DOM landmarks.

## References & Further Reading

- **[W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/)** — W3C (`standard`, Level AA Success Criteria)
  - *Why read:* Authoritative standard for contrast, keyboard operability, and semantics.
  - *Agent research hint:* Inspect components for landmarks, contrast variables, focus styles, and axe results.
- **[ARIA Authoring Practices Guide](https://www.w3.org/WAI/ARIA/apg/)** — W3C WAI (`guide`, Keyboard & Dialog Patterns)
  - *Why read:* Exact interaction contracts for drawers, menus, tabs, and modals.
  - *Agent research hint:* Verify dialogs trap/restore focus and hotkeys do not collide with text inputs.

## Best Practices

- Pair tier colors with explicit letter/symbol badges (`S`, `A`, `B`, `C`, `D`) and ARIA landmarks.
- Support keyboard navigation across `<details>` accordions.

## Considerations

- Governance dashboards must be readable in dark, light, and color-vision-deficient environments.

## Evaluation Methods

- Inspect generated HTML reports and docs/site for ARIA attributes, semantic landmarks, and non-color indicators
