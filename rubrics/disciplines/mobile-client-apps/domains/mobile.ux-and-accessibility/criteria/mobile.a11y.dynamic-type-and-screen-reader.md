---
id: mobile.a11y.dynamic-type-and-screen-reader
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:mobile.a11y.dynamic-type-and-screen-reader"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full dynamic type, contrast & screen-reader parity with strict evidence verification."
persona:
  role: Mobile Accessibility Lead
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Mobile Accessibility Lead
    - WCAG Mobile Accessibility
docsToFollow:
  - docs/BRAND_IDENTITY.md
slotAnchors:
  msp: Primary controls provide readable labels and touch targets.
  benchmark: Scales cleanly with system font settings and VoiceOver/TalkBack labels.
  aaa: Automated accessibility scanner passes with zero critical findings.
  low: Truncated fixed-pixel labels and unlabeled icon buttons.
  high: "Accessible labels, fluid font scaling, and >= 44px touch targets."
---

# Dynamic Type, Contrast & Screen-Reader Parity

## Summary

Evaluates dynamic type, contrast & screen-reader parity within Touch Ergonomics & Mobile Accessibility (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Scales cleanly with system font settings and VoiceOver/TalkBack labels. Weak posture looks like: Truncated fixed-pixel labels and unlabeled icon buttons.

## Why It Matters

Meeting this bar strengthens touch ergonomics & mobile accessibility outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because dynamic type, contrast & screen-reader parity represents a distinct, verifiable capability inside Mobile, PWA & Interactive Client Applications that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in WCAG Mobile Accessibility, Apple HIG & Material 3.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Scales cleanly with system font settings and VoiceOver/TalkBack labels.
- **When to relax**: Apply proportionally — Verify concrete evidence for dynamic type, contrast & screen-reader parity rather than aspirational prose.

## References & Further Reading

- **[web.dev: Core Web Vitals](https://web.dev/articles/vitals)** — Google web.dev (`guide`, LCP, INP & CLS)
  - *Why read:* Quantifiable responsiveness and visual-stability targets for client apps.
  - *Agent research hint:* Evaluate `mobile.a11y.dynamic-type-and-screen-reader` (internal-repo) against: Scales cleanly with system font settings and VoiceOver/TalkBack labels.
- **[WCAG 2.2 — Target Size & Reflow](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.5.8 Target Size & 1.4.10 Reflow)
  - *Why read:* Defines minimum touch targets and narrow-viewport usability.
  - *Agent research hint:* Verify mobile viewport tests, touch targets, and permission disclosures.

## Best Practices

- Scales cleanly with system font settings and VoiceOver/TalkBack labels.

## Considerations

- Verify concrete evidence for dynamic type, contrast & screen-reader parity rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Establish measurable baseline checks for dynamic type, contrast & screen-reader parity
- Step 2: Automate verification aligned with WCAG Mobile Accessibility inside CI
