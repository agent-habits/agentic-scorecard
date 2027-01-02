---
id: qual.drift.version-and-artifact-sync
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: true
minRequiredScore: 8.0
evidenceSource: internal-repo
probeId: "probe:drift-validation"
component: drift-and-static-analyzers
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Verifies 4-way version parity and mandatory preset/report freshness via validate-drift.mjs.
  comprehensive: Verifies 4-way version parity, Python/Node compiled preset parity against single-source Markdown docs, and plan-lock drift status.
persona:
  role: "Drift & Synchronization Auditor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Version Governance
    - Artifact Integrity
    - Single-Source Parity
docsToFollow:
  - AGENTS.md
  - tests/validate-drift.mjs
industryStandards:
  - GitOps Reproducibility
  - Semantic Versioning (SemVer 2.0)
  - Zero-Drift Generated Artifact Governance
slotAnchors:
  msp: Version is declared cleanly in package manifests.
  benchmark: Automated script checks 4-way version alignment and required self-score artifacts.
  aaa: Comprehensive validate-drift.mjs + release-tag verification checking version parity, single-source Markdown preset compilation parity, schemas, and report freshness.
  low: package.json says 1.0.0 while pyproject.toml, Python engine, and reports say 0.2.0.
  high: "npm run validate:drift checking 4-way version parity, schema validity, compiled preset parity, and report freshness."
---

# Version Synchronization & Build Artifact Drift Checks

## Summary

Verifies version numbers, compiled manifests, lockfiles, and generated artifacts remain automatically synchronized across the repository.

## What It Means

Good: bumping version updates Python/Node/UI manifests together and CI validates zero drift. Bad: `package.json` says `0.5.0`, UI footer says `0.3.0`, and plan locks fail silently.

## Why It Matters

Eliminates confusing bug reports, mismatched docs, and broken installs caused by stale derived files.

## Justification

Multi-language repos drift inevitably on every release unless an automated check compares all canonical sources.

## Perspectives & Trade-offs

- **Canonical origin**: Reflects DRY single-source-of-truth discipline and reproducible build verification.
- **Pragmatic delivery**: Add one lightweight drift check comparing manifests, compiled outputs, and lock hashes in CI.
- **When to relax**: Separate independently versioned packages inside a monorepo only need sync within their declared release group.

## References & Further Reading

- **[Semantic Versioning 2.0.0](https://semver.org/)** — Tom Preston-Werner (`standard`, Version Integrity)
  - *Why read:* Defines unambiguous version contracts across releases.
  - *Agent research hint:* Cross-check version strings in pyproject, package manifests, UI chrome, and locks.
- **[Reproducible Builds](https://reproducible-builds.org/docs/)** — Reproducible Builds Project (`guide`, Deterministic Outputs)
  - *Why read:* Explains why derived artifacts should always match declared sources.
  - *Agent research hint:* Run plan-lock and drift checks against compiled manifests.

## Best Practices

- Verify pyproject.toml, __init__.py, package.json, and version.mjs stay aligned and validate all preset and report artifacts.

## Considerations

- Adapted from reference repositories validate-drift.mjs pattern.

## Evaluation Methods

- Check tests/validate-drift.mjs and version alignment.

## Improvement Playbook

- Step 1: Unify version metadata reading in shared drift validators
- Step 2: Recompile tier presets in memory during CI and diff against committed JSON
- Step 3: Reject PRs with unsynced manifests or stale evaluation plan locks
