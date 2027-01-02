---
id: ux.ia.empty-error-and-loading-states
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ux.ia.empty-error-and-loading-states"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full clear empty, error & loading states with strict evidence verification."
persona:
  role: Product UX Designer
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Product UX Designer
    - Nielsen Usability Heuristics
docsToFollow:
  - src/portal/README.md
  - docs/BRAND_IDENTITY.md
slotAnchors:
  msp: Empty tables or failed API fetches display readable fallback text.
  benchmark: Contextual empty-state guidance, inline error toasts, and loading feedback.
  aaa: Every async panel handles timeout, offline, retry, and empty data seamlessly.
  low: Blank white panels or uncaught TypeErrors on missing filter matches.
  high: Zero-exception filtering with clear empty/error states and retry affordances.
---

# Clear Empty, Error & Loading States

## Summary

Evaluates clear empty, error & loading states within Progressive Disclosure & Evidence Scannability (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Contextual empty-state guidance, inline error toasts, and loading feedback. Weak posture looks like: Blank white panels or uncaught TypeErrors on missing filter matches.

## Why It Matters

Meeting this bar strengthens progressive disclosure & evidence scannability outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because clear empty, error & loading states represents a distinct, verifiable capability inside User Experience (UX), Visualization & Developer Ergonomics (DX) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Nielsen Usability Heuristics, Defensive UI Design.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Contextual empty-state guidance, inline error toasts, and loading feedback.
- **When to relax**: Apply proportionally — Verify concrete evidence for clear empty, error & loading states rather than aspirational prose.

## References & Further Reading

- **[Web Content Accessibility Guidelines (WCAG) 2.2](https://www.w3.org/TR/WCAG22/)** — W3C (`standard`, Perceivable, Operable, Understandable, Robust)
  - *Why read:* Global baseline for contrast, keyboard operability, semantic landmarks, and inclusive design.
  - *Agent research hint:* Evaluate `ux.ia.empty-error-and-loading-states` (internal-repo) against: Contextual empty-state guidance, inline error toasts, and loading feedback.
- **[10 Usability Heuristics for User Interface Design](https://www.nngroup.com/articles/ten-usability-heuristics/)** — Jakob Nielsen (NN/g) (`guide`, System Status, Plain Language & Error Recovery)
  - *Why read:* Timeless checklist for visibility of system status, match to human mental models, and safe error handling.
  - *Agent research hint:* Evaluate whether controls explain their effects in plain English and provide reversible undo/reset paths.

## Best Practices

- Contextual empty-state guidance, inline error toasts, and loading feedback.

## Considerations

- Verify concrete evidence for clear empty, error & loading states rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Render helpful empty-state messaging when result lists are empty
- Step 2: Catch fetch errors into user-visible toast alerts
