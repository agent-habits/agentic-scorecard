---
id: writ.a11y.reading-level-and-inclusive-tone
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:writ.a11y.reading-level-and-inclusive-tone"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full plain-language clarity & inclusive tone with strict evidence verification."
persona:
  role: Plain-Language Editor
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Plain-Language Editor
    - Plain Language Guidelines
docsToFollow:
  - CODE_OF_CONDUCT.md
  - docs/BRAND_IDENTITY.md
slotAnchors:
  msp: Documentation avoids unnecessary jargon and keeps sentences readable.
  benchmark: Consistent respectful tone aligned with Code of Conduct and audience needs.
  aaa: Readability checks and inclusive-language linting pass in CI.
  low: Opaque acronym soup alienates newcomers and obscures instructions.
  high: Clear, concise, jargon-free documentation accessible to diverse readers.
---

# Plain-Language Clarity & Inclusive Tone

## Summary

Evaluates plain-language clarity & inclusive tone within Readability, Inclusion & Localization Readiness (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Consistent respectful tone aligned with Code of Conduct and audience needs. Weak posture looks like: Opaque acronym soup alienates newcomers and obscures instructions.

## Why It Matters

Meeting this bar strengthens readability, inclusion & localization readiness outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because plain-language clarity & inclusive tone represents a distinct, verifiable capability inside Narrative Design, Technical Writing & Editorial Craft that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Plain Language Guidelines, Inclusive Terminology.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Consistent respectful tone aligned with Code of Conduct and audience needs.
- **When to relax**: Apply proportionally — Verify concrete evidence for plain-language clarity & inclusive tone rather than aspirational prose.

## References & Further Reading

- **[Google Developer Documentation Style Guide](https://developers.google.com/style)** — Google (`guide`, Clarity & Inclusive Language)
  - *Why read:* Concrete reference for crisp, readable prose and consistent terminology.
  - *Agent research hint:* Evaluate `writ.a11y.reading-level-and-inclusive-tone` (internal-repo) against: Consistent respectful tone aligned with Code of Conduct and audience needs.
- **[W3C Internationalization Quick Tips](https://www.w3.org/International/quicktips/)** — W3C (`guide`, Localization Readiness)
  - *Why read:* Essential practices for keeping text adaptable across languages and encodings.
  - *Agent research hint:* Look for UTF-8 safety, externalized strings, and accessible typography.

## Best Practices

- Consistent respectful tone aligned with Code of Conduct and audience needs.

## Considerations

- Verify concrete evidence for plain-language clarity & inclusive tone rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Replace internal jargon with plain user-facing descriptions
- Step 2: Maintain clear onboarding summaries at the top of key docs
