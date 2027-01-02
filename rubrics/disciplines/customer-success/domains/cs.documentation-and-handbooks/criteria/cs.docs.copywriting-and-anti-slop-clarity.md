---
id: cs.docs.copywriting-and-anti-slop-clarity
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:cs.docs.copywriting-and-anti-slop-clarity"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Verifies public prose avoids banned AI-slop vocabulary, feature-list taglines, and vague authority claims.
  comprehensive: Audits all 6 copywriting clarity checks including concise hero thesis, plain-language mechanism verbs, and codified editorial rules.
persona:
  role: "Technical Editor & Plain-Language Lead"
  personality: Direct, allergic to promotional filler, and insistent on clear mechanisms over buzzwords.
  expertise:
    - Plain-Language Technical Writing
    - Anti-Slop Editorial Review
    - Developer Landing Pages
docsToFollow:
  - .agents/rules/copywriting-and-anti-slop.md
  - docs/BRAND_IDENTITY.md
industryStandards:
  - Wikipedia Signs of AI Writing (WikiProject AI Cleanup)
  - "Plain Language Guidelines (Strunk & White / GOV.UK)"
  - Google Developer Documentation Style Guide
slotAnchors:
  msp: Public docs explain what the tool does without broken prose or severe jargon overload.
  benchmark: Zero banned AI-slop terms, concise hero thesis (<= 42 words), active mechanism verbs, and a codified anti-slop rule file.
  aaa: Full editorial two-layer validation loop with zero slop hits, varied sentence cadence, and human-reviewed landing prose.
  low: Copy reads like generic LLM hype packed with buzzwords, vague authority claims, and long comma-stacked feature lists.
  high: "Verified 6/6 copywriting clarity checks with crisp plain-language explanations and codified `.agents/rules/copywriting-and-anti-slop.md`."
---

# Technical Copywriting, Plain Language & Anti-Slop Clarity

## Summary

Evaluates whether user-facing docs, UI labels, and findings use crisp, honest plain English instead of vague buzzwords, hype, or robotic filler.

## What It Means

Good: 'Saves policy changes locally without editing your git repo.' Bad: 'Leverages next-gen holistic paradigm synergy to empower transformative governance.'

## Why It Matters

Plain language helps humans make faster, safer decisions and keeps documentation scannable under pressure.

## Justification

LLM-generated slop hides missing substance behind inflated adjectives and causes readers to tune out critical warnings.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in the Plain Language Act guidelines, Google Developer Style Guide, and Orwell's clarity principles.
- **Pragmatic delivery**: Prefer short active verbs, concrete numbers, and honest caveats; cut marketing fluff inside operational screens.
- **When to relax**: Public landing pages may adopt warmer voice while keeping every claim factual and verifiable.

## References & Further Reading

- **[Google Developer Documentation Style Guide](https://developers.google.com/style/tone)** — Google (`guide`, Tone & Voice)
  - *Why read:* Clear rules for direct, respectful, buzzword-free technical copy.
  - *Agent research hint:* Audit UI labels, README, and finding templates for vague hype or jargon.
- **[PlainLanguage.gov Guidelines](https://www.plainlanguage.gov/guidelines/)** — US GSA (`guide`, Write for Your Audience)
  - *Why read:* Practical editing techniques that shorten sentences and sharpen meaning.
  - *Agent research hint:* Check whether complex governance terms include plain-English summaries.

## Best Practices

- Explain how the tool works in plain English before naming internal taxonomy or tiers.
- Ban generic AI-slop lexicon, dangling participial tails, and comma-stacked feature-list taglines.

## Considerations

- Ground copywriting reviews in Wikipedia's Signs of AI writing, plain-language guidelines (Strunk & White / GOV.UK), and the Google Developer Documentation Style Guide.

## Evaluation Methods

- Deterministic `audit_copywriting_clarity` scan over visible public prose plus presence check for `.agents/rules/copywriting-and-anti-slop.md`.

## Improvement Playbook

- Step 1: Add `.agents/rules/copywriting-and-anti-slop.md` banning AI-slop words and rhetorical formulas
- Step 2: Run `audit_copywriting_clarity()` against `docs/site/index.html` and rewrite flagged taglines or buzzwords
- Step 3: Explain the concrete mechanism (inputs -> checks -> outputs) in plain active voice before naming tiers
