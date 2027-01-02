---
id: art.depth-and-acoustic-craft
weight: 0.9
origin: extended
tiers:
  - standard
  - comprehensive
persona:
  role: "Technical Art & Audio Director"
  personality: Demands atmospheric depth and pleasant ear-fatigue-free soundscapes.
  expertise:
    - "Shader & Lighting Depth"
    - Procedural Web Audio
    - Acoustic Mixing
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: art.craft.lighting-and-sound
    title: "Atmospheric Depth & Acoustic Polish"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: extended
    persona:
      role: "Shader & Soundscape Assessor"
      personality: Scrutinizes visual surface depth and acoustic ergonomics.
      expertise:
        - "Surface Shaders & Depth Cues"
        - Procedural Audio Hygiene
    docsToFollow:
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
    bestPractices:
      - Use subtle tonal elevation, particle restraint, and pitch-jittered audio with global mute toggles.
    considerations:
      - Applicable across interactive UIs, games, and audio-enabled apps.
    evaluationMethods:
      - Inspect visual styling elevation and procedural audio safeguards
    criteriaIds:
      - art.depth.lighting-and-shader-craft
      - art.audio.procedural-soundscape-hygiene
---

# Lighting, Surface Depth & Procedural Audio

## Summary

Governs lighting, surface depth & procedural audio under Artistic Direction, Visual Aesthetics & Sound Design so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong lighting, surface depth & procedural audio means teams layer subtle shadows/gradients/depth cues and randomize procedural audio pitch cleanly to prevent listener fatigue. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent lighting, surface depth & procedural audio reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about artistic audiovisual quality.

## Justification

Included under Artistic Direction, Visual Aesthetics & Sound Design because lighting, surface depth & procedural audio catches failure modes that generic code metrics miss, viewed through the lens of Technical Art & Audio Director.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in WCAG 2.2 motion/contrast guidance, ITU-R BS.1770 loudness standards, and modern asset-pipeline engineering.
- **Pragmatic delivery**: Start with the highest-signal baseline: Layer subtle shadows/gradients/depth cues and randomize procedural audio pitch cleanly to prevent listener fatigue.
- **When to relax**: Adapt proportionality carefully — Separates static flat mocks from rich tactile artistry.

## References & Further Reading

- **[WCAG 2.2 — Animation & Flashing](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.3 Seizures & 2.3.3 Motion)
  - *Why read:* Critical safety bounds protecting users from vestibular and flashing hazards.
  - *Agent research hint:* Check for reduced-motion support, contrast tokens, and asset optimization.
- **[web.dev: Image & Media Optimization](https://web.dev/learn/performance)** — Google web.dev (`guide`, Asset Delivery Budgets)
  - *Why read:* Practical compression and format guidance for fast visual delivery.
  - *Agent research hint:* Inspect media formats, bundle sizes, and source-vs-dist separation.

## Best Practices

- Layer subtle shadows/gradients/depth cues and randomize procedural audio pitch cleanly to prevent listener fatigue.

## Considerations

- Separates static flat mocks from rich tactile artistry.

## Evaluation Methods

- Inspect CSS depth layers, canvas/shader code, and Web Audio synthesis modules
