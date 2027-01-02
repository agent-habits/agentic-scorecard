---
id: mobile.perf.core-web-vitals-and-memory
weight: 1.0
origin: extended
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.0
evidenceSource: internal-repo
probeId: "probe:industry.mobile.perf"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Verifies code-splitting / lazy routes or bounded client asset budgets.
  comprehensive: "Audits Core Web Vitals targets (`LCP <= 2.5s`, `INP <= 200ms`, `CLS <= 0.1`), virtualized lists, and CI bundle-size gates."
persona:
  role: Client Performance Judge
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Core Web Vitals
    - Render Budgets
docsToFollow:
  - package.json
slotAnchors:
  msp: Client builds cleanly and renders primary view without frozen event loops.
  benchmark: Modular code/asset layout with build tooling and typed TS checks.
  aaa: Automated Core Web Vitals / bundle budget checks in CI, zero layout shift, and < 16ms interaction frames.
  low: Single 3MB unsplit JS bundle blocking render on mobile networks.
  high: Route code-splitting + virtualized lists + automated Lighthouse/CI bundle-size checks.
---

# Main-Thread Responsiveness, Bundle Budgets & Frame Pacing

## Summary

Evaluates main-thread responsiveness, bundle budgets & frame pacing within Performance, Memory & Battery Budgets (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Modular code/asset layout with build tooling and typed TS checks. Weak posture looks like: Single 3MB unsplit JS bundle blocking render on mobile networks.

## Why It Matters

Meeting this bar strengthens performance, memory & battery budgets outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because main-thread responsiveness, bundle budgets & frame pacing represents a distinct, verifiable capability inside Mobile, PWA & Interactive Client Applications that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Google Core Web Vitals (LCP / INP / CLS), Rail Model.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Lazy-load heavy views/editors and virtualize large lists.
- **When to relax**: Apply proportionally — Direct impact on low-end mobile devices and battery life.

## References & Further Reading

- **[web.dev: Core Web Vitals](https://web.dev/articles/vitals)** — Google web.dev (`guide`, LCP, INP & CLS)
  - *Why read:* Quantifiable responsiveness and visual-stability targets for client apps.
  - *Agent research hint:* Evaluate `mobile.perf.core-web-vitals-and-memory` (internal-repo) against: Modular code/asset layout with build tooling and typed TS checks.
- **[WCAG 2.2 — Target Size & Reflow](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.5.8 Target Size & 1.4.10 Reflow)
  - *Why read:* Defines minimum touch targets and narrow-viewport usability.
  - *Agent research hint:* Verify mobile viewport tests, touch targets, and permission disclosures.

## Best Practices

- Lazy-load heavy views/editors and virtualize large lists.

## Considerations

- Direct impact on low-end mobile devices and battery life.

## Evaluation Methods

- Inspect bundle config, lazy imports, and frontend build setup

## Improvement Playbook

- 1) Lazy-load heavy route bundles (`React.lazy`/dynamic imports)
- 2) Memoize/virtualize heavy canvas or table renders
- 3) Enforce CI build bundle budget

## Action Item Templates

- Add CI bundle-size check & lazy route splitting for oversized pages

## Agent Instructions

Highlight heavy synchronous imports or > 1,000-line UI views and propose concrete splitting/lazy-loading steps.
