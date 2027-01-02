---
id: devtool.ergonomics-and-contracts
weight: 1.05
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "CLI & SDK Craft Lead"
  personality: Tests every command as a skeptical first-time user running headless automation.
  expertise:
    - clig.dev
    - Public SDK Exports
    - Error Recovery Hints
docsToFollow:
  - README.md
categories:
  - id: devtool.cat.cli-sdk-diataxis
    title: "Ergonomics, Extensibility & Documentation Hierarchy"
    weight: 1.0
    tiers:
      - lite
      - standard
      - comprehensive
    origin: extended
    persona:
      role: Developer Platform Judge
      personality: Demands 60-second time-to-first-success and zero undocumented flags.
      expertise:
        - CLI Ergonomics
        - Plugin Hooks
        - Diátaxis
    docsToFollow:
      - README.md
    bestPractices:
      - Maintain Tutorials, How-To Guides, Reference, and Explanation cleanly.
    considerations:
      - Measures both human DX and AI-agent invocation clarity.
    evaluationMethods:
      - Check CLI, packaging manifests, tests, and docs/examples
    criteriaIds:
      - devtool.cli.ergonomics-help-and-exit-codes
      - devtool.sdk.semver-and-plugin-extensibility
---

# CLI Craft, SemVer & Developer Documentation

## Summary

Governs cli craft, semver & developer documentation under Developer Tools, CLIs, SDKs & Plugin Platforms so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong cli craft, semver & developer documentation means teams fail fast with actionable error messages and document stable public symbols clearly. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent cli craft, semver & developer documentation reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about developer tools sdk quality.

## Justification

Included under Developer Tools, CLIs, SDKs & Plugin Platforms because cli craft, semver & developer documentation catches failure modes that generic code metrics miss, viewed through the lens of CLI & SDK Craft Lead.

## Perspectives & Trade-offs

- **Canonical origin**: Informed by Command Line Interface Guidelines (`clig.dev`), Semantic Versioning, and Google API Design Guide.
- **Pragmatic delivery**: Start with the highest-signal baseline: Fail fast with actionable error messages and document stable public symbols clearly.
- **When to relax**: Adapt proportionality carefully — Supports Python, Node, Go, Rust, and polyglot toolkits.

## References & Further Reading

- **[Command Line Interface Guidelines](https://clig.dev/)** — clig.dev (`guide`, UX & Diagnostics for CLIs)
  - *Why read:* Widely adopted handbook for humane, scriptable developer CLIs.
  - *Agent research hint:* Inspect help text, exit codes, JSON/YAML outputs, and error guidance.
- **[Semantic Versioning 2.0.0](https://semver.org/)** — Tom Preston-Werner (`standard`, API Compatibility Contracts)
  - *Why read:* Defines clear expectations for major/minor/patch upgrades.
  - *Agent research hint:* Verify version contracts, changelogs, and deprecation notices.

## Best Practices

- Fail fast with actionable error messages and document stable public symbols clearly.

## Considerations

- Supports Python, Node, Go, Rust, and polyglot toolkits.

## Evaluation Methods

- Inspect CLI parser, package entrypoints, examples, and CHANGELOG
