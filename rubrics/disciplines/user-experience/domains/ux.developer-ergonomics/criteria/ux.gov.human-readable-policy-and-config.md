---
id: ux.gov.human-readable-policy-and-config
weight: 1.0
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.5
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
verificationTracks:
  - static
probeId: "probe:gov-ergo-human-readable-policy-config"
origin: core
tierEvaluation:
  standard: Check for human-readable Markdown policy/rubric files, commented YAML config support, and named starter presets.
  comprehensive: Verify provenance explanation (`--config explain`), inline rationale on magic numbers, and compact starter configs (`<= 15` lines).
persona:
  role: Governance Ergonomics & Config Reviewer
  personality: Pragmatic, championing clear plain-English configuration over opaque walls of JSON.
  expertise:
    - Human-First Configuration
    - Policy as Code
    - Developer Experience (DX)
docsToFollow:
  - AGENTS.md
  - docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md
parameters: []
---

# Human-Readable Policy & Configuration Files

## Summary

Checks whether governance rules and repository configs are written in readable Markdown/commented YAML with named presets and clear provenance rather than dense uncommented JSON.

## What It Means

Good: humans can open `scorecard.yaml` (`<= 15` lines with inline comments) or a `.md` rubric file on GitHub and immediately understand every setting and why it is set. Bad: 120 lines of uncommented JSON mixing high-level policy intent with cryptic internal flags.

## Why It Matters

Humans can only stay confidently above the loop when policy files invite review, editing, and collaborative PR diffs instead of intimidating non-authors.

## Justification

If governance configs are hard for humans to read and maintain, teams either leave stale defaults untouched or bypass policy altogether.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in Command Line Interface Guidelines (`clig.dev`), Policy-as-Code readability norms, and docs-as-code review workflows.
- **Pragmatic delivery**: Support compact commented YAML with named presets and a provenance explainer while keeping legacy JSON backward-compatible.
- **When to relax**: Machine-generated intermediate lockfiles and cached artifacts are optimized for deterministic hashing rather than human editing.

## References & Further Reading

- **[Command Line Interface Guidelines — Configuration](https://clig.dev/#configuration)** — clig.dev (`guide`, Human-Friendly Config)
  - *Why read:* Clear principles for discoverable defaults, transparent precedence, and readable config formats.
  - *Agent research hint:* Verify whether repository config supports inline comments, presets, and explicit precedence inspection.
- **[Open Policy Agent — Policy Language](https://www.openpolicyagent.org/docs/latest/)** — OPA / CNCF (`guide`, Declarative Governance)
  - *Why read:* Frames keeping policy readable, versioned, and auditable alongside application code.
  - *Agent research hint:* Check whether policy rules live in reviewable Markdown/YAML rather than buried inside imperative scripts.

## Best Practices

- Author human-facing policy and rubrics in clean Markdown with compact YAML frontmatter.
- Keep starter repo configs under 15 commented lines using named presets and explain effective provenance via `--config explain`.

## Considerations

- Backward compatibility with existing JSON configs protects automated pipelines during migration.

## Evaluation Methods

- Deterministic inspection of `.md` rubric authoring, commented YAML config loaders, named presets, and provenance explainers.

## Improvement Playbook

- Step 1: Migrate human-edited policy/rubric shards to clean Markdown with compact frontmatter.
- Step 2: Add commented `scorecard.yaml` support plus 3–4 plain-English starter presets.
- Step 3: Expose a provenance explainer (`--config explain`) showing exact override layers per setting.

## 1–10 Enablement Guide

- **1**: Policy rules are hardcoded inside scripts with uncommented magic numbers and no readable config. | *Evidence:* No readable policy or config files found. | *How-to:* Document defaults in a short commented config file.
- **4**: Machine-readable JSON config exists, but lacks comments, presets, or human-friendly rationale. | *Evidence:* Verbose JSON config only. | *How-to:* Add inline-documented YAML support and starter presets.
- **6**: Commented YAML config and readable Markdown policy docs cover core settings cleanly. | *Evidence:* YAML loader or `.md` policy docs detected. | *How-to:* Add named presets and a provenance explainer showing override sources.
- **8**: Commented YAML (`<= 15` lines), named presets, provenance explanation, and Markdown rubrics all work seamlessly. | *Evidence:* Verified presets, `--config explain`, and Markdown rubric corpus. | *How-to:* Offer bidirectional YAML export/import diffs in the UI.
- **10**: Reference-grade human-first governance files with 100% provenance transparency and zero dual-format debt. | *Evidence:* Automated readability floor and zero-loss round-trip checks in CI. | *How-to:* Keep format specs synced as presets evolve.
