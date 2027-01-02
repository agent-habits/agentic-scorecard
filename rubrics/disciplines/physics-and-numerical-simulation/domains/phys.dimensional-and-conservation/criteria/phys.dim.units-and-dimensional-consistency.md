---
id: phys.dim.units-and-dimensional-consistency
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:phys.dim.units-and-dimensional-consistency
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "BIPM SI Units"
  - "MIT 8.01 Dimensional Analysis"
persona:
  role: "Explicit Units & Dimensional Consistency Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Explicit Units & Dimensional Consistency"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Explicit Units & Dimensional Consistency against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Explicit Units & Dimensional Consistency

## Summary

Checks whether physical inputs, constants, and outputs carry explicit SI units and safe conversion checks.

## What It Means

Documents or enforces unit types across formulas and configs.

## Why It Matters

Eliminates silent unit-mismatch failures.

## Justification

Derived from BIPM SI standards and MIT 8.01 dimensional analysis.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in BIPM SI Units expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[SI Brochure](https://www.bipm.org/en/publications/si-brochure)** — BIPM (`standard`, Units)
  - *Why read:* Authoritative SI unit conventions.
  - *Agent research hint:* Check parameter names and configs for unit suffixes.
- **[MIT OCW 8.01](https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/)** — MIT OCW (`course`, Dimensions)
  - *Why read:* Checks equation consistency by unit.
  - *Agent research hint:* Verify formula comments and conversion helpers.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for explicit units & dimensional consistency.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Bare untyped numbers mix units without documentation.
- **5**: Key physical constants and configs document explicit units. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Consistent SI unit conventions and conversion tests exist. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Typed unit libraries or static checks guard physical formulas. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Automated dimensional checks cover every simulation boundary.

## Best Practices

- Document explicit expectations and evidence sources for `phys.dim.units-and-dimensional-consistency`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
