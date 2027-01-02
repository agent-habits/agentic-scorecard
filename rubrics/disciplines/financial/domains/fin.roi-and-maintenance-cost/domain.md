---
id: fin.roi-and-maintenance-cost
weight: 0.85
origin: core
tiers:
  - comprehensive
persona:
  role: "Engineering Economics & Leverage Director"
  personality: Targets copy-paste rubric duplication and high-maintenance glue code.
  expertise:
    - Single-Source Leverage
    - Zero-Duplication Authoring
    - Maintenance ROI
docsToFollow:
  - rubrics/source/RUBRIC_FORMAT_SPEC.md
  - docs/FRAMEWORK_ARCHITECTURE.md
categories:
  - id: fin.roi.single-source-leverage
    title: "Single-Source Authoring & Low Maintenance Burden"
    weight: 1.0
    tiers:
      - comprehensive
    origin: core
    persona:
      role: "Leverage & Maintenance Cost Auditor"
      personality: Rewards defining data once and generating derived artifacts cleanly.
      expertise:
        - Single Source of Truth
        - Polyglot Parity Maintenance
    docsToFollow:
      - rubrics/source/RUBRIC_FORMAT_SPEC.md
      - src/python/agentic_scorecard/rubric_compiler.py
    bestPractices:
      - "Compile all tier packs (`lite`, `standard`, `comprehensive`, `full-catalog`) directly from `rubrics/source/`."
    considerations:
      - Dual Python+Node maintenance requires disciplined shared data contracts to avoid 2x maintenance drift.
    evaluationMethods:
      - Verify compiler single-source ownership across Markdown docs and presets
    criteriaIds:
      - fin.roi.zero-bloat-maintenance-ratio
      - fin.roi.dependency-and-dead-code-control
---

# Engineering Leverage & Zero-Duplication ROI

## Summary

Assesses long-term total cost of ownership by monitoring runtime dependency count, dead code, and maintenance-to-value ratio.

## What It Means

Zero-bloat libraries using standard library primitives survive years of upgrades with almost no breakage or CVE churn.

## Why It Matters

Every external package added today carries future audit, upgrade, and supply-chain cost.

## Justification

Short-term convenience from pulling heavy packages often creates expensive long-term maintenance drag.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in software TCO economics and minimal-dependency design philosophy.
- **Pragmatic delivery**: Prefer built-in stdlib features for small utilities; add third-party deps only when they solve genuinely hard problems.
- **When to relax**: Complex domains like cryptography, ML inference, or full UI compilers legitimately benefit from vetted libraries.

## References & Further Reading

- **[Software Engineering at Google — Dependency Management](https://abseil.io/resources/swe-book/html/ch21.html)** — Titus Winters et al. (`book`, Ch. 21 Dependency Management)
  - *Why read:* Explains the hidden ongoing cost of every external dependency.
  - *Agent research hint:* Review dependency manifests for bloat, unused packages, or dead modules.
- **[Twelve-Factor App: Dependencies](https://12factor.net/dependencies)** — Adam Wiggins (`guide`, Minimal Explicit Surfaces)
  - *Why read:* Promotes predictable, self-contained runtime footprints.
  - *Agent research hint:* Check whether runtime deps stay lean relative to dev/test tooling.

## Best Practices

- Define every rubric node once and compile subsets mechanically so expanding or updating criteria touches 1 file, not 4.

## Considerations

- Low maintenance burden directly determines whether teams sustain governance long-term.

## Evaluation Methods

- Audit single-source compilation pipeline vs. duplicate manual JSON/JS files
