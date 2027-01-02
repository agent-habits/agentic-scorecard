---
id: mobile.offline-and-platform-safety
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: Mobile Security Engineer
  personality: Evidence-driven, anti-inflationary, and rigorous.
  expertise:
    - "Offline Resilience & Secure Storage"
    - Governance Verification
docsToFollow:
  - SECURITY.md
categories:
  - id: mobile.resil.safety
    title: "Offline Resilience & Secure Storage"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: Mobile Security Engineer
      personality: Concise and evidence-focused.
      expertise:
        - "Offline Resilience & Secure Storage"
    docsToFollow:
      - SECURITY.md
    bestPractices:
      - "Verify every criterion in offline resilience & secure storage."
    considerations:
      - Avoid redundant checks across sibling categories.
    evaluationMethods:
      - Automated probe check
    criteriaIds:
      - mobile.resil.offline-first-and-graceful-sync
      - mobile.sec.permissions-and-secure-storage
---

# Offline Resilience & Secure Storage

## Summary

Governs offline resilience & secure storage under Mobile, PWA & Interactive Client Applications so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong offline resilience & secure storage means teams maintain verifiable standards across offline resilience & secure storage. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent offline resilience & secure storage reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about mobile client apps quality.

## Justification

Included under Mobile, PWA & Interactive Client Applications because offline resilience & secure storage catches failure modes that generic code metrics miss, viewed through the lens of Mobile Security Engineer.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in web.dev Core Web Vitals, Apple/Android Accessibility guidelines, and offline-first PWA architecture.
- **Pragmatic delivery**: Start with the highest-signal baseline: Maintain verifiable standards across offline resilience & secure storage.
- **When to relax**: Adapt proportionality carefully — Balance depth and maintainability inside mobile.offline-and-platform-safety.

## References & Further Reading

- **[web.dev: Core Web Vitals](https://web.dev/articles/vitals)** — Google web.dev (`guide`, LCP, INP & CLS)
  - *Why read:* Quantifiable responsiveness and visual-stability targets for client apps.
  - *Agent research hint:* Check asset sizes, responsive CSS, lazy loading, and offline handling.
- **[WCAG 2.2 — Target Size & Reflow](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.5.8 Target Size & 1.4.10 Reflow)
  - *Why read:* Defines minimum touch targets and narrow-viewport usability.
  - *Agent research hint:* Verify mobile viewport tests, touch targets, and permission disclosures.

## Best Practices

- Maintain verifiable standards across offline resilience & secure storage.

## Considerations

- Balance depth and maintainability inside mobile.offline-and-platform-safety.

## Evaluation Methods

- Deterministic probes and structured review.
