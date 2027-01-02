---
id: legal.oss.license-compatibility-and-spdx
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
probeId: probe:legal.oss.license-compatibility-and-spdx
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "SPDX Specification"
  - "Choose a License"
persona:
  role: "License Declaration & SPDX Compatibility Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "License Declaration & SPDX Compatibility"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits License Declaration & SPDX Compatibility against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# License Declaration & SPDX Compatibility

## Summary

Checks whether a root LICENSE file and matching SPDX identifiers exist across package manifests.

## What It Means

Declares exact reuse terms consistently across languages.

## Why It Matters

Prevents legal ambiguity for downstream adopters.

## Justification

Derived from SPDX and OpenChain license governance.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in SPDX Specification expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[SPDX License List](https://spdx.org/licenses/)** — Linux Foundation (`standard`, SPDX IDs)
  - *Why read:* Standardizes license names.
  - *Agent research hint:* Compare LICENSE text against manifest license fields.
- **[OpenChain](https://www.openchainproject.org/)** — OpenChain (`standard`, Compatibility)
  - *Why read:* Checks dependency license alignment.
  - *Agent research hint:* Flag copyleft conflicts in permissive packages.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for license declaration & spdx compatibility.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: No LICENSE file or manifest license declaration exists.
- **5**: Root LICENSE exists matching primary package manifest. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: All polyglot manifests declare matching valid SPDX identifiers. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Automated checks flag incompatible dependency licenses in CI. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Continuous SPDX header and compatibility verification across releases.

## Best Practices

- Document explicit expectations and evidence sources for `legal.oss.license-compatibility-and-spdx`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`deterministic-no-llm`).
