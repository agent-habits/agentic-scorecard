---
id: ux.developer-ergonomics
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: Developer Experience (DX) Lead
  personality: Obsessed with 1-command simplicity, transparent configuration dials, and frictionless agent integration.
  expertise:
    - CLI Design
    - Agent Prompt Hydration
    - Configuration Dials Documentation
    - Error Recovery
docsToFollow:
  - README.md
  - docs/LIGHTWEIGHT_VS_COMPREHENSIVE.md
  - docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md
categories:
  - id: ux.dx.cli-and-prompts
    title: "CLI Ergonomics, Dials Guide & Cross-Platform Safety"
    weight: 1.0
    tiers:
      - lite
      - standard
      - comprehensive
    origin: core
    persona:
      role: "CLI & Agent Ergonomics Judge"
      personality: Rewards intuitive 1-command execution, clear dials, and clean cross-OS failure recovery.
      expertise:
        - "Python & Node CLI Architecture"
        - Agent Workflow Integration
        - Configuration Discoverability
    docsToFollow:
      - README.md
      - docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md
    bestPractices:
      - "Support `--self`, `--target`, `--profile`, `--mode`, `--compile-rubrics`, `--lock-plan`, `--audit-plan`, `--llm-live`, `--sre-report`, and `--check`."
    considerations:
      - Return non-zero exit codes cleanly on gatekeeper or audit failure without cryptic stack traces.
    evaluationMethods:
      - "Verify Python & Node CLI capabilities, dials docs, and cross-platform src/scripts"
    criteriaIds:
      - ux.dx.cli-workflow-ergonomics
      - ux.dx.config-dials-and-discoverability
      - ux.dx.cross-platform-and-error-recovery
      - ux.dx.collaboration-and-extensibility-readiness
      - ux.gov.human-readable-policy-and-config
      - ux.gov.control-plane-discoverability-and-safe-tuning
---

# CLI Ergonomics, Dials & Agent Prompt Tooling

## Summary

Assesses CLI clarity, discoverable config dials, cross-platform reliability, helpful error recovery, and ease of collaboration.

## What It Means

A developer running `--help` or opening config should immediately understand their options on Windows, macOS, and Linux without reading engine internals.

## Why It Matters

Great DX slashes onboarding friction, cuts preventable config mistakes, and encourages external contributions.

## Justification

Cryptic flags and brittle OS-specific scripts push developers to bypass governance entirely.

## Perspectives & Trade-offs

- **Canonical origin**: Reflects modern CLI Guidelines (`clig.dev`) and cross-platform developer tooling standards.
- **Pragmatic delivery**: Group `--help` flags by task, explain defaults/magic numbers in plain English, and use portable path handling.
- **When to relax**: Single-OS internal tooling may skip cross-platform guarantees when explicitly documented.

## References & Further Reading

- **[Command Line Interface Guidelines](https://clig.dev/)** — clig.dev (`guide`, Help, Errors & Interactivity)
  - *Why read:* Widely respected handbook for human-friendly CLI design.
  - *Agent research hint:* Review CLI help grouping, actionable error text, and config discoverability.
- **[Python pathlib Documentation](https://docs.python.org/3/library/pathlib.html)** — Python Docs (`documentation`, Cross-Platform Paths)
  - *Why read:* Avoids separator bugs between Windows and POSIX systems.
  - *Agent research hint:* Verify scripts handle Windows PowerShell/paths and LF endings cleanly.

## Best Practices

- Provide intuitive Python (`python -m agentic_scorecard`) and Node (`repo-score`) CLI flags with clear `--help` and exit codes.
- Explain every configuration dial with sensible defaults.

## Considerations

- DX covers both quick `lite` usage and advanced customization dials.

## Evaluation Methods

- Inspect src/python/agentic_scorecard/cli.py, src/node/bin/agentic-scorecard.mjs, action.yml, and docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md
