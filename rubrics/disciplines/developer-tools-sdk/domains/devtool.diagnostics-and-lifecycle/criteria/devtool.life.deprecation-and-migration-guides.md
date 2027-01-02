---
id: devtool.life.deprecation-and-migration-guides
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:devtool.life.deprecation-and-migration-guides"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full schema deprecation & migration guides with strict evidence verification."
persona:
  role: API Lifecycle Architect
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - API Lifecycle Architect
    - Semantic Versioning
docsToFollow:
  - docs/wiki/05-Version-Schemas-and-Migration-Guide.md
slotAnchors:
  msp: Breaking format changes are documented for users.
  benchmark: Versioned schemas include automated migration helpers and compatibility notes.
  aaa: Deprecation warnings include sunset versions and automated codemods.
  low: Silent breaking renames strand downstream configs without warning.
  high: Documented migration guide plus cross-version overlap comparison support.
---

# Schema Deprecation & Migration Guides

## Summary

Evaluates schema deprecation & migration guides within Diagnostics, Errors & Deprecation Lifecycle (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Versioned schemas include automated migration helpers and compatibility notes. Weak posture looks like: Silent breaking renames strand downstream configs without warning.

## Why It Matters

Meeting this bar strengthens diagnostics, errors & deprecation lifecycle outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because schema deprecation & migration guides represents a distinct, verifiable capability inside Developer Tools, CLIs, SDKs & Plugin Platforms that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Semantic Versioning, API Evolution Best Practices.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Versioned schemas include automated migration helpers and compatibility notes.
- **When to relax**: Apply proportionally — Verify concrete evidence for schema deprecation & migration guides rather than aspirational prose.

## References & Further Reading

- **[Command Line Interface Guidelines](https://clig.dev/)** — clig.dev (`guide`, UX & Diagnostics for CLIs)
  - *Why read:* Widely adopted handbook for humane, scriptable developer CLIs.
  - *Agent research hint:* Evaluate `devtool.life.deprecation-and-migration-guides` (internal-repo) against: Versioned schemas include automated migration helpers and compatibility notes.
- **[Semantic Versioning 2.0.0](https://semver.org/)** — Tom Preston-Werner (`standard`, API Compatibility Contracts)
  - *Why read:* Defines clear expectations for major/minor/patch upgrades.
  - *Agent research hint:* Verify version contracts, changelogs, and deprecation notices.

## Best Practices

- Versioned schemas include automated migration helpers and compatibility notes.

## Considerations

- Verify concrete evidence for schema deprecation & migration guides rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Version configs and rubrics explicitly
- Step 2: Document schema upgrades in docs/wiki/05-Version-Schemas-and-Migration-Guide.md
