---
id: ux.dx.cli-workflow-ergonomics
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:cli-ergonomics"
component: cli-and-action
tierEvaluation:
  lite: Verifies primary Python and companion Node CLI entrypoints work in 1 command.
  standard: "Verifies 1-command CLIs, programmatic APIs, root `action.yml`, and persona prompt hydration (`--prompt` / `--adversarial-prompt`)."
  comprehensive: "Evaluates CLI completeness (`--compile-rubrics`, `--lock-plan`, `--audit-plan`, `--sre-report`, `--llm-live`, `--plugin-score`) plus CI `action.yml` PR-comment automation readiness."
persona:
  role: "DX & CLI Architect"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - CLI UX
    - Subagent Prompt Engineering
    - GitHub Actions DX
docsToFollow:
  - README.md
  - src/python/agentic_scorecard/cli.py
  - src/node/bin/agentic-scorecard.mjs
  - action.yml
industryStandards:
  - "Command Line Interface Guidelines (`clig.dev`)"
  - POSIX Exit Code Conventions
  - 60-Second Time-to-First-Value DX
slotAnchors:
  msp: Basic script exists to run scoring via CLI.
  benchmark: Full-featured local CLI supports target path, profiles, compile/lock commands, and CI check mode.
  aaa: Synchronized Python + Node CLIs + programmatic APIs + GitHub Composite Action posting interactive PR delta tables automatically.
  low: Manual multi-step script requiring edited source code to change target repo paths.
  high: "`python -m agentic_scorecard --self` and `python -m agentic_scorecard --plugin-score ../my-repo` working out-of-the-box."
---

# 1-Command CLI Runner, Action Integration & Inherited Prompt Exporter

## Summary

Evaluates whether CLI flags, grouped help text, defaults, exit codes, and machine-readable output formats are intuitive without reading source code.

## What It Means

Good: `scorecard --help` groups flags logically, prints copy-paste examples, supports `--format yaml|json|csv`, and exits non-zero only on real gate failures. Bad: flat 50-flag dump with cryptic errors.

## Why It Matters

The CLI is the primary daily interface for both humans and coding agents; clear ergonomics speed adoption and prevent misuse.

## Justification

Confusing flags or inconsistent exit codes break CI pipelines and waste debugging time.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in the open Command Line Interface Guidelines (`clig.dev`) and POSIX stdout/stderr/exit-code conventions.
- **Pragmatic delivery**: Group flags by task, provide sensible defaults requiring minimal arguments, and print actionable errors to stderr.
- **When to relax**: Internal private helper scripts need clear usage text more than full multi-format exporters.

## References & Further Reading

- **[Command Line Interface Guidelines](https://clig.dev/)** — clig.dev (`guide`, Help, Output & Errors)
  - *Why read:* Practical blueprint for human-friendly and script-friendly CLIs.
  - *Agent research hint:* Inspect `--help` grouping, examples, exit codes, and `--format` support.
- **[POSIX Utility Conventions](https://pubs.opengroup.org/onlinepubs/9699919799/basedefs/V1_chap12.html)** — The Open Group (`standard`, Stdout / Stderr / Exit Status)
  - *Why read:* Foundational contract enabling clean piping and automation.
  - *Agent research hint:* Check whether machine output goes cleanly to stdout without noisy logs.

## Best Practices

- Provide 1-command CLIs in Python and Node with crisp `--help`, deterministic exit codes, and root Composite Action.

## Considerations

- Automated GitHub PR comment table posting separates MVP from AAA PR ergonomics.

## Evaluation Methods

- Check `cli.py`, `src/node/bin/agentic-scorecard.mjs`, `src/node/index.mjs`, and `action.yml`.

## Improvement Playbook

- Step 1: Keep common runs (`--self`, `--target .`) to single intuitive invocations
- Step 2: Provide grouped `--help` text with realistic copy-paste examples
- Step 3: Return consistent non-zero exit codes only on genuine threshold/gate failures
