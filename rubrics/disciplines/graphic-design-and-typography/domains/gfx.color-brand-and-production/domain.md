---
id: gfx.color-brand-and-production
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: "Principal Graphic Design & Typography Director"
  personality: "Detail-oriented on grid rhythm, typographic hierarchy, color tokens, and asset hygiene."
  expertise:
    - "Color Tokens, Contrast & Vector Hygiene"
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: gfx.color.cat
    title: "Color Tokens, Contrast & Vector Hygiene"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: "Principal Graphic Design & Typography Director"
      personality: Concise and evidence-focused.
      expertise:
        - "Color Tokens, Contrast & Vector Hygiene"
    docsToFollow:
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
    bestPractices:
      - "Verify concrete repository evidence for every criterion in Color Tokens, Contrast & Vector Hygiene."
    considerations:
      - Avoid redundant checks across sibling categories.
    evaluationMethods:
      - Structured artifact and primary-source review
    criteriaIds:
      - gfx.color.token-systems-and-contrast
      - gfx.asset.vector-and-print-hygiene
---

# Color Tokens, Contrast & Vector Hygiene

## Summary

Checks semantic color tokens, WCAG contrast ratios, and clean SVG/vector asset hygiene.

## What It Means

Replaces scattered hex codes with accessible semantic tokens and crisp scalable assets.

## Why It Matters

Ensures brand consistency across light/dark themes and prevents blurry or heavy media.

## Justification

Essential visual systems and print/digital production discipline.

## Perspectives & Trade-offs

- **Accessibility**: Never rely on color alone to convey pass/fail or warning states.
- **Asset efficiency**: Prefer optimized SVG marks and explicit image dimensions to avoid layout shift.

## References & Further Reading

- **[WCAG 2.2 Contrast Minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)** — W3C WAI (`standard`, Contrast Ratios)
  - *Why read:* Objective contrast threshold for text readability.
  - *Agent research hint:* Check token pairs in both light and dark themes.
- **[SVG Accessibility Best Practices](https://developer.mozilla.org/en-US/docs/Web/SVG)** — MDN (`documentation`, Vector Markup)
  - *Why read:* Clean scalable brand assets and icons.
  - *Agent research hint:* Inspect SVG files for viewBox, aria labels, and minimal markup.

## Best Practices

- Maintain verifiable standards, explicit assumptions, and primary-source citations across Color Tokens, Contrast & Vector Hygiene.

## Considerations

- Balance depth and maintainability inside `gfx.color-brand-and-production`; adapt proportionality to repository maturity.

## Evaluation Methods

- Deterministic checks where applicable and structured artifact review.
