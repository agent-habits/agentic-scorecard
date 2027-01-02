---
id: mobile-client-apps
weight: 1.15
scope: extended
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Principal Mobile & Client Platform Architect"
  personality: "Obsessed with 60fps interactions, offline resilience, >= 44px touch targets, Core Web Vitals, and accessible responsive layouts."
  expertise:
    - Apple Human Interface Guidelines
    - Material Design 3
    - Core Web Vitals
    - Offline-First Sync
    - WCAG 2.2 Touch Parity
docsToFollow:
  - README.md
  - src/portal/README.md
  - docs/
domainIds:
  - mobile.performance-and-battery
  - mobile.offline-and-platform-safety
  - mobile.ux-and-accessibility
---

# Mobile, PWA & Interactive Client Applications

## Summary

Evaluates performance/battery efficiency, offline resilience, platform safety, and mobile accessibility across mobile, PWA, and interactive client repos.

## What It Means

Strong client apps respect constrained CPUs, flaky networks, touch-target sizes, platform permissions, and safe offline state synchronization.

## Why It Matters

Mobile users punish sluggish launches, drained batteries, lost offline edits, and inaccessible tap targets immediately.

## Justification

Server-centric rubrics miss battery budgets, viewport constraints, offline queuing, and mobile permission hygiene.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in web.dev Core Web Vitals, Apple/Android Accessibility guidelines, and offline-first PWA architecture.
- **Pragmatic delivery**: Optimize media/bundles, handle offline errors cleanly, and verify mobile viewport/touch accessibility first.
- **When to relax**: Desktop-only internal admin utilities may relax battery and offline-sync requirements if clearly scoped.

## References & Further Reading

- **[web.dev: Core Web Vitals](https://web.dev/articles/vitals)** — Google web.dev (`guide`, LCP, INP & CLS)
  - *Why read:* Quantifiable responsiveness and visual-stability targets for client apps.
  - *Agent research hint:* Check asset sizes, responsive CSS, lazy loading, and offline handling.
- **[WCAG 2.2 — Target Size & Reflow](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.5.8 Target Size & 1.4.10 Reflow)
  - *Why read:* Defines minimum touch targets and narrow-viewport usability.
  - *Agent research hint:* Verify mobile viewport tests, touch targets, and permission disclosures.

## Best Practices

- Guarantee responsive breakpoints, keyboard + touch parity, strict bundle/memory budgets, and resilient offline/retry state handling.

## Considerations

- Applicable when evaluating PWAs, React Native/Expo/Capacitor apps, iOS/Android clients, or responsive web apps (`--disciplines mobile-client-apps`).

## Evaluation Methods

- Responsive viewport & manifest inspection
- Touch/A11y CSS/component audit
- Offline/storage/retry handling checks

## Improvement Playbook

- Step 1: Verify responsive viewport, dark/light contrast, and >= 44px touch targets
- Step 2: Add bundle-size / Core Web Vitals checks in CI
- Step 3: Add optimistic UI + offline queue/cache fallback

## Action Item Templates

- [P1] Add responsive viewport/mobile Playwright E2E smoke test
- [P2] Add explicit web manifest / offline fallback + retry boundary tests

## Agent Instructions

Audit client components for oversized view monoliths, missing error/loading/offline states, and mobile touch ergonomics; propose exact modular refactors.
