---
id: ux.gov.control-plane-discoverability-and-safe-tuning
weight: 1.0
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.5
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
verificationTracks:
  - static
probeId: "probe:gov-ergo-control-plane-safe-tuning"
origin: core
tierEvaluation:
  standard: Check for plain-English policy controls, preset selection, and non-destructive dry-run or preview simulation.
  comprehensive: Verify visual scope cascade with 1-click reset to inherited, reading rooms, and task-grouped settings.
persona:
  role: Control Plane & Safety UX Reviewer
  personality: Focused on making every lever understandable, previewable, and safely reversible.
  expertise:
    - Safe Control Planes
    - Progressive Disclosure
    - Reversibility & Impact Simulation
docsToFollow:
  - AGENTS.md
  - docs/FRAMEWORK_ARCHITECTURE.md
parameters: []
---

# Control Plane Discoverability & Safe Tuning

## Summary

Checks whether operators can discover, understand, preview the impact of, and safely reset governance settings without guessing cryptic keys.

## What It Means

Good: a plain-English cockpit offers named presets, a visual scope cascade (`Defaults -> Preset -> Org -> Group -> Repo -> App`), a live read-only impact preview before saving, and a 1-click **Reset to inherited** button. Bad: opaque forms that silently mutate org policy with zero preview or undo path.

## Why It Matters

Safe tuning prevents accidental mass regressions across repositories while building operator confidence in adjusting governance deliberately.

## Justification

Even well-written policy files fall short if the interactive UI exposes raw internal jargon or forces blind trial-and-error changes.

## Perspectives & Trade-offs

- **Canonical origin**: Draws from NN/g usability heuristics (visibility of system status, error prevention, user control and freedom) and Human-in-the-Loop control design.
- **Pragmatic delivery**: Pair concise 1-line explanations on every lever with a fast read-only simulator and task-grouped settings tabs.
- **When to relax**: Headless CLI-only tools satisfy safe tuning through `--dry-run` previews and `--config explain` rather than web dashboards.

## References & Further Reading

- **[10 Usability Heuristics — Error Prevention & Control](https://www.nngroup.com/articles/ten-usability-heuristics/)** — Jakob Nielsen (NN/g) (`guide`, Heuristics #3 & #5)
  - *Why read:* Explains why reversible resets and pre-commit confirmations prevent costly operator mistakes.
  - *Agent research hint:* Check whether policy controls offer plain-English help, impact preview, and one-click reset.
- **[NN/g: Progressive Disclosure](https://www.nngroup.com/articles/progressive-disclosure/)** — Jakob Nielsen (`article`, Managing Complex Settings)
  - *Why read:* Shows how grouping settings by human tasks keeps complex control planes calm and scannable.
  - *Agent research hint:* Inspect Settings organization, Reading Rooms, and visual inheritance displays.

## Best Practices

- Show the active inheritance cascade visually and provide a 1-click reset to inherited defaults on overridden knobs.
- Preview score and finding deltas across repos using a strictly read-only simulator before persisting policy edits.

## Considerations

- Keep controls calm and accessible in both dark and light themes across desktop and mobile viewports.

## Evaluation Methods

- Deterministic inspection of control strip UI, scope cascade/reset controls, read-only simulator endpoint, reading rooms, and task-grouped settings.

## Improvement Playbook

- Step 1: Add plain-English preset, enforcement, depth, and reference score controls with inline help.
- Step 2: Implement a non-mutating simulation endpoint (`POST /api/v1/policy/simulate`) previewing score/finding deltas.
- Step 3: Add visual scope cascade pills, 1-click reset, Reading Rooms, and task-grouped settings.

## 1–10 Enablement Guide

- **1**: Settings are scattered with cryptic labels, no preview, and no safe reset path. | *Evidence:* No preview/reset/task grouping signals. | *How-to:* Add plain-English descriptions to core controls.
- **4**: Basic policy forms exist, but lack dry-run impact preview or inheritance visibility. | *Evidence:* Mutating forms without simulator or cascade view. | *How-to:* Show which layer supplies each value and add a reset button.
- **6**: Plain-English controls and task-grouped settings make common adjustments clear. | *Evidence:* Task-grouped settings and control hints present. | *How-to:* Wire a read-only impact simulator before saving policy changes.
- **8**: Cockpit includes presets, visual cascade + 1-click reset, non-mutating impact simulator, and dedicated Reading Rooms. | *Evidence:* Verified simulator API, reset UX, and Reading Rooms. | *How-to:* Add Playwright E2E and axe checks covering every cockpit flow.
- **10**: Reference-grade control plane combining clarity, zero-mutation previews, accessibility, and full CLI/UI parity. | *Evidence:* Passing Playwright + axe matrix across themes and viewports. | *How-to:* Keep every new policy lever paired with rationale and preview support.
