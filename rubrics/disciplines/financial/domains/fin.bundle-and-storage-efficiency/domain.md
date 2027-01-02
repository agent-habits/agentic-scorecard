---
id: fin.bundle-and-storage-efficiency
weight: 0.95
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: "Storage & Serialization Efficiency Lead"
  personality: Allergic to git repository bloat and duplicate megabyte snapshots.
  expertise:
    - JSON Serialization Hygiene
    - Deduplicated History Ledgers
    - Static Bundle Compression
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - docs/RUBRIC_CORPUS_AND_TIER_AUDIT.md
categories:
  - id: fin.storage.payload-hygiene
    title: "Compact Serialization & History Deduplication"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: "Payload & Storage Auditor"
      personality: Checks byte budgets across presets, reports, and HTML dashboards.
      expertise:
        - Compact Payloads
        - Snapshot Deduplication
    docsToFollow:
      - docs/FRAMEWORK_ARCHITECTURE.md
      - src/python/agentic_scorecard/structural_linter.py
    bestPractices:
      - "Enforce per-directory byte-size limits in structural linters (`structural_linter.py`)."
    considerations:
      - Track both source module sizes and generated artifact sizes.
    evaluationMethods:
      - "Audit `reports/*` and `rubrics/presets/*` file byte sizes"
    criteriaIds:
      - fin.econ.artifact-and-bundle-footprint
      - fin.econ.binary-asset-and-cache-hygiene
---

# Artifact Serialization & Storage Footprint

## Summary

Evaluates build artifact sizes, binary asset hygiene, and workspace caching so repos stay fast to clone, download, and serve.

## What It Means

Shipped UI bundles stay compact, large transient scan DBs stay git-ignored, and images/assets are appropriately compressed.

## Why It Matters

Speeds up clones, CI caches, offline kit exports, and local page loads for every contributor.

## Justification

Unchecked binary commits and bloated JS bundles inflate repository history permanently.

## Perspectives & Trade-offs

- **Canonical origin**: Reflects Web Performance budgets and Git repository hygiene practices.
- **Pragmatic delivery**: Track gzip bundle budgets in CI and keep generated reports/caches inside ignored directories.
- **When to relax**: Media-heavy game or art repos should track asset budgets separately from code bundle limits.

## References & Further Reading

- **[web.dev: Performance Budgets](https://web.dev/articles/performance-budgets-101)** — Google web.dev (`guide`, Bundle & Asset Limits)
  - *Why read:* Explains setting concrete size ceilings so performance does not regress silently.
  - *Agent research hint:* Inspect portal bundle sizes, CDN usage, and `.gitignore` coverage.
- **[Git LFS & Binary Hygiene](https://docs.github.com/en/repositories/working-with-files/managing-large-files)** — GitHub Docs (`documentation`, Managing Large Files)
  - *Why read:* Outlines keeping git history lean when working with large assets.
  - *Agent research hint:* Look for oversized committed binaries, stale caches, or duplicated artifacts.

## Best Practices

- Deduplicate unchanged consecutive snapshots in history ledgers and keep individual reports compact.

## Considerations

- Compiled comprehensive packs (`60+` criteria) must stay cleanly bounded while avoiding git bloat.

## Evaluation Methods

- Measure sizes of `rubrics/`, `reports/`, and `docs/site/`
