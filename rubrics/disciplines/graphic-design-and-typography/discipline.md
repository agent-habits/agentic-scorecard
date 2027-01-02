---
id: graphic-design-and-typography
weight: 1.0
scope: extended
origin: extended
maturityStatus: beta
tiers:
  - comprehensive
curriculumSources:
  - "Swiss/Bauhaus Grid Foundations"
  - "RISD Graphic Design Curriculum"
  - "WCAG 2.2 Visual Contrast"
enhancementUrl: "https://github.com/agent-habits/agentic-scorecard/issues/new?template=rubric_proposal.yml"
persona:
  role: "Principal Graphic Design & Typography Director"
  personality: "Detail-oriented on grid rhythm, typographic hierarchy, color tokens, and asset hygiene."
  expertise:
    - "Swiss Grid Systems"
    - "Typographic Scale"
    - "Color & Contrast Tokens"
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
domainIds:
  - gfx.grid-and-typography
  - gfx.color-brand-and-production
industryStandards:
  - "WCAG 2.2 Color Contrast"
  - "Swiss Typographic Grid Principles"
---

# Graphic Design, Grids & Typography

## Summary

Evaluates layout grid consistency, typographic scale and legibility, semantic color tokens, and clean vector/print asset hygiene.

## What It Means

Brings classical graphic design foundations into UI stylesheets, brand tokens, documentation sites, and static assets.

## Why It Matters

Disciplined hierarchy and typography reduce cognitive load and make complex governance data effortless to scan.

## Justification

Derived from Bauhaus/Swiss grid pedagogy, RISD foundations, and WCAG 2.2 contrast guidelines.

## Perspectives & Trade-offs

- **Visual craft**: Consistent grids, deliberate white space, and restrained type scales elevate readability immediately.
- **Engineering reality**: Express design rules as shared CSS custom properties and tokens so agents never invent ad-hoc hex codes.

## References & Further Reading

- **[Practical Typography](https://practicaltypography.com/)** — Matthew Butterick (`book`, Hierarchy & Measure)
  - *Why read:* Crisp, practical guidance on line length, leading, and contrast.
  - *Agent research hint:* Check stylesheets for readable measure and consistent type ramp.
- **[WCAG 2.2 Contrast Minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)** — W3C WAI (`standard`, Visual Accessibility)
  - *Why read:* Measurable luminance contrast ratios for text and UI.
  - *Agent research hint:* Audit CSS token pairs for contrast compliance.

## Best Practices

- Document explicit scope, assumptions, and authoritative curriculum references for Graphic Design, Grids & Typography and tie claims to inspectable repository artifacts.

## Considerations

- Opt-in evaluation (`--disciplines graphic-design-and-typography`). Apply proportionally to repository scope and risk; consult domain disclaimers where regulated.

## Evaluation Methods

- Repository artifact and metadata inspection
- Primary-source citation and scope review
- Structured domain peer review

## Improvement Playbook

- Step 1: Document explicit scope, assumptions, and primary syllabus references in repository docs.
- Step 2: Add repeatable verification checks or structured peer-review records tied to concrete files.

## Action Item Templates

- Add missing provenance, scope, or verification artifacts for `graphic-design-and-typography`.

## Agent Instructions

- Evaluate `graphic-design-and-typography` strictly against concrete repository evidence; note any missing primary references or disclaimers clearly.
