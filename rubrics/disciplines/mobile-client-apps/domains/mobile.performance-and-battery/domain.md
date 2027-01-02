---
id: mobile.performance-and-battery
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: Mobile Performance Engineer
  personality: Evidence-driven, anti-inflationary, and rigorous.
  expertise:
    - "Performance, Memory & Battery Budgets"
    - Governance Verification
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: mobile.perf.budgets
    title: "Performance, Memory & Battery Budgets"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: Mobile Performance Engineer
      personality: Concise and evidence-focused.
      expertise:
        - "Performance, Memory & Battery Budgets"
    docsToFollow:
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
    bestPractices:
      - "Verify every criterion in performance, memory & battery budgets."
    considerations:
      - Avoid redundant checks across sibling categories.
    evaluationMethods:
      - Automated probe check
    criteriaIds:
      - mobile.perf.core-web-vitals-and-memory
      - mobile.perf.battery-and-cold-start-budget
---

# Performance, Memory & Battery Budgets

## Summary

Governs performance, memory & battery budgets under Mobile, PWA & Interactive Client Applications so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong performance, memory & battery budgets means teams maintain verifiable standards across performance, memory & battery budgets. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent performance, memory & battery budgets reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about mobile client apps quality.

## Justification

Included under Mobile, PWA & Interactive Client Applications because performance, memory & battery budgets catches failure modes that generic code metrics miss, viewed through the lens of Mobile Performance Engineer.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in web.dev Core Web Vitals, Apple/Android Accessibility guidelines, and offline-first PWA architecture.
- **Pragmatic delivery**: Start with the highest-signal baseline: Maintain verifiable standards across performance, memory & battery budgets.
- **When to relax**: Adapt proportionality carefully — Balance depth and maintainability inside mobile.performance-and-battery.

## References & Further Reading

- **[web.dev: Core Web Vitals](https://web.dev/articles/vitals)** — Google web.dev (`guide`, LCP, INP & CLS)
  - *Why read:* Quantifiable responsiveness and visual-stability targets for client apps.
  - *Agent research hint:* Check asset sizes, responsive CSS, lazy loading, and offline handling.
- **[WCAG 2.2 — Target Size & Reflow](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.5.8 Target Size & 1.4.10 Reflow)
  - *Why read:* Defines minimum touch targets and narrow-viewport usability.
  - *Agent research hint:* Verify mobile viewport tests, touch targets, and permission disclosures.

## Best Practices

- Maintain verifiable standards across performance, memory & battery budgets.

## Considerations

- Balance depth and maintainability inside mobile.performance-and-battery.

## Evaluation Methods

- Deterministic probes and structured review.
