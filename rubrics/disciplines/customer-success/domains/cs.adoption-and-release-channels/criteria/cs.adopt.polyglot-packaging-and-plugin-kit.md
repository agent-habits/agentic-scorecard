---
id: cs.adopt.polyglot-packaging-and-plugin-kit
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:cs-polyglot-plugin"
component: polyglot-packaging
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies `pyproject.toml`, `package.json`, `action.yml`, and `plugin.json` manifests exist and pass parity checks."
  comprehensive: "Verifies drop-in plugin installation tests (`install_plugin_to_repo`), CLI bundle export, and external-repo Ollama plugin scoring readiness."
persona:
  role: Polyglot Distribution Engineer
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Python Packaging
    - npm ESM
    - GitHub Composite Actions
    - Agent Plugins
docsToFollow:
  - pyproject.toml
  - package.json
  - action.yml
  - plugin.json
  - docs/PACKAGING_AND_DISTRIBUTION.md
slotAnchors:
  msp: Tool installs locally from source repository.
  benchmark: "Valid Python `pyproject.toml`, `npm`, `action.yml`, and `plugin.json` manifests tested in temp directories."
  aaa: Tested polyglot packages + drop-in plugin installer + live published packages on PyPI, npm, and Homebrew/Scoop.
  low: Unpackaged src/scripts requiring manual PYTHONPATH hacks and copying files by hand.
  high: "`pyproject.toml` + `package.json` + `plugin.json` + `action.yml` + `install_plugin_to_repo` verified in tests."
---

# Polyglot Packaging (`pyproject`, `npm`, `action.yml`, `plugin.json`)

## Summary

Evaluates polyglot packaging (`pyproject`, `npm`, `action.yml`, `plugin.json`) within Packaging, Plugin Bundles & Extensibility Hooks (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Valid Python `pyproject.toml`, `npm`, `action.yml`, and `plugin.json` manifests tested in temp directories. Weak posture looks like: Unpackaged src/scripts requiring manual PYTHONPATH hacks and copying files by hand.

## Why It Matters

Meeting this bar strengthens packaging, plugin bundles & extensibility hooks outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because polyglot packaging (`pyproject`, `npm`, `action.yml`, `plugin.json`) represents a distinct, verifiable capability inside Customer Success, Onboarding & Ecosystem Adoption that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Python PEP 621 Packaging, npm Package Exports.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Ship synchronized Python, Node, GitHub Action, and Agent Plugin manifests plus isolated install tests.
- **When to relax**: Apply proportionally — Automated test verifies temporary target repo installation cleanly without side effects.

## References & Further Reading

- **[Diátaxis Documentation Framework](https://diataxis.fr/)** — Daniele Procida (`guide`, Four Documentation Modes)
  - *Why read:* Separates learning tutorials, task how-tos, technical reference, and conceptual explanation cleanly.
  - *Agent research hint:* Evaluate `cs.adopt.polyglot-packaging-and-plugin-kit` (internal-repo) against: Valid Python `pyproject.toml`, `npm`, `action.yml`, and `plugin.json` manifests tested in temp directories.
- **[Open Source Guides — Starting an Open Source Project](https://opensource.guide/starting-a-project/)** — GitHub (`guide`, README, Contributing & Templates)
  - *Why read:* Practical baseline for welcoming contributors and setting clear expectations.
  - *Agent research hint:* Confirm README commands, example configs, and issue/PR templates reflect current repo state.

## Best Practices

- Ship synchronized Python, Node, GitHub Action, and Agent Plugin manifests plus isolated install tests.

## Considerations

- Automated test verifies temporary target repo installation cleanly without side effects.

## Evaluation Methods

- Inspect packaging manifests and run plugin installation tests.

## Improvement Playbook

- Step 1: Keep Python, npm, Composite Action, and Agent Plugin manifests synchronized to one canonical version
- Step 2: Support idempotent 1-command plugin installation into external repos
- Step 3: Test clean isolated installation inside temporary target directories in CI
