---
id: ux.a11y.keyboard-and-aria-semantics
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ux.a11y.keyboard-and-aria-semantics"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full keyboard navigation & focus management with strict evidence verification."
persona:
  role: Accessibility Specialist
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Accessibility Specialist
    - WCAG 2.2 AA
docsToFollow:
  - docs/BRAND_IDENTITY.md
  - src/portal/README.md
slotAnchors:
  msp: Interactive controls are reachable via keyboard tabbing.
  benchmark: "Clear :focus-visible indicators, Escape-to-close drawers, and ARIA landmarks."
  aaa: Automated axe-core audit and screen-reader testing pass with zero issues.
  low: Mouse-only onclick divs trap keyboard users with invisible focus rings.
  high: Semantic buttons, Escape handling, Ctrl+K palette, and visible focus outlines.
---

# Keyboard Navigation & Focus Management

## Summary

Evaluates keyboard navigation & focus management within Accessibility, Semantics & Colorblind-Safe Telemetry (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Clear :focus-visible indicators, Escape-to-close drawers, and ARIA landmarks. Weak posture looks like: Mouse-only onclick divs trap keyboard users with invisible focus rings.

## Why It Matters

Meeting this bar strengthens accessibility, semantics & colorblind-safe telemetry outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because keyboard navigation & focus management represents a distinct, verifiable capability inside User Experience (UX), Visualization & Developer Ergonomics (DX) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in WCAG 2.2 AA, WAI-ARIA Authoring Practices.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Clear :focus-visible indicators, Escape-to-close drawers, and ARIA landmarks.
- **When to relax**: Apply proportionally — Verify concrete evidence for keyboard navigation & focus management rather than aspirational prose.

## References & Further Reading

- **[Web Content Accessibility Guidelines (WCAG) 2.2](https://www.w3.org/TR/WCAG22/)** — W3C (`standard`, Perceivable, Operable, Understandable, Robust)
  - *Why read:* Global baseline for contrast, keyboard operability, semantic landmarks, and inclusive design.
  - *Agent research hint:* Evaluate `ux.a11y.keyboard-and-aria-semantics` (internal-repo) against: Clear :focus-visible indicators, Escape-to-close drawers, and ARIA landmarks.
- **[10 Usability Heuristics for User Interface Design](https://www.nngroup.com/articles/ten-usability-heuristics/)** — Jakob Nielsen (NN/g) (`guide`, System Status, Plain Language & Error Recovery)
  - *Why read:* Timeless checklist for visibility of system status, match to human mental models, and safe error handling.
  - *Agent research hint:* Evaluate whether controls explain their effects in plain English and provide reversible undo/reset paths.

## Best Practices

- Clear :focus-visible indicators, Escape-to-close drawers, and ARIA landmarks.

## Considerations

- Verify concrete evidence for keyboard navigation & focus management rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Use semantic button/anchor elements for all actions
- Step 2: Verify Escape dismissal and visible focus rings in E2E
