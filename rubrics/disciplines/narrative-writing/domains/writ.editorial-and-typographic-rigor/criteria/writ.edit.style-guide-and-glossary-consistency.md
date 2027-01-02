---
id: writ.edit.style-guide-and-glossary-consistency
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:writ.edit.style-guide-and-glossary-consistency"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full style guide, voice & glossary consistency with strict evidence verification."
persona:
  role: Managing Editor
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Managing Editor
    - Microsoft Writing Style Guide
docsToFollow:
  - docs/BRAND_IDENTITY.md
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
slotAnchors:
  msp: Core product terminology is spelled consistently in primary docs.
  benchmark: Consistent naming, tone, and editorial lint rules enforced across docs.
  aaa: Automated terminology linter validates glossary adherence on every PR.
  low: Conflicting product names and inconsistent voice across pages.
  high: Unified terminology and brand voice enforced across docs, UI, and CLI.
---

# Style Guide, Voice & Glossary Consistency

## Summary

Evaluates style guide, voice & glossary consistency within Style Enforcement, Link Integrity & Typesetting (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Consistent naming, tone, and editorial lint rules enforced across docs. Weak posture looks like: Conflicting product names and inconsistent voice across pages.

## Why It Matters

Meeting this bar strengthens style enforcement, link integrity & typesetting outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because style guide, voice & glossary consistency represents a distinct, verifiable capability inside Narrative Design, Technical Writing & Editorial Craft that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Microsoft Writing Style Guide, Terminology Governance.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Consistent naming, tone, and editorial lint rules enforced across docs.
- **When to relax**: Apply proportionally — Verify concrete evidence for style guide, voice & glossary consistency rather than aspirational prose.

## References & Further Reading

- **[Google Developer Documentation Style Guide](https://developers.google.com/style)** — Google (`guide`, Clarity & Inclusive Language)
  - *Why read:* Concrete reference for crisp, readable prose and consistent terminology.
  - *Agent research hint:* Evaluate `writ.edit.style-guide-and-glossary-consistency` (internal-repo) against: Consistent naming, tone, and editorial lint rules enforced across docs.
- **[W3C Internationalization Quick Tips](https://www.w3.org/International/quicktips/)** — W3C (`guide`, Localization Readiness)
  - *Why read:* Essential practices for keeping text adaptable across languages and encodings.
  - *Agent research hint:* Look for UTF-8 safety, externalized strings, and accessible typography.

## Best Practices

- Consistent naming, tone, and editorial lint rules enforced across docs.

## Considerations

- Verify concrete evidence for style guide, voice & glossary consistency rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Define canonical terms in brand/docs guides
- Step 2: Add automated checks blocking stale or conflicting terminology
