---
id: ux.vis.responsive-and-print-fidelity
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ux.vis.responsive-and-print-fidelity"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full responsive layout & print/pdf report fidelity with strict evidence verification."
persona:
  role: UI/UX Design Engineer
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - UI/UX Design Engineer
    - Responsive Web Design
docsToFollow:
  - docs/BRAND_IDENTITY.md
  - src/portal/README.md
slotAnchors:
  msp: Reports render cleanly on standard desktop widths without severe clipping.
  benchmark: Zero horizontal overflow on desktop and mobile viewports plus print stylesheet.
  aaa: Automated headless browser viewport checks and PDF export fidelity audits.
  low: Broken tables overflow viewport and print views lose content.
  high: "Verified 1440px desktop and 390px mobile zero-overflow with @media print CSS."
---

# Responsive Layout & Print/PDF Report Fidelity

## Summary

Evaluates responsive layout & print/pdf report fidelity within Multi-Modal Reporting & Visual Governance Dashboard (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Zero horizontal overflow on desktop and mobile viewports plus print stylesheet. Weak posture looks like: Broken tables overflow viewport and print views lose content.

## Why It Matters

Meeting this bar strengthens multi-modal reporting & visual governance dashboard outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because responsive layout & print/pdf report fidelity represents a distinct, verifiable capability inside User Experience (UX), Visualization & Developer Ergonomics (DX) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Responsive Web Design, Print Stylesheet Accessibility.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Zero horizontal overflow on desktop and mobile viewports plus print stylesheet.
- **When to relax**: Apply proportionally — Verify concrete evidence for responsive layout & print/pdf report fidelity rather than aspirational prose.

## References & Further Reading

- **[Web Content Accessibility Guidelines (WCAG) 2.2](https://www.w3.org/TR/WCAG22/)** — W3C (`standard`, Perceivable, Operable, Understandable, Robust)
  - *Why read:* Global baseline for contrast, keyboard operability, semantic landmarks, and inclusive design.
  - *Agent research hint:* Evaluate `ux.vis.responsive-and-print-fidelity` (internal-repo) against: Zero horizontal overflow on desktop and mobile viewports plus print stylesheet.
- **[10 Usability Heuristics for User Interface Design](https://www.nngroup.com/articles/ten-usability-heuristics/)** — Jakob Nielsen (NN/g) (`guide`, System Status, Plain Language & Error Recovery)
  - *Why read:* Timeless checklist for visibility of system status, match to human mental models, and safe error handling.
  - *Agent research hint:* Evaluate whether controls explain their effects in plain English and provide reversible undo/reset paths.

## Best Practices

- Zero horizontal overflow on desktop and mobile viewports plus print stylesheet.

## Considerations

- Verify concrete evidence for responsive layout & print/pdf report fidelity rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Add responsive overflow tests at 390px and 1440px
- Step 2: Verify @media print expands collapsible sections
