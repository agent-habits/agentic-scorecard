---
id: mobile.ux.responsive-touch-and-hig-parity
weight: 1.05
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.5
evidenceSource: internal-repo
probeId: "probe:industry.mobile.ux"
tierEvaluation:
  lite: Verifies responsive viewport setup and core interactive layout structure.
  standard: Verifies accessible touch targets, loading/empty/error states, and modular UI components.
  comprehensive: Audits full mobile/desktop breakpoint tests, gesture/keyboard parity, and HIG/MD3 adherence.
persona:
  role: Mobile Ergonomics Judge
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Apple HIG
    - Material 3
    - WCAG Touch Targets
docsToFollow:
  - README.md
slotAnchors:
  msp: Client renders legibly on mobile and desktop without horizontal overflow.
  benchmark: Consistent design system tokens, explicit loading/error states, and responsive breakpoints tested.
  aaa: Full HIG/MD3 adherence, automated mobile + desktop E2E visual tests, and zero inaccessible touch controls.
  low: "Fixed `1200px` desktop layout with unreadable tiny buttons and silent white-screen crashes."
  high: "Modular responsive UI components + Dark/Light tokens + Playwright mobile & accessibility test suite."
---

# Responsive Viewport, Touch Targets & Platform HIG Parity

## Summary

Evaluates responsive viewport, touch targets & platform hig parity within Touch Ergonomics & Mobile Accessibility (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Consistent design system tokens, explicit loading/error states, and responsive breakpoints tested. Weak posture looks like: Fixed `1200px` desktop layout with unreadable tiny buttons and silent white-screen crashes.

## Why It Matters

Meeting this bar strengthens touch ergonomics & mobile accessibility outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because responsive viewport, touch targets & platform hig parity represents a distinct, verifiable capability inside Mobile, PWA & Interactive Client Applications that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Apple Human Interface Guidelines, Material Design 3.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Enforce minimum `44x44px` interactive targets and clear empty/loading/error UI states.
- **When to relax**: Apply proportionally — Prevents cramped desktop-only buttons on phones/tablets.

## References & Further Reading

- **[web.dev: Core Web Vitals](https://web.dev/articles/vitals)** — Google web.dev (`guide`, LCP, INP & CLS)
  - *Why read:* Quantifiable responsiveness and visual-stability targets for client apps.
  - *Agent research hint:* Evaluate `mobile.ux.responsive-touch-and-hig-parity` (internal-repo) against: Consistent design system tokens, explicit loading/error states, and responsive breakpoints tested.
- **[WCAG 2.2 — Target Size & Reflow](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.5.8 Target Size & 1.4.10 Reflow)
  - *Why read:* Defines minimum touch targets and narrow-viewport usability.
  - *Agent research hint:* Verify mobile viewport tests, touch targets, and permission disclosures.

## Best Practices

- Enforce minimum `44x44px` interactive targets and clear empty/loading/error UI states.

## Considerations

- Prevents cramped desktop-only buttons on phones/tablets.

## Evaluation Methods

- Scan viewport meta, responsive CSS/TSX components, and UI tests

## Improvement Playbook

- 1) Enforce `min-height: 44px` / safe-area insets on touch controls
- 2) Split giant page components into reusable UI primitives
- 3) Add mobile viewport CI checks

## Action Item Templates

- Add `375x812` mobile viewport E2E test + error/loading state component assertions

## Agent Instructions

Identify oversized UI pages or missing mobile/error states and provide modular component split steps.
