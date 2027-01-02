---
id: art.pipe.asset-budget-and-optimization
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:art.pipe.asset-budget-and-optimization"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full asset budget, vector reuse & optimization with strict evidence verification."
persona:
  role: Technical Artist
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Technical Artist
    - Web Performance Budgets
docsToFollow:
  - docs/assets/README.md
slotAnchors:
  msp: Media assets are reasonably sized and free of obvious duplicates.
  benchmark: Canonical SVG/optimized PNG pipeline with zero duplicate tracked copies.
  aaa: Automated CI asset budget checks compress and verify every visual file.
  low: Bloated uncompressed binaries duplicated across multiple directories.
  high: Lightweight canonical SVGs and compact optimized screenshots.
---

# Asset Budget, Vector Reuse & Optimization

## Summary

Evaluates asset budget, vector reuse & optimization within Asset Optimization & Motion Accessibility (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Canonical SVG/optimized PNG pipeline with zero duplicate tracked copies. Weak posture looks like: Bloated uncompressed binaries duplicated across multiple directories.

## Why It Matters

Meeting this bar strengthens asset optimization & motion accessibility outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because asset budget, vector reuse & optimization represents a distinct, verifiable capability inside Artistic Direction, Visual Aesthetics & Sound Design that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Web Performance Budgets, Asset Pipeline Hygiene.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Canonical SVG/optimized PNG pipeline with zero duplicate tracked copies.
- **When to relax**: Apply proportionally — Verify concrete evidence for asset budget, vector reuse & optimization rather than aspirational prose.

## References & Further Reading

- **[WCAG 2.2 — Animation & Flashing](https://www.w3.org/WAI/WCAG22/quickref/)** — W3C WAI (`standard`, 2.3 Seizures & 2.3.3 Motion)
  - *Why read:* Critical safety bounds protecting users from vestibular and flashing hazards.
  - *Agent research hint:* Evaluate `art.pipe.asset-budget-and-optimization` (internal-repo) against: Canonical SVG/optimized PNG pipeline with zero duplicate tracked copies.
- **[web.dev: Image & Media Optimization](https://web.dev/learn/performance)** — Google web.dev (`guide`, Asset Delivery Budgets)
  - *Why read:* Practical compression and format guidance for fast visual delivery.
  - *Agent research hint:* Inspect media formats, bundle sizes, and source-vs-dist separation.

## Best Practices

- Canonical SVG/optimized PNG pipeline with zero duplicate tracked copies.

## Considerations

- Verify concrete evidence for asset budget, vector reuse & optimization rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Deduplicate repeated icons into one canonical asset folder
- Step 2: Prefer crisp scalable SVGs over oversized raster images
