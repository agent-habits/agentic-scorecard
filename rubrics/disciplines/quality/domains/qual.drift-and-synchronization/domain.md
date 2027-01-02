---
id: qual.drift-and-synchronization
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: "Release Integrity & Drift Custodian"
  personality: Zero tolerance for stale docs, version mismatches, or unsynchronized reports.
  expertise:
    - Semantic Version Sync
    - Artifact Drift Detection
    - Single-Source Sync
docsToFollow:
  - AGENTS.md
  - docs/FRAMEWORK_ARCHITECTURE.md
categories:
  - id: qual.drift.automated-checks
    title: "Automated Drift, Sync & Integrity Gates"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: Drift Gate Inspector
      personality: Ensures code, Markdown sources, schemas, presets, and reports never diverge.
      expertise:
        - Drift Auditing
        - CI Quality Gates
    docsToFollow:
      - AGENTS.md
      - tests/validate-drift.mjs
    bestPractices:
      - Fail fast when package version, Markdown sources, compiled presets, or reports drift out of sync.
    considerations:
      - Keep drift checks deterministic across Windows, macOS, and Linux.
    evaluationMethods:
      - Execute tests/validate-drift.mjs
    criteriaIds:
      - qual.drift.version-and-artifact-sync
      - qual.drift.docs-and-link-integrity
---

# Cross-Artifact Drift & Version Synchronization

## Summary

Verifies that versions, generated artifacts, documentation links, and multi-language implementations stay automatically synchronized.

## What It Means

When you bump a version or rename a flag, a drift test catches any stale package manifest, doc snippet, or broken link before merge.

## Why It Matters

Eliminates confusing mismatches between what users read in README/docs and what the CLI or API actually executes.

## Justification

Manual synchronization inevitably fails over multiple releases, especially across polyglot Python/Node/UI repos.

## Perspectives & Trade-offs

- **Canonical origin**: Reflects Don't Repeat Yourself (Pragmatic Programmer) and automated docs-as-code validation practices.
- **Pragmatic delivery**: Generate derived artifacts from one canonical source and run a fast drift assertion in CI.
- **When to relax**: Experimental draft notes explicitly marked WIP do not require strict release-artifact parity.

## References & Further Reading

- **[The Pragmatic Programmer — DRY](https://pragprog.com/titles/tpp20/the-pragmatic-programmer-20th-anniversary-edition/)** — Andrew Hunt & David Thomas (`book`, Evils of Duplication)
  - *Why read:* Frames duplication as knowledge drift, not merely repeated syntax.
  - *Agent research hint:* Compare version strings across manifests, compiled packs, and doc references.
- **[Docs as Code](https://www.writethedocs.org/guide/docs-as-code/)** — Write the Docs (`guide`, Automated Verification)
  - *Why read:* Explains checking links and docs directly inside PR workflows.
  - *Agent research hint:* Verify internal Markdown links and generated downloads stay valid.

## Best Practices

- Synchronize pyproject.toml, python/__init__.py, package.json, and src/node/core/version.mjs.
- Verify compiled presets match Markdown sources.

## Considerations

- Drift checks must run in CI on every PR.

## Evaluation Methods

- Run npm run validate:drift and --audit-plan
