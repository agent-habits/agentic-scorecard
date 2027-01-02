---
id: fin.econ.binary-asset-and-cache-hygiene
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:fin.econ.binary-asset-and-cache-hygiene"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full binary asset & ephemeral cache hygiene with strict evidence verification."
persona:
  role: "FinOps & Storage Engineer"
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - "FinOps & Storage Engineer"
    - Git Hygiene Best Practices
docsToFollow:
  - docs/PACKAGING_AND_DISTRIBUTION.md
  - .gitignore
slotAnchors:
  msp: Generated caches and large scan reports are git-ignored.
  benchmark: Zero committed generated archives or duplicate assets; on-demand ZIP export.
  aaa: Automated repository bloat gates block oversized binary commits in CI.
  low: Committed megabyte ZIP archives and duplicate SVGs bloat every git clone.
  high: Canonical single asset directory and git-ignored on-demand exports/reports.
---

# Binary Asset & Ephemeral Cache Hygiene

## Summary

Evaluates binary asset & ephemeral cache hygiene within Artifact Serialization & Storage Footprint (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Zero committed generated archives or duplicate assets; on-demand ZIP export. Weak posture looks like: Committed megabyte ZIP archives and duplicate SVGs bloat every git clone.

## Why It Matters

Meeting this bar strengthens artifact serialization & storage footprint outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because binary asset & ephemeral cache hygiene represents a distinct, verifiable capability inside Financial, Token & Computational Efficiency that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Git Hygiene Best Practices, FinOps Storage Governance.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Zero committed generated archives or duplicate assets; on-demand ZIP export.
- **When to relax**: Apply proportionally — Verify concrete evidence for binary asset & ephemeral cache hygiene rather than aspirational prose.

## References & Further Reading

- **[FinOps Framework Principles](https://www.finops.org/framework/principles/)** — FinOps Foundation (`guide`, Core Principles)
  - *Why read:* Establishes shared accountability and unit-cost thinking across engineering and operations.
  - *Agent research hint:* Evaluate `fin.econ.binary-asset-and-cache-hygiene` (internal-repo) against: Zero committed generated archives or duplicate assets; on-demand ZIP export.
- **[Twelve-Factor App — Dependencies & Build](https://12factor.net/dependencies)** — Adam Wiggins (`guide`, II. Dependencies & V. Build, Release, Run)
  - *Why read:* Explains explicit, minimal dependency boundaries that keep maintenance and CI costs predictable.
  - *Agent research hint:* Check dependency manifests and bundle sizes for bloat, unused packages, or redundant tooling.

## Best Practices

- Zero committed generated archives or duplicate assets; on-demand ZIP export.

## Considerations

- Verify concrete evidence for binary asset & ephemeral cache hygiene rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Route runtime outputs and ZIPs to git-ignored directories
- Step 2: Deduplicate brand assets behind a single canonical path
