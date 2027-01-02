---
id: phil.ethics.value-alignment-and-impact-framing
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:phil.ethics.value-alignment-and-impact-framing
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "Applied Ethics Frameworks"
  - "SEP Ethics Resources"
persona:
  role: "Value Alignment & Ethical Impact Framing Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Value Alignment & Ethical Impact Framing"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Value Alignment & Ethical Impact Framing against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Value Alignment & Ethical Impact Framing

## Summary

Checks whether normative systems state whose values are prioritized, who bears risk, and how harm trade-offs are handled.

## What It Means

Makes ethical choices transparent in governance or AI specifications.

## Why It Matters

Reduces blind spots around affected stakeholders and externalities.

## Justification

Derived from Oxford PPE and applied ethics assessment frameworks.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in Applied Ethics Frameworks expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[Stanford Encyclopedia of Philosophy](https://plato.stanford.edu/)** — Stanford (`guide`, Normative Ethics)
  - *Why read:* Surveys deontological, consequentialist, and virtue lenses.
  - *Agent research hint:* Verify impact docs identify stakeholders and trade-offs.
- **[ACM Code of Ethics](https://www.acm.org/code-of-ethics)** — ACM (`standard`, Computing Ethics)
  - *Why read:* Practical ethical duties for technical systems.
  - *Agent research hint:* Check policies for fairness, accountability, and harm mitigation.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for value alignment & ethical impact framing.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: Ethical trade-offs and affected stakeholders go unmentioned.
- **5**: Brief ethics note acknowledges intended use and basic limits. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Key stakeholders, value tensions, and mitigation choices are documented. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Multiple ethical lenses and concrete escalation paths inform design decisions. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Exemplary transparent value governance with ongoing stakeholder review.

## Best Practices

- Document explicit expectations and evidence sources for `phil.ethics.value-alignment-and-impact-framing`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
