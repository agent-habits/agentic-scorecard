---
id: cs.adopt.extensible-user-rubric-hooks
weight: 0.95
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:cs-user-extensions"
component: user-extension-hooks
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Verifies Markdown extension attachment directives (`parentDisciplineId`, `parentDomainId`, `parentCategoryId`), `customComponents`, custom probe hooks (`custom_hooks`/`customHooks`), and `examples/custom-rubric-extension/`."
persona:
  role: "Extensibility & Hook Architecture Judge"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Pluggable Hooks
    - Custom Components
    - Zero-Fork Extension Design
docsToFollow:
  - rubrics/source/RUBRIC_FORMAT_SPEC.md
  - examples/custom-rubric-extension/README.md
  - src/python/agentic_scorecard/rubric_compiler.py
slotAnchors:
  msp: Users can swap JSON config overrides for weights or gatekeepers.
  benchmark: "Users can add custom Markdown disciplines, attach criteria to existing parents, register `customComponents`, and inject custom probes."
  aaa: Full extension ecosystem with dynamic plugin discovery, custom component scoping in CLI/HTML, and auto-scaffolded probe hooks.
  low: Adding one custom criterion requires editing 4 core engine files inside node_modules/site-packages.
  high: "Dropping `custom-rubric.md` + `agentic-scorecard.config.json` into any repo and locking an extended plan in 1 command."
---

# Extensible User Hooks for Custom Components, Criteria & Probes

## Summary

Evaluates extensible user hooks for custom components, criteria & probes within Packaging, Plugin Bundles & Extensibility Hooks (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Users can add custom Markdown disciplines, attach criteria to existing parents, register `customComponents`, and inject custom probes. Weak posture looks like: Adding one custom criterion requires editing 4 core engine files inside node_modules/site-packages.

## Why It Matters

Meeting this bar strengthens packaging, plugin bundles & extensibility hooks outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because extensible user hooks for custom components, criteria & probes represents a distinct, verifiable capability inside Customer Success, Onboarding & Ecosystem Adoption that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Hook & Plugin Extensibility Architecture, Declarative User Overrides.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Allow users to add custom disciplines or attach custom criteria to built-in categories via Markdown + config without editing core files.
- **When to relax**: Apply proportionally — Provide an honest MSP baseline + detractor when a custom criterion lacks an automated probe hook yet.

## References & Further Reading

- **[Diátaxis Documentation Framework](https://diataxis.fr/)** — Daniele Procida (`guide`, Four Documentation Modes)
  - *Why read:* Separates learning tutorials, task how-tos, technical reference, and conceptual explanation cleanly.
  - *Agent research hint:* Evaluate `cs.adopt.extensible-user-rubric-hooks` (internal-repo) against: Users can add custom Markdown disciplines, attach criteria to existing parents, register `customComponents`, and inject custom probes.
- **[Open Source Guides — Starting an Open Source Project](https://opensource.guide/starting-a-project/)** — GitHub (`guide`, README, Contributing & Templates)
  - *Why read:* Practical baseline for welcoming contributors and setting clear expectations.
  - *Agent research hint:* Confirm README commands, example configs, and issue/PR templates reflect current repo state.

## Best Practices

- Allow users to add custom disciplines or attach custom criteria to built-in categories via Markdown + config without editing core files.

## Considerations

- Provide an honest MSP baseline + detractor when a custom criterion lacks an automated probe hook yet.

## Evaluation Methods

- Run compiler & rollup extension tests against `examples/custom-rubric-extension/`.

## Improvement Playbook

- Step 1: Allow custom disciplines, domains, criteria, and component rules via external repo configs
- Step 2: Validate custom criteria cleanly against the formal rubric schema
- Step 3: Preserve user overrides inside locked evaluation plans so audits cover custom rules
