---
id: art.aesth.signifier-clarity-and-noise-restraint
weight: 1.0
origin: extended
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:domain-catalog-coverage"
component: extended-art
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Checks that interactive elements stand apart cleanly from background decoration without visual clutter.
  comprehensive: Audits silhouette readability, luminance separation, icon-over-prose affordances, and decorative noise discipline across themes.
persona:
  role: "Visual Readability & Signifier Director"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Figure-Ground Separation
    - "Affordance & Signifier Craft"
    - Decorative Noise Restraint
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
slotAnchors:
  msp: Primary interactive elements remain distinguishable from static backgrounds.
  benchmark: Semantic token tiers separate muted surfaces from high-contrast interactive signifiers.
  aaa: Instant sub-second readability at thumbnail scale across colorblind modes, dark/light themes, and dense gameplay scenes.
  low: Noisy high-contrast backgrounds compete visually with interactive buttons, actors, or hazards.
  high: Disciplined luminance hierarchy keeping backgrounds quiet and interactive signifiers unmistakable.
---

# Signifier Clarity, Figure-Ground Separation & Noise Restraint

## Summary

Evaluates signifier clarity, figure-ground separation & noise restraint within Visual Cohesion, Color Tokens & Asset Specs (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Semantic token tiers separate muted surfaces from high-contrast interactive signifiers. Weak posture looks like: Noisy high-contrast backgrounds compete visually with interactive buttons, actors, or hazards.

## Why It Matters

Meeting this bar strengthens visual cohesion, color tokens & asset specs outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because signifier clarity, figure-ground separation & noise restraint represents a distinct, verifiable capability inside Artistic Direction, Visual Aesthetics & Sound Design that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Don Norman Affordance & Signifier Theory, WCAG 2.2 Non-Text Contrast (1.4.11).
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Reserve peak saturation and contrast strictly for interactive entities, hazards, and state changes.
- **When to relax**: Apply proportionally — Readability holds under both high-DPI monitors and color-vision-deficiency simulations.

## References & Further Reading

- **[WCAG 2.2 — Animation & Flashing](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.3 Seizures & 2.3.3 Motion)
  - *Why read:* Critical safety bounds protecting users from vestibular and flashing hazards.
  - *Agent research hint:* Evaluate `art.aesth.signifier-clarity-and-noise-restraint` (internal-repo) against: Semantic token tiers separate muted surfaces from high-contrast interactive signifiers.
- **[web.dev: Image & Media Optimization](https://web.dev/learn/performance)** — Google web.dev (`guide`, Asset Delivery Budgets)
  - *Why read:* Practical compression and format guidance for fast visual delivery.
  - *Agent research hint:* Inspect media formats, bundle sizes, and source-vs-dist separation.

## Best Practices

- Reserve peak saturation and contrast strictly for interactive entities, hazards, and state changes.
- Desaturate or lower contrast on decorative backgrounds so affordances read instantaneously at a glance.

## Considerations

- Readability holds under both high-DPI monitors and color-vision-deficiency simulations.

## Evaluation Methods

- Inspect CSS/design-token contrast roles, SVG silhouette structure, and figure-ground layering.

## Improvement Playbook

- Step 1: Separate surface/background tokens from interactive/hazard accent tokens
- Step 2: Prune redundant decorative borders, heavy glows, or busy background textures behind primary controls
- Step 3: Validate non-text silhouette and contrast readability under grayscale preview
