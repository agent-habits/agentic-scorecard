---
id: devtool.diag.actionable-errors-and-debug-traces
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:devtool.diag.actionable-errors-and-debug-traces"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full actionable error messages & exit codes with strict evidence verification."
persona:
  role: CLI UX Specialist
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - CLI UX Specialist
    - CLI Guidelines (clig.dev)
docsToFollow:
  - docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md
slotAnchors:
  msp: Failures return non-zero exit codes with readable stderr text.
  benchmark: Diagnostics identify the offending file, rule, and concrete next step.
  aaa: Structured JSON diagnostic mode integrates cleanly with IDEs and CI.
  low: Cryptic stack traces with exit code 0 mask failed checks.
  high: Clean non-zero exit codes plus structured JSON diagnostics for every linter.
---

# Actionable Error Messages & Exit Codes

## Summary

Evaluates actionable error messages & exit codes within Diagnostics, Errors & Deprecation Lifecycle (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Diagnostics identify the offending file, rule, and concrete next step. Weak posture looks like: Cryptic stack traces with exit code 0 mask failed checks.

## Why It Matters

Meeting this bar strengthens diagnostics, errors & deprecation lifecycle outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because actionable error messages & exit codes represents a distinct, verifiable capability inside Developer Tools, CLIs, SDKs & Plugin Platforms that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in CLI Guidelines (clig.dev), Developer Experience.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Diagnostics identify the offending file, rule, and concrete next step.
- **When to relax**: Apply proportionally — Verify concrete evidence for actionable error messages & exit codes rather than aspirational prose.

## References & Further Reading

- **[Command Line Interface Guidelines](https://clig.dev/)** — clig.dev (`guide`, UX & Diagnostics for CLIs)
  - *Why read:* Widely adopted handbook for humane, scriptable developer CLIs.
  - *Agent research hint:* Evaluate `devtool.diag.actionable-errors-and-debug-traces` (internal-repo) against: Diagnostics identify the offending file, rule, and concrete next step.
- **[Semantic Versioning 2.0.0](https://semver.org/)** — Tom Preston-Werner (`standard`, API Compatibility Contracts)
  - *Why read:* Defines clear expectations for major/minor/patch upgrades.
  - *Agent research hint:* Verify version contracts, changelogs, and deprecation notices.

## Best Practices

- Diagnostics identify the offending file, rule, and concrete next step.

## Considerations

- Verify concrete evidence for actionable error messages & exit codes rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Emit exact file paths and rule IDs in every violation
- Step 2: Ensure --check flags return non-zero exit code on failure
