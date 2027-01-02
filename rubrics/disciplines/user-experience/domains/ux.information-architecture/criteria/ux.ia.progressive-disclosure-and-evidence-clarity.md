---
id: ux.ia.progressive-disclosure-and-evidence-clarity
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ux-information-arch"
component: diagnostic-reporters
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Evaluates L1 summary -> top detractors/nextSteps -> L2/L3/L4 collapsible drilldowns across Markdown, HTML, and live Ollama reports."
persona:
  role: Information Architecture Judge
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Progressive Disclosure
    - Executive Telemetry Summarization
docsToFollow:
  - src/node/reporters/markdown-reporter.mjs
  - docs/RUBRIC_CORPUS_AND_TIER_AUDIT.md
  - docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md
slotAnchors:
  msp: Report divides scores into readable sections with headings.
  benchmark: Signal-first executive summary + grouped hierarchy tables + collapsibles for dense criterion details.
  aaa: Effortless progressive disclosure from L1 league table down to SHA-256 provenance evidence across Markdown, HTML, live LLM, and SRE reports.
  low: Flat alphabetical dump of 75 verbose JSON blobs with zero summary table.
  high: "L1 9-Discipline League Table -> Top Detractors -> Risk-Ranked Next Steps -> Expandable L4 Drilldowns."
---

# 4-Level Progressive Disclosure & Signal-First Layout

## Summary

Evaluates 4-level progressive disclosure & signal-first layout within Progressive Disclosure & Evidence Scannability (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Signal-first executive summary + grouped hierarchy tables + collapsibles for dense criterion details. Weak posture looks like: Flat alphabetical dump of 75 verbose JSON blobs with zero summary table.

## Why It Matters

Meeting this bar strengthens progressive disclosure & evidence scannability outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because 4-level progressive disclosure & signal-first layout represents a distinct, verifiable capability inside User Experience (UX), Visualization & Developer Ergonomics (DX) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in NN/g Progressive Disclosure, Shneiderman Visual Information-Seeking Mantra (Overview First, Zoom & Filter, Details-on-Demand).
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Surface executive scores and top detractors before full L4 tables; keep L4 evidence compact and verifiable.
- **When to relax**: Apply proportionally — Critical as criteria count expands across comprehensive and extended packs.

## References & Further Reading

- **[Web Content Accessibility Guidelines (WCAG) 2.2](https://www.w3.org/TR/WCAG22/)** — W3C (`standard`, Perceivable, Operable, Understandable, Robust)
  - *Why read:* Global baseline for contrast, keyboard operability, semantic landmarks, and inclusive design.
  - *Agent research hint:* Evaluate `ux.ia.progressive-disclosure-and-evidence-clarity` (internal-repo) against: Signal-first executive summary + grouped hierarchy tables + collapsibles for dense criterion details.
- **[10 Usability Heuristics for User Interface Design](https://www.nngroup.com/articles/ten-usability-heuristics/)** — Jakob Nielsen (NN/g) (`guide`, System Status, Plain Language & Error Recovery)
  - *Why read:* Timeless checklist for visibility of system status, match to human mental models, and safe error handling.
  - *Agent research hint:* Evaluate whether controls explain their effects in plain English and provide reversible undo/reset paths.

## Best Practices

- Surface executive scores and top detractors before full L4 tables; keep L4 evidence compact and verifiable.

## Considerations

- Critical as criteria count expands across comprehensive and extended packs.

## Evaluation Methods

- Inspect summary-first section ordering and collapsible `<details>` usage across reporters.

## Improvement Playbook

- Step 1: Present single composite + discipline league table at scroll position zero
- Step 2: Collapse verbose criterion evidence behind native `<details>` accordions
- Step 3: Highlight top 3 highest-ROI actions immediately beside executive scores
