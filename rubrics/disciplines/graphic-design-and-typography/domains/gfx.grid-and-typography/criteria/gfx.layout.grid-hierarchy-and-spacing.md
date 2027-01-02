---
id: gfx.layout.grid-hierarchy-and-spacing
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:gfx.layout.grid-hierarchy-and-spacing
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "Swiss Grid Systems"
  - "MDN CSS Grid"
persona:
  role: "Grid Hierarchy & Spacing Rhythm Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Grid Hierarchy & Spacing Rhythm"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Grid Hierarchy & Spacing Rhythm against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Grid Hierarchy & Spacing Rhythm

## Summary

Checks whether layouts follow a consistent spacing scale and responsive grid without ad-hoc pixel drift.

## What It Means

Uses predictable margins, gutters, and breakpoints across views.

## Why It Matters

Creates visual calm and prevents cramped or misaligned sections.

## Justification

Derived from Swiss grid and modular spacing systems.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in Swiss Grid Systems expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[MDN CSS Grid](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout)** — MDN (`documentation`, Grid Systems)
  - *Why read:* Defines fluid responsive grids.
  - *Agent research hint:* Inspect CSS files for grid definitions and breakpoints.
- **[Practical Typography](https://practicaltypography.com/)** — Matthew Butterick (`book`, Page Margins)
  - *Why read:* Balances density with breathing room.
  - *Agent research hint:* Check spacing consistency and mobile overflow.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for grid hierarchy & spacing rhythm.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Arbitrary inconsistent margins and broken alignment appear.
- **5**: Core views share consistent containers and primary breakpoints. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Modular spacing tokens govern padding, gaps, and section rhythm. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Automated desktop and mobile checks verify zero overflow or overlap. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Exemplary editorial grid harmony across every screen width and theme.

## Best Practices

- Document explicit expectations and evidence sources for `gfx.layout.grid-hierarchy-and-spacing`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
