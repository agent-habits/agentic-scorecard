---
id: law.irac.structured-legal-reasoning
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:law.irac.structured-legal-reasoning
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "ABA Legal Writing Standards"
  - "IRAC Methodology"
persona:
  role: "IRAC Analytical Reasoning Structure Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "IRAC Analytical Reasoning Structure"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits IRAC Analytical Reasoning Structure against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# IRAC Analytical Reasoning Structure

## Summary

Checks whether legal memos or policy analyses separate Issue, Rule, Application, and Conclusion cleanly.

## What It Means

Avoids jumping straight to conclusions without applying controlling rules to facts.

## Why It Matters

Makes legal reasoning auditable and easier for counsel to review.

## Justification

Derived from ABA legal writing pedagogy.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in ABA Legal Writing Standards expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[Cornell LII](https://www.law.cornell.edu/)** — Cornell Law (`standard`, Rule Identification)
  - *Why read:* Clarifies controlling legal texts.
  - *Agent research hint:* Check memos for separated issue, rule, analysis, and conclusion headings.
- **[Harvard Law Citation Guide](https://guides.library.harvard.edu/bluebook)** — Harvard Law (`guide`, Structured Authority)
  - *Why read:* Pairs analysis with traceable authority.
  - *Agent research hint:* Look for explicit counter-arguments and exception handling.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for irac analytical reasoning structure.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Conclusions appear without separated facts, rules, or analysis.
- **5**: Issue and conclusion are stated with informal rule notes. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Structured IRAC sections clearly map rules to specific factual patterns. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Addresses exceptions, ambiguities, and competing interpretations thoroughly. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Exemplary structured analysis ready for formal counsel review.

## Best Practices

- Document explicit expectations and evidence sources for `law.irac.structured-legal-reasoning`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
