---
id: devtool.docs.runnable-examples-and-changelog
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:devtool.docs.runnable-examples-and-changelog"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full runnable starter recipes & migration guides with strict evidence verification."
persona:
  role: Developer Experience Architect
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Developer Experience Architect
    - Diataxis Framework
docsToFollow:
  - examples/README.md
  - docs/wiki/05-Version-Schemas-and-Migration-Guide.md
slotAnchors:
  msp: Starter example demonstrates core invocation clearly.
  benchmark: Multiple runnable recipes plus schema version migration guide exist.
  aaa: CI executes every documented recipe automatically across platforms.
  low: Outdated copy-paste examples fail on current CLI or API versions.
  high: Tested starter examples for minimal, full, and custom extension workflows.
---

# Runnable Starter Recipes & Migration Guides

## Summary

Evaluates runnable starter recipes & migration guides within Diátaxis Documentation & 60-Second Onboarding (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Multiple runnable recipes plus schema version migration guide exist. Weak posture looks like: Outdated copy-paste examples fail on current CLI or API versions.

## Why It Matters

Meeting this bar strengthens diátaxis documentation & 60-second onboarding outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because runnable starter recipes & migration guides represents a distinct, verifiable capability inside Developer Tools, CLIs, SDKs & Plugin Platforms that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Diataxis Framework, API Ergonomics.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Multiple runnable recipes plus schema version migration guide exist.
- **When to relax**: Apply proportionally — Verify concrete evidence for runnable starter recipes & migration guides rather than aspirational prose.

## References & Further Reading

- **[Command Line Interface Guidelines](https://clig.dev/)** — clig.dev (`guide`, UX & Diagnostics for CLIs)
  - *Why read:* Widely adopted handbook for humane, scriptable developer CLIs.
  - *Agent research hint:* Evaluate `devtool.docs.runnable-examples-and-changelog` (internal-repo) against: Multiple runnable recipes plus schema version migration guide exist.
- **[Semantic Versioning 2.0.0](https://semver.org/)** — Tom Preston-Werner (`standard`, API Compatibility Contracts)
  - *Why read:* Defines clear expectations for major/minor/patch upgrades.
  - *Agent research hint:* Verify version contracts, changelogs, and deprecation notices.

## Best Practices

- Multiple runnable recipes plus schema version migration guide exist.

## Considerations

- Verify concrete evidence for runnable starter recipes & migration guides rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Keep runnable starter examples under examples/
- Step 2: Validate example configs against schemas in tests
