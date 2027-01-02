---
id: game.spatial.topology-and-flow
weight: 1.0
origin: extended
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:domain-catalog-coverage"
component: extended-gameplay
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Checks whether levels provide meaningful branching, loops, or spatial flow metrics rather than single dead-end corridors.
  comprehensive: Audits cyclomatic graph metrics (junction ratio, loopback shortcuts, dead-end budget, and backtrack penalty) across level packs.
persona:
  role: "Spatial Topology & Graph-Flow Architect"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - "Graph Topology & Loop Design"
    - Backtrack Mitigation
    - Spatial Pacing Metrics
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
  - examples/game-and-interactive-app/README.md
slotAnchors:
  msp: Playable spaces connect cleanly without excessive empty corridors or unfair dead ends.
  benchmark: Maps intentionally combine branching choices, shortcuts, and bounded backtracking measured in validators.
  aaa: "Automated graph-topology telemetry verifies junction density, loopbacks, pacing beats, and optimal route variety across 100% of levels."
  low: Single-file hallways or sprawling unguided dead ends forcing repetitive empty backtracking.
  high: Graph-validated spaces featuring purposeful loops, flanking routes, and measured flow metrics per chapter.
---

# Quantitative Spatial Topology, Loops & Flow Graph Discipline

## Summary

Evaluates quantitative spatial topology, loops & flow graph discipline within Level Pacing, Spatial Design & Anti-Bypass Integrity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Maps intentionally combine branching choices, shortcuts, and bounded backtracking measured in validators. Weak posture looks like: Single-file hallways or sprawling unguided dead ends forcing repetitive empty backtracking.

## Why It Matters

Meeting this bar strengthens level pacing, spatial design & anti-bypass integrity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because quantitative spatial topology, loops & flow graph discipline represents a distinct, verifiable capability inside Gameplay Mechanics, Balance & Spatial Design that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Spatial Graph Theory & Cyclomatic Level Metrics, Metroidvania / Soulsborne Loopback Shortcut Design Patterns.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Measure dead-end ratios, branching factor, and loopback shortcuts per authored map or level.
- **When to relax**: Apply proportionally — Telemetry adapters can feed exact graph-topology metrics into this criterion automatically.

## References & Further Reading

- **[Game Programming Patterns](https://gameprogrammingpatterns.com/contents.html)** — Robert Nystrom (`book`, Game Loop, State & Data Locality)
  - *Why read:* Free classic covering maintainable game architecture patterns.
  - *Agent research hint:* Evaluate `game.spatial.topology-and-flow` (internal-repo) against: Maps intentionally combine branching choices, shortcuts, and bounded backtracking measured in validators.
- **[GDC Vault — Game Design Talks](https://www.gdcvault.com/)** — Informa / GDC (`guide`, Systems & Balance)
  - *Why read:* Primary industry archive for systems tuning, pacing, and level design lessons.
  - *Agent research hint:* Check whether gameplay parameters live in structured data files rather than scattered constants.

## Best Practices

- Measure dead-end ratios, branching factor, and loopback shortcuts per authored map or level.
- Replace tedious linear backtracking with rewarding unlockable return loops.

## Considerations

- Telemetry adapters can feed exact graph-topology metrics into this criterion automatically.

## Evaluation Methods

- Inspect spatial graph validators, level JSON manifests, and optional `telemetryAdapters` flow metrics.

## Improvement Playbook

- Step 1: Compute node degree, dead-end ratio, and cycle count inside your level validator
- Step 2: Add unlockable loopback shortcuts eliminating long post-objective backtracks
- Step 3: Export topology summaries via `telemetryAdapters` for longitudinal tracking
