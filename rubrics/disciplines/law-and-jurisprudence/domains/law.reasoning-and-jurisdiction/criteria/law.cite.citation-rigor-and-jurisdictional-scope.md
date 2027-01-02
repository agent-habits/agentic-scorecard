---
id: law.cite.citation-rigor-and-jurisdictional-scope
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:law.cite.citation-rigor-and-jurisdictional-scope
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "Bluebook Citation Norms"
  - "Jurisdictional Scoping"
persona:
  role: "Citation Rigor & Jurisdictional Scoping Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Citation Rigor & Jurisdictional Scoping"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Citation Rigor & Jurisdictional Scoping against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Citation Rigor & Jurisdictional Scoping

## Summary

Checks whether legal references specify jurisdiction, effective date, authority level, and non-legal-advice disclaimer.

## What It Means

Prevents applying outdated or out-of-jurisdiction rules blindly.

## Why It Matters

Protects users relying on legal-tech tools across regions.

## Justification

Core legal research and Bluebook verification discipline.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in Bluebook Citation Norms expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[Harvard Law Citation Guide](https://guides.library.harvard.edu/bluebook)** — Harvard Law (`guide`, Authority Citation)
  - *Why read:* Pinpoint citation expectations.
  - *Agent research hint:* Scan docs for jurisdiction labels, dates, and pinpoint refs.
- **[Cornell LII](https://www.law.cornell.edu/)** — Cornell Law (`standard`, Current Codes)
  - *Why read:* Verifies authoritative statutory links.
  - *Agent research hint:* Check non-legal-advice disclaimer presence.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for citation rigor & jurisdictional scoping.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Legal claims omit jurisdiction, dates, or source citations.
- **5**: Basic jurisdiction note and high-level source links exist. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Pinpoint citations, effective dates, and explicit non-advice disclaimer appear. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Distinguishes binding vs persuasive authority across every cited rule. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Continuously maintained citation ledger tracking statutory amendments.

## Best Practices

- Document explicit expectations and evidence sources for `law.cite.citation-rigor-and-jurisdictional-scope`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
