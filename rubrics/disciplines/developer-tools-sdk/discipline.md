---
id: developer-tools-sdk
weight: 1.2
scope: extended
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Principal Developer Experience & SDK Architect"
  personality: "Obsessed with clean `--help`, predictable exit codes, pipeable JSON output, SemVer stability, and zero-friction onboarding."
  expertise:
    - Command Line Interface Guidelines (clig.dev)
    - SemVer 2.0
    - Diátaxis Docs
    - Plugin Extension APIs
docsToFollow:
  - README.md
  - pyproject.toml
  - package.json
domainIds:
  - devtool.ergonomics-and-contracts
  - devtool.docs-adoption
  - devtool.diagnostics-and-lifecycle
---

# Developer Tools, CLIs, SDKs & Plugin Platforms

## Summary

Evaluates API/CLI ergonomics, semantic contracts, onboarding documentation, diagnostics, and deprecation hygiene across developer tools and SDKs.

## What It Means

Great developer tools stay predictable across upgrades, print clear diagnostics, ship copy-paste quickstarts, and deprecate breaking changes gently.

## Why It Matters

Every friction point in an SDK or CLI multiplies across every downstream developer and automated pipeline using it.

## Justification

Tools built for other developers succeed or fail on contract stability, ergonomics, and trust during upgrades.

## Perspectives & Trade-offs

- **Canonical origin**: Informed by Command Line Interface Guidelines (`clig.dev`), Semantic Versioning, and Google API Design Guide.
- **Pragmatic delivery**: Focus on crisp `--help`/README examples, strict SemVer, and actionable error messages before adding elaborate plugin registries.
- **When to relax**: Private internal one-off scripts can skip formal deprecation windows while keeping clean usage text.

## References & Further Reading

- **[Command Line Interface Guidelines](https://clig.dev/)** — clig.dev (`guide`, UX & Diagnostics for CLIs)
  - *Why read:* Widely adopted handbook for humane, scriptable developer CLIs.
  - *Agent research hint:* Inspect help text, exit codes, JSON/YAML outputs, and error guidance.
- **[Semantic Versioning 2.0.0](https://semver.org/)** — Tom Preston-Werner (`standard`, API Compatibility Contracts)
  - *Why read:* Defines clear expectations for major/minor/patch upgrades.
  - *Agent research hint:* Verify version contracts, changelogs, and deprecation notices.

## Best Practices

- Separate machine-readable `--json` stdout from human stderr diagnostics, use semantic exit codes, and document breaking changes rigorously.

## Considerations

- Ideal for CLIs, libraries, linters, compilers, MCP tools, and agent toolkits (`--disciplines developer-tools-sdk`).

## Evaluation Methods

- CLI flag/exit-code audit
- Package manifest & SemVer check
- Diátaxis examples/docs inspection

## Improvement Playbook

- Step 1: Ensure clear `--help`, `--version`, deterministic exit codes, and pipe-friendly output
- Step 2: Synchronize `pyproject.toml`/`package.json`/`CHANGELOG.md` versions in CI
- Step 3: Publish runnable quickstart examples & extension hooks

## Action Item Templates

- [P1] Add CLI integration test asserting `--help`, `--version`, and non-zero failure exit codes
- [P1] Add automated version-sync check across manifests and CHANGELOG

## Agent Instructions

Evaluate CLI ergonomics, public API signatures, examples, and SemVer stability; output concrete DX upgrades with exact file targets.
