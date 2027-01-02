---
id: game.spatial.verticality-and-sightlines
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:domain-catalog-coverage"
component: extended-gameplay
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: Evaluates elevation layers, vertical connectivity, leading lines, and landmark visibility guiding player orientation without walls of text.
persona:
  role: "3D/2.5D Spatial Composition & Landmark Director"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Vertical Level Composition
    - "Sightlines & Weenies"
    - Spatial Affordance
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
  - examples/game-and-interactive-app/README.md
slotAnchors:
  msp: Players can identify the general direction of objectives using recognizable room landmarks.
  benchmark: Intentional sightlines preview upcoming challenges and vertical/layered structures remain readable.
  aaa: Signature vista framing, multi-elevation interconnectivity, and clear figure-ground sightlines verified across every encounter.
  low: Visually identical flat rooms with obstructed goals and confusing elevation transitions.
  high: Early objective previews, distinct spatial landmarks, and readable multi-layer navigation throughout.
---

# Multi-Elevation Verticality, Sightlines & Spatial Landmarks

## Summary

Evaluates multi-elevation verticality, sightlines & spatial landmarks within Level Pacing, Spatial Design & Anti-Bypass Integrity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Intentional sightlines preview upcoming challenges and vertical/layered structures remain readable. Weak posture looks like: Visually identical flat rooms with obstructed goals and confusing elevation transitions.

## Why It Matters

Meeting this bar strengthens level pacing, spatial design & anti-bypass integrity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because multi-elevation verticality, sightlines & spatial landmarks represents a distinct, verifiable capability inside Gameplay Mechanics, Balance & Spatial Design that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Architectural Wayfinding & Spatial Sightline Composition, Game Level Framing & Landmark Principles (Valve / Naughty Dog).
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Reveal goals and key landmarks through early sightlines before introducing obstacles between them.
- **When to relax**: Apply proportionally — 2D flat games may focus on foreground/background parallax, leading lines, and clear objective landmarks.

## References & Further Reading

- **[Game Programming Patterns](https://gameprogrammingpatterns.com/contents.html)** — Robert Nystrom (`book`, Game Loop, State & Data Locality)
  - *Why read:* Free classic covering maintainable game architecture patterns.
  - *Agent research hint:* Evaluate `game.spatial.verticality-and-sightlines` (internal-repo) against: Intentional sightlines preview upcoming challenges and vertical/layered structures remain readable.
- **[GDC Vault — Game Design Talks](https://www.gdcvault.com/)** — Informa / GDC (`guide`, Systems & Balance)
  - *Why read:* Primary industry archive for systems tuning, pacing, and level design lessons.
  - *Agent research hint:* Check whether gameplay parameters live in structured data files rather than scattered constants.

## Best Practices

- Reveal goals and key landmarks through early sightlines before introducing obstacles between them.
- Use elevation changes, bridges, or layered geometry cleanly without camera occlusion traps.

## Considerations

- 2D flat games may focus on foreground/background parallax, leading lines, and clear objective landmarks.

## Evaluation Methods

- Review layer/elevation schemas, camera/render affordances, and spatial telemetry metrics.

## Improvement Playbook

- Step 1: Add distinct landmark silhouettes or color cues per zone/sector
- Step 2: Preview locked doors, switches, or high-ground paths in opening sightlines
- Step 3: Audit multi-elevation visibility and camera framing across viewports
