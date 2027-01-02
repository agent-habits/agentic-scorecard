---
id: gfx.grid-and-typography
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: "Principal Graphic Design & Typography Director"
  personality: "Detail-oriented on grid rhythm, typographic hierarchy, color tokens, and asset hygiene."
  expertise:
    - "Layout Grids & Typographic Hierarchy"
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: gfx.grid.cat
    title: "Layout Grids & Typographic Hierarchy"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: "Principal Graphic Design & Typography Director"
      personality: Concise and evidence-focused.
      expertise:
        - "Layout Grids & Typographic Hierarchy"
    docsToFollow:
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
    bestPractices:
      - "Verify concrete repository evidence for every criterion in Layout Grids & Typographic Hierarchy."
    considerations:
      - Avoid redundant checks across sibling categories.
    evaluationMethods:
      - Structured artifact and primary-source review
    criteriaIds:
      - gfx.layout.grid-hierarchy-and-spacing
      - gfx.type.typographic-scale-and-legibility
---

# Layout Grids & Typographic Hierarchy

## Summary

Checks consistent spacing scales, responsive grid alignment, and readable type ramp.

## What It Means

Ensures visual layout follows predictable proportions instead of arbitrary pixel tweaks.

## Why It Matters

Cohesive hierarchy guides the eye straight to decisions and alerts.

## Justification

Core foundation of Swiss/Bauhaus graphic design programs.

## Perspectives & Trade-offs

- **Editorial restraint**: Limit font families and size steps to keep pages calm and authoritative.
- **Responsive craft**: Test narrow mobile viewports alongside wide desktop monitors.

## References & Further Reading

- **[Practical Typography](https://practicaltypography.com/)** — Matthew Butterick (`book`, Line Length & Spacing)
  - *Why read:* Quantifies comfortable reading measure.
  - *Agent research hint:* Inspect CSS for max-width measure and spacing tokens.
- **[CSS Grid Layout Guide](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout)** — MDN (`documentation`, Responsive Grids)
  - *Why read:* Standard implementation of fluid web grids.
  - *Agent research hint:* Check CSS rules for consistent grid/breakpoint definitions.

## Best Practices

- Maintain verifiable standards, explicit assumptions, and primary-source citations across Layout Grids & Typographic Hierarchy.

## Considerations

- Balance depth and maintainability inside `gfx.grid-and-typography`; adapt proportionality to repository maturity.

## Evaluation Methods

- Deterministic checks where applicable and structured artifact review.
