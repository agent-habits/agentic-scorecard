---
id: art.aesth.typography-and-color-contrast
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:art.aesth.typography-and-color-contrast"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full typography hierarchy & color contrast craft with strict evidence verification."
persona:
  role: "Art & Visual Systems Director"
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - "Art & Visual Systems Director"
    - WCAG 2.2 Contrast
docsToFollow:
  - docs/BRAND_IDENTITY.md
slotAnchors:
  msp: Text remains legible against primary dark and light backgrounds.
  benchmark: Intentional design tokens, tabular numerals, and WCAG AA contrast ratios.
  aaa: Automated contrast and visual-regression snapshots pass across themes.
  low: Low-contrast text, clashing neon defaults, and inconsistent type scales.
  high: Cohesive token-driven dark/light visual system with sharp typography.
---

# Typography Hierarchy & Color Contrast Craft

## Summary

Evaluates typography hierarchy & color contrast craft within Visual Cohesion, Color Tokens & Asset Specs (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Intentional design tokens, tabular numerals, and WCAG AA contrast ratios. Weak posture looks like: Low-contrast text, clashing neon defaults, and inconsistent type scales.

## Why It Matters

Meeting this bar strengthens visual cohesion, color tokens & asset specs outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because typography hierarchy & color contrast craft represents a distinct, verifiable capability inside Artistic Direction, Visual Aesthetics & Sound Design that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in WCAG 2.2 Contrast, Design Token Architecture.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Intentional design tokens, tabular numerals, and WCAG AA contrast ratios.
- **When to relax**: Apply proportionally — Verify concrete evidence for typography hierarchy & color contrast craft rather than aspirational prose.

## References & Further Reading

- **[WCAG 2.2 — Animation & Flashing](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.3 Seizures & 2.3.3 Motion)
  - *Why read:* Critical safety bounds protecting users from vestibular and flashing hazards.
  - *Agent research hint:* Evaluate `art.aesth.typography-and-color-contrast` (internal-repo) against: Intentional design tokens, tabular numerals, and WCAG AA contrast ratios.
- **[web.dev: Image & Media Optimization](https://web.dev/learn/performance)** — Google web.dev (`guide`, Asset Delivery Budgets)
  - *Why read:* Practical compression and format guidance for fast visual delivery.
  - *Agent research hint:* Inspect media formats, bundle sizes, and source-vs-dist separation.

## Best Practices

- Intentional design tokens, tabular numerals, and WCAG AA contrast ratios.

## Considerations

- Verify concrete evidence for typography hierarchy & color contrast craft rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Centralize palette and typography tokens in CSS variables
- Step 2: Verify >= 4.5:1 contrast across both dark and light themes
