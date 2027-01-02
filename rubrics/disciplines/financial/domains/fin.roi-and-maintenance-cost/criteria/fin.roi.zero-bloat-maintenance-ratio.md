---
id: fin.roi.zero-bloat-maintenance-ratio
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:fin-maintenance-roi"
component: rubric-compiler
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Verifies single-source Markdown rubric docs drive Python and Node compilers without duplicated criterion prose across `.mjs`, `.py`, and `.json` files."
persona:
  role: Maintenance ROI Assessor
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Single-Source Data Architecture
    - Dry Automation
docsToFollow:
  - rubrics/source/RUBRIC_FORMAT_SPEC.md
  - src/python/agentic_scorecard/rubric_compiler.py
  - src/node/core/rubric-compiler.mjs
slotAnchors:
  msp: Criteria are kept in structured data files rather than hardcoded across business logic.
  benchmark: Single-source Markdown docs compile all presets across tiers automatically.
  aaa: "100% single-source declarative definitions driving both rubrics AND data-driven probe assertions with zero dual-implementation drift."
  low: Manually editing the same criterion description across 3 preset JSONs, 2 JS builders, and 1 Python engine.
  high: "Editing one `.md` file under `rubrics/source/disciplines/` and regenerating all presets + locking plans deterministically."
---

# Single-Source Definition ROI & Polyglot Sync Leverage

## Summary

Evaluates single-source definition roi & polyglot sync leverage within Engineering Leverage & Zero-Duplication ROI (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Single-source Markdown docs compile all presets across tiers automatically. Weak posture looks like: Manually editing the same criterion description across 3 preset JSONs, 2 JS builders, and 1 Python engine.

## Why It Matters

Meeting this bar strengthens engineering leverage & zero-duplication roi outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because single-source definition roi & polyglot sync leverage represents a distinct, verifiable capability inside Financial, Token & Computational Efficiency that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in DRY (Don't Repeat Yourself) Canonical Authoring, Single Source of Truth (SSOT).
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Define rubric definitions once in Markdown and verify zero hand-edited copies in presets or builder modules.
- **When to relax**: Apply proportionally — Honest accounting notes where dual Python/Node probes still share manual parity maintenance.

## References & Further Reading

- **[FinOps Framework Principles](https://www.finops.org/framework/principles/)** — FinOps Foundation (`guide`, Core Principles)
  - *Why read:* Establishes shared accountability and unit-cost thinking across engineering and operations.
  - *Agent research hint:* Evaluate `fin.roi.zero-bloat-maintenance-ratio` (internal-repo) against: Single-source Markdown docs compile all presets across tiers automatically.
- **[Twelve-Factor App — Dependencies & Build](https://12factor.net/dependencies)** — Adam Wiggins (`guide`, II. Dependencies & V. Build, Release, Run)
  - *Why read:* Explains explicit, minimal dependency boundaries that keep maintenance and CI costs predictable.
  - *Agent research hint:* Check dependency manifests and bundle sizes for bloat, unused packages, or redundant tooling.

## Best Practices

- Define rubric definitions once in Markdown and verify zero hand-edited copies in presets or builder modules.

## Considerations

- Honest accounting notes where dual Python/Node probes still share manual parity maintenance.

## Evaluation Methods

- Inspect `rubric_compiler.py`, `rubric-compiler.mjs`, and `generate-presets.mjs` delegation.

## Improvement Playbook

- Step 1: Eliminate hand-maintained duplicate JSON rubric definitions
- Step 2: Compile tier subsets deterministically from one authoritative Markdown source
- Step 3: Assert compiler output parity on every PR validate check
