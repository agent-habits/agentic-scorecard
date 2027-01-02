---
id: devtool.cli.ergonomics-help-and-exit-codes
weight: 1.1
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 7.0
evidenceSource: internal-repo
probeId: "probe:industry.devtool.cli"
tierEvaluation:
  lite: "Verifies CLI entrypoint (`bin/` / `cli.py`), `--help`/`--version`, and README usage examples."
  standard: Verifies structured JSON output mode, explicit exit codes, and CLI tests.
  comprehensive: "Audits cross-platform POSIX/PowerShell compatibility, `--check` fail gates, and zero-interactive automation support."
persona:
  role: CLI Ergonomics Judge
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - clig.dev
    - Automation DX
docsToFollow:
  - README.md
slotAnchors:
  msp: CLI runs cleanly from README instructions with basic usage help.
  benchmark: "Consistent flags, `--version`, structured output, and automated CLI smoke tests."
  aaa: "Complete `clig.dev` compliance with JSON output, actionable error recovery hints, cross-OS scripts, and full CLI test matrix."
  low: "Cryptic tracebacks with exit code 0 on failure and no `--help` output."
  high: "Full argparse/commander CLI + `--check` exit codes + JSON output + `ps1`/`sh` cross-OS wrappers."
---

# CLI Ergonomics, Actionable Errors & Machine Output

## Summary

Evaluates cli ergonomics, actionable errors & machine output within CLI Craft, SemVer & Developer Documentation (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Consistent flags, `--version`, structured output, and automated CLI smoke tests. Weak posture looks like: Cryptic tracebacks with exit code 0 on failure and no `--help` output.

## Why It Matters

Meeting this bar strengthens cli craft, semver & developer documentation outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because cli ergonomics, actionable errors & machine output represents a distinct, verifiable capability inside Developer Tools, CLIs, SDKs & Plugin Platforms that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Command Line Interface Guidelines (clig.dev), POSIX Stdout/Stderr Discipline.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Support `--json`, `--check`, and `--version`, never prompt unexpectedly on non-TTY pipes.
- **When to relax**: Apply proportionally — Essential for CI pipelines and AI agents invoking tools directly.

## References & Further Reading

- **[Command Line Interface Guidelines](https://clig.dev/)** — clig.dev (`guide`, UX & Diagnostics for CLIs)
  - *Why read:* Widely adopted handbook for humane, scriptable developer CLIs.
  - *Agent research hint:* Evaluate `devtool.cli.ergonomics-help-and-exit-codes` (internal-repo) against: Consistent flags, `--version`, structured output, and automated CLI smoke tests.
- **[Semantic Versioning 2.0.0](https://semver.org/)** — Tom Preston-Werner (`standard`, API Compatibility Contracts)
  - *Why read:* Defines clear expectations for major/minor/patch upgrades.
  - *Agent research hint:* Verify version contracts, changelogs, and deprecation notices.

## Best Practices

- Support `--json`, `--check`, and `--version`, never prompt unexpectedly on non-TTY pipes.

## Considerations

- Essential for CI pipelines and AI agents invoking tools directly.

## Evaluation Methods

- Inspect CLI parser, exit codes, and integration tests

## Improvement Playbook

- 1) Support explicit exit codes (`0` pass, non-zero fail)
- 2) Emit clean JSON on `--json` or stdout
- 3) Write subprocess CLI tests covering valid and invalid flags

## Action Item Templates

- Add CLI `--help`, `--version`, and invalid-argument exit-code test cases

## Agent Instructions

Verify every flag has help text, clean defaults, and actionable error messages when inputs are missing.
