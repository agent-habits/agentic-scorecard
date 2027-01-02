---
id: writ.l10n.i18n-and-string-externalization
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:writ.l10n.i18n-and-string-externalization"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full string externalization & localization hygiene with strict evidence verification."
persona:
  role: Localization Architect
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Localization Architect
    - CLDR / ICU Standards
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
slotAnchors:
  msp: User-facing prose is cleanly separated from low-level logic where practical.
  benchmark: UTF-8 safe formatting with locale-aware dates/numbers and message catalogs.
  aaa: Automated pseudo-localization checks verify layout resilience.
  low: Hardcoded concatenated strings break translation and pluralization.
  high: Clean UTF-8 encoding and structured translatable templates.
---

# String Externalization & Localization Hygiene

## Summary

Evaluates string externalization & localization hygiene within Readability, Inclusion & Localization Readiness (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: UTF-8 safe formatting with locale-aware dates/numbers and message catalogs. Weak posture looks like: Hardcoded concatenated strings break translation and pluralization.

## Why It Matters

Meeting this bar strengthens readability, inclusion & localization readiness outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because string externalization & localization hygiene represents a distinct, verifiable capability inside Narrative Design, Technical Writing & Editorial Craft that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in CLDR / ICU Standards, i18n Engineering.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: UTF-8 safe formatting with locale-aware dates/numbers and message catalogs.
- **When to relax**: Apply proportionally — Verify concrete evidence for string externalization & localization hygiene rather than aspirational prose.

## References & Further Reading

- **[Google Developer Documentation Style Guide](https://developers.google.com/style)** — Google (`guide`, Clarity & Inclusive Language)
  - *Why read:* Concrete reference for crisp, readable prose and consistent terminology.
  - *Agent research hint:* Evaluate `writ.l10n.i18n-and-string-externalization` (internal-repo) against: UTF-8 safe formatting with locale-aware dates/numbers and message catalogs.
- **[W3C Internationalization Quick Tips](https://www.w3.org/International/quicktips/)** — W3C (`guide`, Localization Readiness)
  - *Why read:* Essential practices for keeping text adaptable across languages and encodings.
  - *Agent research hint:* Look for UTF-8 safety, externalized strings, and accessible typography.

## Best Practices

- UTF-8 safe formatting with locale-aware dates/numbers and message catalogs.

## Considerations

- Verify concrete evidence for string externalization & localization hygiene rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Enforce UTF-8 across source and docs
- Step 2: Avoid brittle string concatenation for localized messages
