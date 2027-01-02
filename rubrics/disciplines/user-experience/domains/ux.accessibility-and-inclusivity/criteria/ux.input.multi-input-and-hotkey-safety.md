---
id: ux.input.multi-input-and-hotkey-safety
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:multi-input-hotkey-safety"
component: interactive-input
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: Audits keyboard, pointer/touch, and optional gamepad parity, browser-reserved shortcut safety, and mobile touch-overlay layout clearance.
persona:
  role: "Cross-Device Input & Ergonomics Auditor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - "Keyboard & Gamepad Parity"
    - Touch Target Ergonomics
    - Browser Shortcut Safety
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
  - AGENTS.md
slotAnchors:
  msp: Primary interactions work reliably with mouse/keyboard without breaking native form typing.
  benchmark: Keyboard and pointer/touch parity verified with guarded shortcut handling and responsive hit targets.
  aaa: Full keyboard, touch, pointer, and gamepad parity with remappable keys, safe-area inset handling, and zero reserved-chord conflicts.
  low: "Global `keydown` unconditionally calls `preventDefault()`, trapping browser reload/tab switching or breaking mobile tap input."
  high: Context-guarded handlers across keyboard/touch/pointer/gamepad with documented shortcut maps and safe-area mobile layout.
---

# Multi-Input Parity, Browser-Safe Hotkeys & Mobile Overlay Safety

## Summary

Evaluates multi-input parity, browser-safe hotkeys & mobile overlay safety within Accessibility, Semantics & Colorblind-Safe Telemetry (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Keyboard and pointer/touch parity verified with guarded shortcut handling and responsive hit targets. Weak posture looks like: Global `keydown` unconditionally calls `preventDefault()`, trapping browser reload/tab switching or breaking mobile tap input.

## Why It Matters

Meeting this bar strengthens accessibility, semantics & colorblind-safe telemetry outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because multi-input parity, browser-safe hotkeys & mobile overlay safety represents a distinct, verifiable capability inside User Experience (UX), Visualization & Developer Ergonomics (DX) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in WCAG 2.2 Pointer Gestures & Character Key Shortcuts (2.1.4 / 2.5.1), W3C ARIA Authoring Practices Keyboard Interaction Patterns.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Support keyboard and pointer/touch controls equivalently without hijacking browser-reserved chords (`Ctrl+T`, `Ctrl+W`, `Ctrl+R`).
- **When to relax**: Apply proportionally — On mobile viewports, floating controls must respect safe-area insets and avoid occluding primary content.

## References & Further Reading

- **[Web Content Accessibility Guidelines (WCAG) 2.2](https://www.w3.org/TR/WCAG22/)** — W3C (`standard`, Perceivable, Operable, Understandable, Robust)
  - *Why read:* Global baseline for contrast, keyboard operability, semantic landmarks, and inclusive design.
  - *Agent research hint:* Evaluate `ux.input.multi-input-and-hotkey-safety` (internal-repo) against: Keyboard and pointer/touch parity verified with guarded shortcut handling and responsive hit targets.
- **[10 Usability Heuristics for User Interface Design](https://www.nngroup.com/articles/ten-usability-heuristics/)** — Jakob Nielsen (NN/g) (`guide`, System Status, Plain Language & Error Recovery)
  - *Why read:* Timeless checklist for visibility of system status, match to human mental models, and safe error handling.
  - *Agent research hint:* Evaluate whether controls explain their effects in plain English and provide reversible undo/reset paths.

## Best Practices

- Support keyboard and pointer/touch controls equivalently without hijacking browser-reserved chords (`Ctrl+T`, `Ctrl+W`, `Ctrl+R`).
- Gate `event.preventDefault()` on input focus context so text fields and screen-reader shortcuts keep working.

## Considerations

- On mobile viewports, floating controls must respect safe-area insets and avoid occluding primary content.

## Evaluation Methods

- Static scan of keyboard/pointer/touch/gamepad handlers, `preventDefault()` guards, and viewport safe-area rules.

## Improvement Playbook

- Step 1: Audit all global `keydown` listeners to avoid swallowing text inputs or browser-reserved chords
- Step 2: Ensure primary controls support both keyboard and pointer/touch input (plus gamepad where interactive)
- Step 3: Apply `env(safe-area-inset-*)` and hide overlapping mobile overlays on desktop/landscape breakpoints
