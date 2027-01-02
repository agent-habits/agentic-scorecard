---
id: cs.adoption-and-release-channels
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: "Ecosystem Packaging & Extensibility Architect"
  personality: "Ensures any external repository can drop in `agentic-scorecard` as a plugin and extend the rubric cleanly."
  expertise:
    - "Python & npm Packaging"
    - "Agent Plugins (`plugin.json`)"
    - "User Rubric & Component Hooks"
docsToFollow:
  - pyproject.toml
  - package.json
  - plugin.json
  - rubrics/source/RUBRIC_FORMAT_SPEC.md
categories:
  - id: cs.adopt.packaging-and-extensions
    title: "Drop-In Plugin Kit & User Extensibility Hooks"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: "Ecosystem & Extensibility Judge"
      personality: Rewards zero-fork extensibility and smooth drop-in installation across repositories.
      expertise:
        - Plugin Distribution
        - "Custom Disciplines & Component Hooks"
    docsToFollow:
      - plugin.json
      - src/python/agentic_scorecard/plugin.py
      - examples/custom-rubric-extension/README.md
    bestPractices:
      - "Support 1-command plugin installation (`--install-plugin`) and user Markdown/config extensions (`--extensions`, `customComponents`)."
    considerations:
      - Include worked custom extension examples tested end-to-end.
    evaluationMethods:
      - Test drop-in plugin installation and user rubric extension compilation
    criteriaIds:
      - cs.adopt.polyglot-packaging-and-plugin-kit
      - cs.adopt.extensible-user-rubric-hooks
  - id: cs.ops.adoption-telemetry
    title: "External Adopter Feedback & Issue Velocity"
    weight: 0.85
    tiers:
      - comprehensive
    origin: core
    persona:
      role: "Developer Community & Adoption Telemetry Lead"
      personality: Evaluates real-world issue triage velocity and external repo adoption signals.
      expertise:
        - Issue Triage Velocity
        - External Adoption Metrics
    docsToFollow:
      - docs/templates/operational/ticket-system-api.template.json
      - docs/FRAMEWORK_ARCHITECTURE.md
    bestPractices:
      - "Track external issue/PR velocity via logically separated `external-operational` connectors."
    considerations:
      - "Strictly `external-operational` evidence track."
    evaluationMethods:
      - Check external ticket/community telemetry adapters
    criteriaIds:
      - cs.ops.external-adoption-and-issue-velocity
---

# Packaging, Plugin Bundles & Extensibility Hooks

## Summary

Checks packaging hygiene, plugin/extension installability, custom rubric hooks, and external adoption feedback signals.

## What It Means

Users can install the tool cleanly, extend it with custom rules without forking core code, and track real issues/feedback.

## Why It Matters

Smooth distribution and clean extension seams unlock ecosystem growth instead of locking users into custom forks.

## Justification

Great local scripts fail to spread if packaging is broken or extensions require editing core source files.

## Perspectives & Trade-offs

- **Canonical origin**: Based on Semantic Versioning, polyglot packaging standards (PEP 621/npm), and plugin architecture patterns.
- **Pragmatic delivery**: Maintain clean install manifests and one documented extension path tested in CI before adding extra marketplaces.
- **When to relax**: Internal monorepo tools need reliable workspace scripts more than public PyPI/npm publishing.

## References & Further Reading

- **[Python Packaging User Guide](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)** — PyPA (`guide`, pyproject.toml Standards)
  - *Why read:* Standard declarative packaging for modern Python tools.
  - *Agent research hint:* Check installability, extension hooks, and release-channel parity.
- **[Semantic Versioning 2.0.0](https://semver.org/)** — Tom Preston-Werner (`standard`, Version Contracts)
  - *Why read:* Communicates breaking changes and alpha maturity honestly to adopters.
  - *Agent research hint:* Verify version labels match maturity and external feedback feeds.

## Best Practices

- Package Python PEP 621, npm, GitHub Action, and Agent Plugin manifests cleanly.
- Provide first-class user extension hooks for custom components and criteria.

## Considerations

- Adopters must never fork the core repo just to add domain criteria or component scopes.

## Evaluation Methods

- Verify plugin installer, polyglot packaging, and custom extension hooks
