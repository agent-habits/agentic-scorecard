---
id: writ.editorial-and-typographic-rigor
weight: 0.9
origin: extended
tiers:
  - comprehensive
persona:
  role: "Managing Production & Copy Editor"
  personality: Zero tolerance for broken links, unformatted code blocks, or inconsistent naming conventions.
  expertise:
    - Copy Editing
    - Markdown Link Checking
    - Structural Typography
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: writ.edit.formatting-and-links
    title: "Typographic Polish, Glossary Sync & Link Hygiene"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: "Production Copy & Typesetting Judge"
      personality: Checks formatting hygiene, heading order, and valid internal references.
      expertise:
        - Structural Typography
        - Markdown Hygiene
    docsToFollow:
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
    bestPractices:
      - Keep tables aligned, math notation properly fenced, and internal relative links resolved cleanly.
    considerations:
      - Essential for multi-document Markdown knowledge bases.
    evaluationMethods:
      - Check Markdown formatting and link resolution
    criteriaIds:
      - writ.edit.typographic-and-terminology-rigor
      - writ.edit.style-guide-and-glossary-consistency
---

# Style Enforcement, Link Integrity & Typesetting

## Summary

Governs style enforcement, link integrity & typesetting under Narrative Design, Technical Writing & Editorial Craft so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong style enforcement, link integrity & typesetting means teams enforce automated link checking, consistent heading hierarchies, and scannable typographic formatting. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent style enforcement, link integrity & typesetting reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about narrative writing quality.

## Justification

Included under Narrative Design, Technical Writing & Editorial Craft because style enforcement, link integrity & typesetting catches failure modes that generic code metrics miss, viewed through the lens of Managing Production & Copy Editor.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in Plain Language guidelines, W3C internationalization/typography standards, and Diátaxis writing clarity.
- **Pragmatic delivery**: Start with the highest-signal baseline: Enforce automated link checking, consistent heading hierarchies, and scannable typographic formatting.
- **When to relax**: Adapt proportionality carefully — Turns raw prose dumps into crisp reference publications.

## References & Further Reading

- **[Google Developer Documentation Style Guide](https://developers.google.com/style)** — Google (`guide`, Clarity & Inclusive Language)
  - *Why read:* Concrete reference for crisp, readable prose and consistent terminology.
  - *Agent research hint:* Check for style guides, link integrity, and readable structure.
- **[W3C Internationalization Quick Tips](https://www.w3.org/International/quicktips/)** — W3C (`guide`, Localization Readiness)
  - *Why read:* Essential practices for keeping text adaptable across languages and encodings.
  - *Agent research hint:* Look for UTF-8 safety, externalized strings, and accessible typography.

## Best Practices

- Enforce automated link checking, consistent heading hierarchies, and scannable typographic formatting.

## Considerations

- Turns raw prose dumps into crisp reference publications.

## Evaluation Methods

- Inspect Markdown link hygiene and stylistic formatting consistency
