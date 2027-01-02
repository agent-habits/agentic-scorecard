---
id: mobile.ux-and-accessibility
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: Mobile UX Specialist
  personality: Evidence-driven, anti-inflationary, and rigorous.
  expertise:
    - "Touch Ergonomics & Mobile Accessibility"
    - Governance Verification
docsToFollow:
  - docs/BRAND_IDENTITY.md
categories:
  - id: mobile.ux.a11y
    title: "Touch Ergonomics & Mobile Accessibility"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: Mobile UX Specialist
      personality: Concise and evidence-focused.
      expertise:
        - "Touch Ergonomics & Mobile Accessibility"
    docsToFollow:
      - docs/BRAND_IDENTITY.md
    bestPractices:
      - "Verify every criterion in touch ergonomics & mobile accessibility."
    considerations:
      - Avoid redundant checks across sibling categories.
    evaluationMethods:
      - Automated probe check
    criteriaIds:
      - mobile.ux.responsive-touch-and-hig-parity
      - mobile.a11y.dynamic-type-and-screen-reader
---

# Touch Ergonomics & Mobile Accessibility

## Summary

Governs touch ergonomics & mobile accessibility under Mobile, PWA & Interactive Client Applications so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong touch ergonomics & mobile accessibility means teams maintain verifiable standards across touch ergonomics & mobile accessibility. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent touch ergonomics & mobile accessibility reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about mobile client apps quality.

## Justification

Included under Mobile, PWA & Interactive Client Applications because touch ergonomics & mobile accessibility catches failure modes that generic code metrics miss, viewed through the lens of Mobile UX Specialist.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in web.dev Core Web Vitals, Apple/Android Accessibility guidelines, and offline-first PWA architecture.
- **Pragmatic delivery**: Start with the highest-signal baseline: Maintain verifiable standards across touch ergonomics & mobile accessibility.
- **When to relax**: Adapt proportionality carefully — Balance depth and maintainability inside mobile.ux-and-accessibility.

## References & Further Reading

- **[web.dev: Core Web Vitals](https://web.dev/articles/vitals)** — Google web.dev (`guide`, LCP, INP & CLS)
  - *Why read:* Quantifiable responsiveness and visual-stability targets for client apps.
  - *Agent research hint:* Check asset sizes, responsive CSS, lazy loading, and offline handling.
- **[WCAG 2.2 — Target Size & Reflow](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.5.8 Target Size & 1.4.10 Reflow)
  - *Why read:* Defines minimum touch targets and narrow-viewport usability.
  - *Agent research hint:* Verify mobile viewport tests, touch targets, and permission disclosures.

## Best Practices

- Maintain verifiable standards across touch ergonomics & mobile accessibility.

## Considerations

- Balance depth and maintainability inside mobile.ux-and-accessibility.

## Evaluation Methods

- Deterministic probes and structured review.
