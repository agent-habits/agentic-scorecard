---
id: ux.vis.public-docs-site-and-brand-fidelity
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ux.vis.public-docs-site-and-brand-fidelity"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Verifies public static docs site presence, hygiene, metadata, and asset integrity via deterministic audit.
  comprehensive: Audits all 12 static docs site UX, accessibility, SEO, brand parity, and interactive explorer checks.
persona:
  role: "Static Docs Site & Brand Identity Lead"
  personality: Evidence-driven, editorial, and uncompromising on brand consistency and accessibility.
  expertise:
    - Design System Parity
    - Static Documentation Portals
    - "SEO & Social Metadata"
    - WCAG 2.2 Accessibility
docsToFollow:
  - docs/BRAND_IDENTITY.md
  - docs/AGENT_HABITS_CROSSLINKS.md
  - src/node/reporters/static-site-generator.mjs
slotAnchors:
  msp: Docs site renders cleanly with semantic landmarks, mobile viewport, and valid local links.
  benchmark: "Passes >= 10/12 UX, a11y, SEO/OG, dual-theme, interactive catalog, and asset-integrity checks with zero self-score dump."
  aaa: Passes 12/12 checks plus automated CI headless contrast and light/dark visual regression diffs.
  low: Static site is missing, broken, leaks raw markdown/self-score dumps, or fails relative asset resolution.
  high: Verified 12/12 docs-site surface checks with editorial brand parity, interactive visuals, and zero broken local assets.
---

# Public Static Docs Site, Brand Identity & Interactive Explorer

## Summary

Evaluates public static docs site, brand identity & interactive explorer within Multi-Modal Reporting & Visual Governance Dashboard (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Passes >= 10/12 UX, a11y, SEO/OG, dual-theme, interactive catalog, and asset-integrity checks with zero self-score dump. Weak posture looks like: Static site is missing, broken, leaks raw markdown/self-score dumps, or fails relative asset resolution.

## Why It Matters

Meeting this bar strengthens multi-modal reporting & visual governance dashboard outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because public static docs site, brand identity & interactive explorer represents a distinct, verifiable capability inside User Experience (UX), Visualization & Developer Ergonomics (DX) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in WCAG 2.2 Level AA, OpenGraph / Social Metadata.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Publish static docs sites as documentation and adoption landing pages with verified local assets, dual themes, SEO/OG metadata, and consistent ecosystem branding.
- **When to relax**: Apply proportionally — Static GitHub Pages sites should showcase documentation, interactive catalog exploration, and local portal screenshots rather than dumping live self-scores.

## References & Further Reading

- **[Web Content Accessibility Guidelines (WCAG) 2.2](https://www.w3.org/TR/WCAG22/)** — W3C (`standard`, Perceivable, Operable, Understandable, Robust)
  - *Why read:* Global baseline for contrast, keyboard operability, semantic landmarks, and inclusive design.
  - *Agent research hint:* Evaluate `ux.vis.public-docs-site-and-brand-fidelity` (internal-repo) against: Passes >= 10/12 UX, a11y, SEO/OG, dual-theme, interactive catalog, and asset-integrity checks with zero self-score dump.
- **[10 Usability Heuristics for User Interface Design](https://www.nngroup.com/articles/ten-usability-heuristics/)** — Jakob Nielsen (NN/g) (`guide`, System Status, Plain Language & Error Recovery)
  - *Why read:* Timeless checklist for visibility of system status, match to human mental models, and safe error handling.
  - *Agent research hint:* Evaluate whether controls explain their effects in plain English and provide reversible undo/reset paths.

## Best Practices

- Publish static docs sites as documentation and adoption landing pages with verified local assets, dual themes, SEO/OG metadata, and consistent ecosystem branding.

## Considerations

- Static GitHub Pages sites should showcase documentation, interactive catalog exploration, and local portal screenshots rather than dumping live self-scores.

## Evaluation Methods

- Deterministic 12-point `audit_static_docs_site_surface` check covering landmarks, skip/focus, ARIA, mobile nav, dual theme, OG/Twitter meta, print CSS, inline SVG visuals, interactive search, image viewer, local asset integrity, and docs-site hygiene.

## Improvement Playbook

- Step 1: Audit `docs/site/index.html` with `audit_static_docs_site_surface()` to clear any missing landmark, meta, or asset checks
- Step 2: Align tokens, typography, and layout with ecosystem brand identity and verify desktop/mobile/dark screenshots
- Step 3: Add headless axe-core contrast and visual regression diff checks to PR CI
