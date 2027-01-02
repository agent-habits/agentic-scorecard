---
id: devtool.docs.diataxis-quickstart-and-recipes
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.5
evidenceSource: internal-repo
probeId: "probe:industry.devtool.docs"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits README quickstart clarity, runnable `examples/`, and troubleshooting/reference separation."
persona:
  role: Developer Docs Judge
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Diátaxis Framework
    - Example Verification
docsToFollow:
  - README.md
  - examples/
slotAnchors:
  msp: README explains installation and one basic command clearly.
  benchmark: "Clear README quickstart paired with dedicated `docs/` and runnable `examples/`."
  aaa: Complete Diátaxis separation, CI-executed example fixtures, and rich interactive docs/site/reference docs.
  low: Single outdated README paragraph with broken flags.
  high: "60-second Quickstart + runnable `examples/` + static reference src/portal + troubleshooting wiki."
---

# Diátaxis Structure & Runnable Cookbook Examples

## Summary

Evaluates diátaxis structure & runnable cookbook examples within Diátaxis Documentation & 60-Second Onboarding (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Clear README quickstart paired with dedicated `docs/` and runnable `examples/`. Weak posture looks like: Single outdated README paragraph with broken flags.

## Why It Matters

Meeting this bar strengthens diátaxis documentation & 60-second onboarding outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because diátaxis structure & runnable cookbook examples represents a distinct, verifiable capability inside Developer Tools, CLIs, SDKs & Plugin Platforms that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Diátaxis Documentation Framework (Quadrants: Tutorial, How-To, Reference, Explanation), Evidence-Based Engineering Governance.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Test every quickstart snippet in CI and group docs cleanly into Tutorials, How-To, Reference, and Architecture.
- **When to relax**: Apply proportionally — Applies to tools, SDKs, and CLIs of any language.

## References & Further Reading

- **[Command Line Interface Guidelines](https://clig.dev/)** — clig.dev (`guide`, UX & Diagnostics for CLIs)
  - *Why read:* Widely adopted handbook for humane, scriptable developer CLIs.
  - *Agent research hint:* Evaluate `devtool.docs.diataxis-quickstart-and-recipes` (internal-repo) against: Clear README quickstart paired with dedicated `docs/` and runnable `examples/`.
- **[Semantic Versioning 2.0.0](https://semver.org/)** — Tom Preston-Werner (`standard`, API Compatibility Contracts)
  - *Why read:* Defines clear expectations for major/minor/patch upgrades.
  - *Agent research hint:* Verify version contracts, changelogs, and deprecation notices.

## Best Practices

- Test every quickstart snippet in CI and group docs cleanly into Tutorials, How-To, Reference, and Architecture.

## Considerations

- Applies to tools, SDKs, and CLIs of any language.

## Evaluation Methods

- Check `README.md`, `examples/`, and `docs/` organization

## Improvement Playbook

- 1) Add 60-second Quickstart at top of `README.md`
- 2) Add runnable fixture examples under `examples/`
- 3) Link dedicated Reference & Troubleshooting pages

## Action Item Templates

- Add verified runnable quickstart & troubleshooting recipe to `README.md` and `examples/`

## Agent Instructions

Identify missing quickstart or reference gaps and draft exact Diátaxis improvements.
