---
id: writ.edit.typographic-and-terminology-rigor
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:domain-catalog-coverage"
component: extended-writing
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: Audits structured Markdown formatting, callout tables, glossary synchronization, and zero broken cross-references.
persona:
  role: "Copy & Typography Inspector"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Editorial Typesetting
    - Canonical Glossaries
    - Link Hygiene
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
slotAnchors:
  msp: Valid Markdown syntax with clean headings and readable code spans.
  benchmark: Consistent callouts, aligned tables, and working relative links across docs.
  aaa: "Automated CI prose/terminology linter + link checker + print-grade typographic hierarchy across 100% of pages."
  low: Broken Markdown tables, unclosed fences, and 404 relative file links.
  high: Clean scannable specifications parsed deterministically into downstream JSON packs.
---

# Structural Typography, Clean Callouts & Canonical Glossary Sync

## Summary

Evaluates structural typography, clean callouts & canonical glossary sync within Style Enforcement, Link Integrity & Typesetting (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Consistent callouts, aligned tables, and working relative links across docs. Weak posture looks like: Broken Markdown tables, unclosed fences, and 404 relative file links.

## Why It Matters

Meeting this bar strengthens style enforcement, link integrity & typesetting outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because structural typography, clean callouts & canonical glossary sync represents a distinct, verifiable capability inside Narrative Design, Technical Writing & Editorial Craft that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in CommonMark / GitHub Flavored Markdown Spec, Robert Bringhurst Elements of Typographic Style.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Format dense specifications cleanly with tables, anchor headings, and verified cross-file links.
- **When to relax**: Apply proportionally — Extended criterion ready for automated Markdown link/prose CI checks.

## References & Further Reading

- **[Google Developer Documentation Style Guide](https://developers.google.com/style)** — Google (`guide`, Clarity & Inclusive Language)
  - *Why read:* Concrete reference for crisp, readable prose and consistent terminology.
  - *Agent research hint:* Evaluate `writ.edit.typographic-and-terminology-rigor` (internal-repo) against: Consistent callouts, aligned tables, and working relative links across docs.
- **[W3C Internationalization Quick Tips](https://www.w3.org/International/quicktips/)** — W3C (`guide`, Localization Readiness)
  - *Why read:* Essential practices for keeping text adaptable across languages and encodings.
  - *Agent research hint:* Look for UTF-8 safety, externalized strings, and accessible typography.

## Best Practices

- Format dense specifications cleanly with tables, anchor headings, and verified cross-file links.

## Considerations

- Extended criterion ready for automated Markdown link/prose CI checks.

## Evaluation Methods

- Inspect Markdown corpus hygiene and cross-reference density.

## Improvement Playbook

- Step 1: Enforce consistent heading levels, table widths, and KaTeX/code fencing
- Step 2: Synchronize canonical glossary terms across all documentation headers
- Step 3: Validate every internal relative link and file citation automatically in CI
