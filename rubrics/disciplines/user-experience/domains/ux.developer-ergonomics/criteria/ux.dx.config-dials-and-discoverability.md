---
id: ux.dx.config-dials-and-discoverability
weight: 0.9
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ux-config-dials"
component: configuration-dials
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies `docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md` documents defaults, weights, batch budgets, and `.env` toggles."
  comprehensive: "Audits alignment between documented dials (`DEFAULT_ORCHESTRATION_KNOBS`, `agentic-scorecard.config.json`, `.env.example`) and actual CLI/runtime parameters."
persona:
  role: "Developer Dials & Defaults Critic"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Sensible Defaults
    - Progressive Configuration
    - Orchestration Knobs
docsToFollow:
  - docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md
  - src/python/agentic_scorecard/orchestrator.py
  - .env.example
industryStandards:
  - Twelve-Factor App Config
  - Progressive Configuration Disclosure
  - Documented Opinionated Defaults
slotAnchors:
  msp: Basic environment variables or flags are mentioned in README.
  benchmark: Dedicated dials guide explains defaults, weights, provider settings, and context batch limits.
  aaa: "Complete dials guide synchronized automatically against `DEFAULT_ORCHESTRATION_KNOBS`, `agentic-scorecard.config.json`, and JSON Schema descriptions."
  low: Undocumented magic timeouts, weights, and env vars scattered across 15 files.
  high: "`docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md` paired with `.env.example` and annotated `agentic-scorecard.config.json`."
---

# Configuration Dials Documentation & Opinionated Defaults

## Summary

Checks whether policy thresholds, magic numbers, presets, and overrides are clearly explained in plain English, discoverable, and inspectable with provenance.

## What It Means

Good: compact commented `scorecard.yaml`, 4 plain-English presets, `--config explain` showing where every knob came from, and rationale on every threshold. Bad: 120 lines of uncommented JSON with magic numbers nobody understands.

## Why It Matters

Humans cannot stay above the loop if policy knobs feel like opaque internal engine settings.

## Justification

Unexplained thresholds spark arguments and push teams to ignore or disable governance altogether.

## Perspectives & Trade-offs

- **Canonical origin**: Reflects progressive disclosure, self-documenting configuration, and policy-as-code transparency.
- **Pragmatic delivery**: Start with compact named presets; surface rationale and provenance on every override rather than copying boilerplate.
- **When to relax**: Single-purpose micro-tools with only 1–2 flags need inline help more than layered preset systems.

## References & Further Reading

- **[Command Line Interface Guidelines — Configuration](https://clig.dev/#configuration)** — clig.dev (`guide`, Discoverable Defaults)
  - *Why read:* Advocates transparent precedence rules and human-readable config files.
  - *Agent research hint:* Check config format, preset names, provenance explainers, and threshold rationales.
- **[NN/g: Recognition Rather Than Recall](https://www.nngroup.com/articles/ten-usability-heuristics/)** — Jakob Nielsen (`article`, Usability Heuristic #6)
  - *Why read:* Explains why labeled presets and inline hints beat memorizing magic strings.
  - *Agent research hint:* Verify UI/CLI explain what each dial does and how overrides inherit.

## Best Practices

- Expose opinionated zero-config defaults while documenting every dial, weight, threshold, and batch parameter for power users.

## Considerations

- Keeps simple runs effortless and complex LLM orchestrations transparent.

## Evaluation Methods

- Check presence and parameter coverage of `CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md`.

## Improvement Playbook

- Step 1: Ensure every scoring feature works sensibly with zero config flags
- Step 2: Document every dial (`strictness`, `horizon`, `maxBatchChars`, weights) with safe defaults
- Step 3: Cross-link config schemas directly from CLI errors and src/portal UI tooltips
