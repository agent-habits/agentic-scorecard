---
id: legal.oss.third-party-notices-and-sbom
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
probeId: probe:legal.oss.third-party-notices-and-sbom
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "NTIA SBOM Elements"
  - "OpenChain ISO/IEC 5230"
persona:
  role: "Third-Party Notices & SBOM Transparency Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Third-Party Notices & SBOM Transparency"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Third-Party Notices & SBOM Transparency against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Third-Party Notices & SBOM Transparency

## Summary

Checks whether bundled fonts, libraries, and runtime dependencies carry proper attribution or SBOM inventory.

## What It Means

Documents external code and assets shipped inside bundles or containers.

## Why It Matters

Simplifies enterprise security and legal intake reviews.

## Justification

Grounded in OpenChain and NTIA SBOM minimum elements.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in NTIA SBOM Elements expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[NTIA SBOM Elements](https://www.ntia.gov/report/2021/minimum-elements-software-bill-materials-sbom)** — NTIA (`standard`, Minimum Elements)
  - *Why read:* Defines baseline dependency transparency.
  - *Agent research hint:* Check lockfiles, bundled fonts, and SBOM exports.
- **[OpenChain](https://www.openchainproject.org/)** — OpenChain (`standard`, Notices)
  - *Why read:* Tracks required attribution notices.
  - *Agent research hint:* Verify NOTICE or attribution docs cover bundled assets.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for third-party notices & sbom transparency.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Bundled third-party assets or dependencies lack inventory.
- **5**: Lockfiles exist for build/dev toolchains. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Attribution notes document bundled fonts, icons, and packages. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Release pipelines generate machine-readable SBOM artifacts. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Signed, verifiable SBOM and attribution ledger accompany every release.

## Best Practices

- Document explicit expectations and evidence sources for `legal.oss.third-party-notices-and-sbom`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`deterministic-no-llm`).
