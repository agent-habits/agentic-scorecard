---
id: writ.rhetoric.diataxis-and-argument-structure
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:writ.rhetoric.diataxis-and-argument-structure
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "Diataxis Framework"
  - "Technical Rhetoric"
persona:
  role: "Diataxis Documentation Modes & Argument Structure Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Diataxis Documentation Modes & Argument Structure"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Diataxis Documentation Modes & Argument Structure against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Diataxis Documentation Modes & Argument Structure

## Summary

Checks whether docs separate tutorials, how-to guides, reference specs, and explanations instead of mixing modes.

## What It Means

Organizes reader-facing prose around user intent rather than internal repo history.

## Why It Matters

Makes documentation faster to scan for both humans and coding agents.

## Justification

Grounded in Daniele Procida's Diataxis documentation framework.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in Diataxis Framework expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[Diataxis Documentation Framework](https://diataxis.fr/)** — Daniele Procida (`guide`, Four Quadrants)
  - *Why read:* Distinguishes learning, doing, reference, and understanding.
  - *Agent research hint:* Check docs navigation for clear separation of guides vs reference.
- **[Google Developer Docs Style Guide](https://developers.google.com/style)** — Google (`guide`, Clarity & Audience)
  - *Why read:* Actionable technical writing conventions.
  - *Agent research hint:* Scan docs for concise headings, active voice, and scannable steps.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for diataxis documentation modes & argument structure.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: All documentation mixes tutorials, specs, and essays into one wall of text.
- **5**: Basic README quickstart separates installation from background notes. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Tutorials, concise guides, reference specs, and philosophy pages sit cleanly apart. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Cross-links route readers smoothly between modes without duplication. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Exemplary Diataxis-aligned documentation praised for clarity and low cognitive load.

## Best Practices

- Document explicit expectations and evidence sources for `writ.rhetoric.diataxis-and-argument-structure`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
