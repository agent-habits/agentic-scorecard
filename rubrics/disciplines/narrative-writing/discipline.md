---
id: narrative-writing
weight: 1.0
scope: extended
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Editor-in-Chief & Principal Narrative Architect"
  personality: Precise, evocative, intolerant of bloated jargon, clichés, or ambiguous prose.
  expertise:
    - Economical Prose
    - Diegetic Worldbuilding
    - Editorial Style Guides
    - Structural Pacing
    - Semantic Typography
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
  - docs/VISION_AND_ORIGIN.md
domainIds:
  - writ.clarity-and-narrative
  - writ.editorial-and-typographic-rigor
  - writ.accessibility-and-localization
---

# Narrative Design, Technical Writing & Editorial Craft

## Summary

Evaluates voice clarity, structural editing, typographic rigor, and localization/accessibility readiness across narrative and editorial repositories.

## What It Means

Strong editorial repos separate prose cleanly from tooling, keep style/glossary guides handy, and support accessible reading and translation workflows.

## Why It Matters

Clear prose and clean editorial pipelines keep readers engaged while eliminating preventable typos, broken links, and translation bottlenecks.

## Justification

Code linters miss narrative coherence, terminology consistency, and inclusive reading ergonomics.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in Plain Language guidelines, W3C internationalization/typography standards, and Diátaxis writing clarity.
- **Pragmatic delivery**: Maintain a short style guide, check links/spelling automatically, and keep external strings cleanly structured for localization.
- **When to relax**: Creative fiction deliberately breaks rigid technical-writing rules for rhythm, voice, and characterization.

## References & Further Reading

- **[Google Developer Documentation Style Guide](https://developers.google.com/style)** — Google (`guide`, Clarity & Inclusive Language)
  - *Why read:* Concrete reference for crisp, readable prose and consistent terminology.
  - *Agent research hint:* Check for style guides, link integrity, and readable structure.
- **[W3C Internationalization Quick Tips](https://www.w3.org/International/quicktips/)** — W3C (`guide`, Localization Readiness)
  - *Why read:* Essential practices for keeping text adaptable across languages and encodings.
  - *Agent research hint:* Look for UTF-8 safety, externalized strings, and accessible typography.

## Best Practices

- Maintain an unmistakable, concise voice.
- Ground abstract concepts in concrete worked examples.
- Eliminate boilerplate placeholders.

## Considerations

- Applies to literary/narrative repositories, game lore, rulebooks, and technical documentation suites.

## Evaluation Methods

- Editorial clarity, terminology consistency, and example density audit

## Improvement Playbook

- Step 1: Extract world entities, timelines & quest specs into schema-validated YAML/JSON
- Step 2: Enforce terminology & broken-link checks in CI
- Step 3: Replace placeholder flavor text with grounded diegetic artifacts

## Action Item Templates

- [P1] Add cross-reference & terminology validation script for narrative specs
- [P2] Ground abstract docs with concrete worked examples

## Agent Instructions

Inspect docs, lore, and YAML/JSON quest definitions; flag inconsistent terms or broken references with exact file citations.
