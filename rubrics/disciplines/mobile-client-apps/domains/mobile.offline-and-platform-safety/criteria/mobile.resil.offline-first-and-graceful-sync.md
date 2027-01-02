---
id: mobile.resil.offline-first-and-graceful-sync
weight: 0.95
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.0
evidenceSource: internal-repo
probeId: "probe:industry.mobile.resil"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Verifies PWA/local storage resilience (`manifest`, `service worker` / `IndexedDB` / `localStorage`), retry/backoff, and conflict recovery."
persona:
  role: Offline Resilience Assessor
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Offline-First
    - Retry/Backoff
    - Storage Hygiene
docsToFollow:
  - README.md
slotAnchors:
  msp: App handles failed network/storage calls without crashing.
  benchmark: Versioned local state persistence + explicit user-facing retry controls.
  aaa: Offline-first PWA / queued sync with conflict resolution and chaos offline tests.
  low: "Uncaught `JSON.parse(localStorage.getItem(...))` crashing startup on corrupt/blocked storage."
  high: Versioned safe storage layer + offline banner + tested retry queue.
---

# Local Persistence, Optimistic State & Offline Resilience

## Summary

Evaluates local persistence, optimistic state & offline resilience within Offline Resilience & Secure Storage (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Versioned local state persistence + explicit user-facing retry controls. Weak posture looks like: Uncaught `JSON.parse(localStorage.getItem(...))` crashing startup on corrupt/blocked storage.

## Why It Matters

Meeting this bar strengthens offline resilience & secure storage outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because local persistence, optimistic state & offline resilience represents a distinct, verifiable capability inside Mobile, PWA & Interactive Client Applications that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in W3C Web App Manifest / Service Workers, Local-First Software Principles.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Guard storage quota failures (`try/catch`), queue offline mutations safely, and surface clear offline indicators.
- **When to relax**: Apply proportionally — Critical for field mobile apps and browser games alike.

## References & Further Reading

- **[web.dev: Core Web Vitals](https://web.dev/articles/vitals)** — Google web.dev (`guide`, LCP, INP & CLS)
  - *Why read:* Quantifiable responsiveness and visual-stability targets for client apps.
  - *Agent research hint:* Evaluate `mobile.resil.offline-first-and-graceful-sync` (internal-repo) against: Versioned local state persistence + explicit user-facing retry controls.
- **[WCAG 2.2 — Target Size & Reflow](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.5.8 Target Size & 1.4.10 Reflow)
  - *Why read:* Defines minimum touch targets and narrow-viewport usability.
  - *Agent research hint:* Verify mobile viewport tests, touch targets, and permission disclosures.

## Best Practices

- Guard storage quota failures (`try/catch`), queue offline mutations safely, and surface clear offline indicators.

## Considerations

- Critical for field mobile apps and browser games alike.

## Evaluation Methods

- Inspect storage adapters, service workers, manifests, and failure-mode tests

## Improvement Playbook

- 1) Wrap local storage writes with schema versioning + quota fallback
- 2) Add clear offline/reconnecting UI state + exponential backoff
- 3) Add automated offline/storage failure tests

## Action Item Templates

- Add storage schema migration + offline retry unit tests in frontend test suite

## Agent Instructions

Check local persistence & network fetches; recommend schema versioning and graceful retry handling.
