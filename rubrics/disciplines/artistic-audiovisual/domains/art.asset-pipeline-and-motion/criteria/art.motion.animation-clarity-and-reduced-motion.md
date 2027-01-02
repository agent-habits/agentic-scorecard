---
id: art.motion.animation-clarity-and-reduced-motion
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:art.motion.animation-clarity-and-reduced-motion"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full purposeful motion & reduced-motion support with strict evidence verification."
persona:
  role: "Motion & Interaction Designer"
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - "Motion & Interaction Designer"
    - WCAG 2.2 Animation
docsToFollow:
  - docs/BRAND_IDENTITY.md
slotAnchors:
  msp: UI transitions avoid distracting or seizure-inducing flashing.
  benchmark: "Subtle functional transitions respect `prefers-reduced-motion`."
  aaa: Motion tokens and accessibility tests validate calm responsive feedback.
  low: Gratuitous jarring animations degrade readability and comfort.
  high: Subtle state-clarifying transitions with respectful accessibility defaults.
---

# Purposeful Motion & Reduced-Motion Support

## Summary

Evaluates purposeful motion & reduced-motion support within Asset Optimization & Motion Accessibility (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Subtle functional transitions respect `prefers-reduced-motion`. Weak posture looks like: Gratuitous jarring animations degrade readability and comfort.

## Why It Matters

Meeting this bar strengthens asset optimization & motion accessibility outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because purposeful motion & reduced-motion support represents a distinct, verifiable capability inside Artistic Direction, Visual Aesthetics & Sound Design that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in WCAG 2.2 Animation, Reduced Motion Preferences.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Subtle functional transitions respect `prefers-reduced-motion`.
- **When to relax**: Apply proportionally — Verify concrete evidence for purposeful motion & reduced-motion support rather than aspirational prose.

## References & Further Reading

- **[WCAG 2.2 — Animation & Flashing](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.3 Seizures & 2.3.3 Motion)
  - *Why read:* Critical safety bounds protecting users from vestibular and flashing hazards.
  - *Agent research hint:* Evaluate `art.motion.animation-clarity-and-reduced-motion` (internal-repo) against: Subtle functional transitions respect `prefers-reduced-motion`.
- **[web.dev: Image & Media Optimization](https://web.dev/learn/performance)** — Google web.dev (`guide`, Asset Delivery Budgets)
  - *Why read:* Practical compression and format guidance for fast visual delivery.
  - *Agent research hint:* Inspect media formats, bundle sizes, and source-vs-dist separation.

## Best Practices

- Subtle functional transitions respect `prefers-reduced-motion`.

## Considerations

- Verify concrete evidence for purposeful motion & reduced-motion support rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Keep transitions subtle and purpose-driven
- Step 2: Respect prefers-reduced-motion media queries in CSS
