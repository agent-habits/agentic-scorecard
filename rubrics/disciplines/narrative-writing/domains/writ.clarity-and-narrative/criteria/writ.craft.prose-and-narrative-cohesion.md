---
id: writ.craft.prose-and-narrative-cohesion
weight: 1.0
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:domain-catalog-coverage"
component: extended-writing
tierEvaluation:
  lite: Verifies clean placeholder-free prose across primary repository docs.
  standard: Verifies cohesive voice, active headings, worked examples, and zero broken relative Markdown links.
  comprehensive: Audits full narrative pacing, cliché elimination, consistent canonical glossary usage, and publication-grade clarity.
persona:
  role: "Principal Editorial & Narrative Critic"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Editorial Standards
    - Diegetic Storytelling
    - Typographic Hierarchy
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
  - docs/VISION_AND_ORIGIN.md
slotAnchors:
  msp: Writing is grammatically correct, complete, and free of lorem ipsum placeholders.
  benchmark: Cohesive voice, well-structured headings, callouts, and concrete examples throughout.
  aaa: Publication-grade editorial precision, evocative voice, unbroken semantic cross-linking, and zero ambiguity.
  low: "Fragmented drafts with inconsistent terminology and raw `[TODO]` placeholders."
  high: Chronological print-ready rulebooks and architectural dossiers with worked examples.
---

# Editorial Clarity, Voice Consistency & Narrative Cohesion

## Summary

Evaluates editorial clarity, voice consistency & narrative cohesion within Prose Clarity, Voice Consistency & Diegetic Depth (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Cohesive voice, well-structured headings, callouts, and concrete examples throughout. Weak posture looks like: Fragmented drafts with inconsistent terminology and raw `[TODO]` placeholders.

## Why It Matters

Meeting this bar strengthens prose clarity, voice consistency & diegetic depth outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because editorial clarity, voice consistency & narrative cohesion represents a distinct, verifiable capability inside Narrative Design, Technical Writing & Editorial Craft that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in William Zinsser On Writing Well, Plain Language Guidelines (plainlanguage.gov).
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Ensure zero placeholder text, consistent semantic terminology, and high signal-to-noise prose.
- **When to relax**: Apply proportionally — Selectable for writing, documentation, tabletop rulebooks, and story worlds.

## References & Further Reading

- **[Google Developer Documentation Style Guide](https://developers.google.com/style)** — Google (`guide`, Clarity & Inclusive Language)
  - *Why read:* Concrete reference for crisp, readable prose and consistent terminology.
  - *Agent research hint:* Evaluate `writ.craft.prose-and-narrative-cohesion` (internal-repo) against: Cohesive voice, well-structured headings, callouts, and concrete examples throughout.
- **[W3C Internationalization Quick Tips](https://www.w3.org/International/quicktips/)** — W3C (`guide`, Localization Readiness)
  - *Why read:* Essential practices for keeping text adaptable across languages and encodings.
  - *Agent research hint:* Look for UTF-8 safety, externalized strings, and accessible typography.

## Best Practices

- Ensure zero placeholder text, consistent semantic terminology, and high signal-to-noise prose.

## Considerations

- Selectable for writing, documentation, tabletop rulebooks, and story worlds.

## Evaluation Methods

- Audit markdown corpus for structural completeness and terminology consistency.

## Improvement Playbook

- Step 1: Strip filler phrases and generic placeholder copy across prose and specs
- Step 2: Anchor abstract theses directly to worked code or rulebook examples
- Step 3: Maintain unified narrative voice and active verbs throughout docs
