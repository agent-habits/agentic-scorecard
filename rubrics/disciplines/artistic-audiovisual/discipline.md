---
id: artistic-audiovisual
weight: 1.0
scope: extended
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Principal Art Director & Audiovisual Lead"
  personality: Aesthetically uncompromising, demanding palette harmony, depth cues, print/vector precision, and tactile audio.
  expertise:
    - "Color Theory & Contrast"
    - "2.5D/3D Shader & Lighting Depth"
    - Vector/Print Typography
    - Procedural Audio
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
domainIds:
  - art.visual-and-acoustic
  - art.depth-and-acoustic-craft
  - art.asset-pipeline-and-motion
---

# Artistic Direction, Visual Aesthetics & Sound Design

## Summary

Evaluates visual direction coherence, acoustic craft, asset pipelines, and motion/accessibility safety across creative media repositories.

## What It Means

Healthy creative repos organize source vs exported assets cleanly, document color/typography/audio budgets, and honor reduced-motion preferences.

## Why It Matters

Cohesive visual and audio pipelines prevent bloated downloads, harsh clipping, flickering hazards, and inconsistent art direction.

## Justification

Traditional code scoring overlooks asset weight, visual hierarchy, loudness hygiene, and motion safety.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in WCAG 2.2 motion/contrast guidance, ITU-R BS.1770 loudness standards, and modern asset-pipeline engineering.
- **Pragmatic delivery**: Automate compression/budget checks on exported media and document style tokens in one shared palette/spec file.
- **When to relax**: Exploratory art sketches and mood-board branches do not require production export budgets.

## References & Further Reading

- **[WCAG 2.2 — Animation & Flashing](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.3 Seizures & 2.3.3 Motion)
  - *Why read:* Critical safety bounds protecting users from vestibular and flashing hazards.
  - *Agent research hint:* Check for reduced-motion support, contrast tokens, and asset optimization.
- **[web.dev: Image & Media Optimization](https://web.dev/learn/performance)** — Google web.dev (`guide`, Asset Delivery Budgets)
  - *Why read:* Practical compression and format guidance for fast visual delivery.
  - *Agent research hint:* Inspect media formats, bundle sizes, and source-vs-dist separation.

## Best Practices

- Enforce cohesive design tokens and aspect-ratio specifications.
- Eliminate flat unshaded placeholder boxes.

## Considerations

- Applies to visual applications, card/board games, cartography tools, and media projects.

## Evaluation Methods

- Design token, SVG/shader pipeline, and asset manifest audit

## Improvement Playbook

- Step 1: Consolidate colors, typography, and spacing into semantic Dark/Light design tokens
- Step 2: Optimize SVGs and decouple heavy canvas rendering modules
- Step 3: Add automated visual/contrast snapshots in CI

## Action Item Templates

- [P1] Centralize theme palette & contrast tokens
- [P2] Add headless visual regression & SVG cleanliness check

## Agent Instructions

Evaluate visual cohesion, asset pipelines, and dark/light contrast with specific CSS/SVG/canvas file references.
