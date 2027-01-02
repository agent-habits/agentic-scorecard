---
id: writ.craft.voice-charm-and-personality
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
  comprehensive: Evaluates whether prose, UI microcopy, and narrative dialogue convey a distinctive, authentic voice free of flat boilerplate or AI slop.
persona:
  role: "Voice, Editorial Charm & Creative Director"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - "Distinctive Brand & Narrative Voice"
    - Microcopy Craft
    - Anti-Sterility Editing
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
  - docs/VISION_AND_ORIGIN.md
slotAnchors:
  msp: Copy reads naturally and avoids stiff boilerplate across primary user-facing screens.
  benchmark: Consistent authorial voice documented in style guidance and reflected in UI/story strings.
  aaa: Memorable, unmistakable voice blending warmth, restraint, and precision across dialogue, lore, and interface microcopy.
  low: Generic robotic filler, buzzword-heavy hype copy, or tonal whiplash across sibling screens.
  high: Crisp, distinctive voice free of AI-slop clichés and anchored by living editorial examples.
---

# Authorial Voice, Wit, Charm & Artistic Personality

## Summary

Evaluates authorial voice, wit, charm & artistic personality within Prose Clarity, Voice Consistency & Diegetic Depth (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Consistent authorial voice documented in style guidance and reflected in UI/story strings. Weak posture looks like: Generic robotic filler, buzzword-heavy hype copy, or tonal whiplash across sibling screens.

## Why It Matters

Meeting this bar strengthens prose clarity, voice consistency & diegetic depth outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because authorial voice, wit, charm & artistic personality represents a distinct, verifiable capability inside Narrative Design, Technical Writing & Editorial Craft that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Plain-Language & Distinct Voice Guidelines (Mailchimp / GOV.UK Tone Principles), Anti-Slop Editorial Review Standards.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Ground flavor text, empty states, and tooltips in concise, memorable human cadence rather than generic templates.
- **When to relax**: Apply proportionally — Operational tools prioritize crisp clarity first while keeping error/empty states humane and grounded.

## References & Further Reading

- **[Google Developer Documentation Style Guide](https://developers.google.com/style)** — Google (`guide`, Clarity & Inclusive Language)
  - *Why read:* Concrete reference for crisp, readable prose and consistent terminology.
  - *Agent research hint:* Evaluate `writ.craft.voice-charm-and-personality` (internal-repo) against: Consistent authorial voice documented in style guidance and reflected in UI/story strings.
- **[W3C Internationalization Quick Tips](https://www.w3.org/International/quicktips/)** — W3C (`guide`, Localization Readiness)
  - *Why read:* Essential practices for keeping text adaptable across languages and encodings.
  - *Agent research hint:* Look for UTF-8 safety, externalized strings, and accessible typography.

## Best Practices

- Ground flavor text, empty states, and tooltips in concise, memorable human cadence rather than generic templates.
- Keep humor restrained and tone-consistent so charm enhances clarity without obscuring function.

## Considerations

- Operational tools prioritize crisp clarity first while keeping error/empty states humane and grounded.

## Evaluation Methods

- Inspect UI microcopy, story/lore files, and editorial style guides against anti-slop voice checks.

## Improvement Playbook

- Step 1: Add a short voice-and-tone reference with concrete 'sounds like / never sounds like' pairs
- Step 2: Rewrite flat empty states, errors, and onboarding lines with concise, grounded specificity
- Step 3: Audit user-facing prose to eliminate generic buzzwords and repetitive sentence rhythms
