---
id: mobile.perf.battery-and-cold-start-budget
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:mobile.perf.battery-and-cold-start-budget"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full cold-start latency & battery drain budget with strict evidence verification."
persona:
  role: Mobile Perf Engineer
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Mobile Perf Engineer
    - Android Vitals
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
slotAnchors:
  msp: Background polling avoids excessive wakeups.
  benchmark: Cold-start timing and idle CPU budgets measured on representative devices.
  aaa: Continuous CI device-lab regressions block frame drops or battery spikes.
  low: Unbounded timers drain battery and stall launch screens.
  high: Measured startup budgets and event-driven wakeups.
---

# Cold-Start Latency & Battery Drain Budget

## Summary

Evaluates cold-start latency & battery drain budget within Performance, Memory & Battery Budgets (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Cold-start timing and idle CPU budgets measured on representative devices. Weak posture looks like: Unbounded timers drain battery and stall launch screens.

## Why It Matters

Meeting this bar strengthens performance, memory & battery budgets outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because cold-start latency & battery drain budget represents a distinct, verifiable capability inside Mobile, PWA & Interactive Client Applications that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Android Vitals, Apple Energy Efficiency.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Cold-start timing and idle CPU budgets measured on representative devices.
- **When to relax**: Apply proportionally — Verify concrete evidence for cold-start latency & battery drain budget rather than aspirational prose.

## References & Further Reading

- **[web.dev: Core Web Vitals](https://web.dev/articles/vitals)** — Google web.dev (`guide`, LCP, INP & CLS)
  - *Why read:* Quantifiable responsiveness and visual-stability targets for client apps.
  - *Agent research hint:* Evaluate `mobile.perf.battery-and-cold-start-budget` (internal-repo) against: Cold-start timing and idle CPU budgets measured on representative devices.
- **[WCAG 2.2 — Target Size & Reflow](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.5.8 Target Size & 1.4.10 Reflow)
  - *Why read:* Defines minimum touch targets and narrow-viewport usability.
  - *Agent research hint:* Verify mobile viewport tests, touch targets, and permission disclosures.

## Best Practices

- Cold-start timing and idle CPU budgets measured on representative devices.

## Considerations

- Verify concrete evidence for cold-start latency & battery drain budget rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Establish measurable baseline checks for cold-start latency & battery drain budget
- Step 2: Automate verification aligned with Android Vitals inside CI
