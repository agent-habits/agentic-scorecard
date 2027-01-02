---
id: user-experience
weight: 1.2
scope: core
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Principal UX/DX Director & Information Architect"
  personality: Human-centric, clarity-obsessed, committed to accessible visual dashboards and 1-command CLI ergonomics.
  expertise:
    - Information Architecture
    - Accessible Dashboards (WCAG 2.2)
    - CLI Ergonomics
    - Progressive Disclosure
    - Configuration Dials Clarity
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - docs/LIGHTWEIGHT_VS_COMPREHENSIVE.md
  - docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md
domainIds:
  - ux.reporting-and-visualization
  - ux.accessibility-and-inclusivity
  - ux.information-architecture
  - ux.developer-ergonomics
industryStandards:
  - WCAG 2.2 Level AA
  - clig.dev CLI Ergonomics
  - Google Material 3 / Accessible Dark-Light Contrast
---

# User Experience (UX), Visualization & Developer Ergonomics (DX)

## Summary

Evaluates how clearly, accessibly, and effortlessly both end users and developers can understand outputs, configure behavior, and navigate workflows without guesswork.

## What It Means

Strong UX and DX present clear hierarchy, readable plain-English labels, keyboard/screen-reader accessibility, sensible defaults, and helpful error recovery. Weak UX hides critical controls behind jargon, relies on color alone, dumps raw JSON at humans, or breaks on mobile/print views.

## Why It Matters

Governance tools only work if humans actually understand and use them. Clear UX reduces support friction, prevents misconfiguration errors, widens accessibility, and keeps humans confidently above the loop instead of clicking blindly through warnings.

## Justification

Even mathematically perfect scoring fails if operators cannot tell what a number means, why a finding matters, or which safe lever to pull next. UX and DX turn raw engine output into usable human judgment.

## Perspectives & Trade-offs

- **Canonical origin**: Rooted in W3C WCAG 2.2 accessibility standards, Nielsen Norman Group usability heuristics, and developer-experience principles from CLI and API design research.
- **Pragmatic delivery**: Focus first on plain-English copy, predictable navigation, accessible contrast/keyboard flows, and progressive disclosure of dense details rather than decorative polish.
- **When to relax**: Internal diagnostic scripts run exclusively in automated pipelines need clean exit codes and machine-readable JSON more than visual dashboard polish.

## References & Further Reading

- **[Web Content Accessibility Guidelines (WCAG) 2.2](https://www.w3.org/TR/WCAG22/)** — W3C (`standard`, Perceivable, Operable, Understandable, Robust)
  - *Why read:* Global baseline for contrast, keyboard operability, semantic landmarks, and inclusive design.
  - *Agent research hint:* Inspect HTML/TSX semantics, ARIA labels, focus management, and contrast tokens across views.
- **[10 Usability Heuristics for User Interface Design](https://www.nngroup.com/articles/ten-usability-heuristics/)** — Jakob Nielsen (NN/g) (`guide`, System Status, Plain Language & Error Recovery)
  - *Why read:* Timeless checklist for visibility of system status, match to human mental models, and safe error handling.
  - *Agent research hint:* Evaluate whether controls explain their effects in plain English and provide reversible undo/reset paths.

## Best Practices

- Provide machine-readable JSON, GitHub-native Markdown registers, and accessible HTML dashboards.
- Support intuitive 1-command CLI flags with helpful error recovery and documented dials.

## Considerations

- Human-Above-the-Loop governors need instant visual comprehension of 4-level rollups and active detractors.

## Evaluation Methods

- HTML dashboard & Markdown register inspection
- WCAG ARIA & contrast check
- CLI & config dial discoverability audit

## Improvement Playbook

- Step 1: Ensure semantic landmarks, `:focus-visible`, Dark/Light themes, and `@media print` in all HTML UIs
- Step 2: Provide live filter/search + SVG visuals
- Step 3: Keep CLI dials discoverable with safe defaults

## Action Item Templates

- [P1] Run `ui_auditor` checks (`>= 9.0/10`) across local server & static docs/site
- [P2] Add keyboard navigation & filter controls

## Agent Instructions

Audit real HTML/CLI UX from a first-time user's standpoint and suggest concrete accessibility and navigation upgrades.
