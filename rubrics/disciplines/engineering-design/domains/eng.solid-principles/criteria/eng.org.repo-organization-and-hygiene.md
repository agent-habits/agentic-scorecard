---
id: eng.org.repo-organization-and-hygiene
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:repo-organization"
component: repo-layout-hygiene
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Verifies compact top-level directory structure, zero duplicate agent-kit trees, and core editor/ignore hygiene files.
  comprehensive: "Audits root directory count, zero duplicate instruction roots, zero stray scratch files, `.editorconfig`/`.markdownlint.json` configuration, and 0 Markdown lint violations across public docs."
persona:
  role: "Repository Organization & Hygiene Custodian"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Directory Information Architecture
    - Markdown Lint Hygiene
    - Contributor Onboarding Clarity
docsToFollow:
  - .editorconfig
  - .markdownlint.json
  - README.md
slotAnchors:
  msp: Source code and tests are distinguishable from documentation and root junk files are gitignored.
  benchmark: "Compact top-level directory layout with clean separation of `src/`, `docs/`, `tests/`, `.gitignore`, and consistent formatting."
  aaa: "Minimal curated root (`<= 10` public dirs), single canonical `.agents/` hierarchy, `.editorconfig` + `.markdownlint.json` enforcement, and 0 Markdown lint warnings in CI."
  low: "20+ scattered top-level directories, duplicate `skills/` and `.agents/skills/` trees, temp log files at root, and noisy CRLF/whitespace Markdown lint warnings."
  high: "Clean 8-directory public layout (`src/`, `tests/`, `docs/`, `rubrics/`, `examples/`, `docker/`, `.agents/`, `.github/`) with automated structural & Markdown hygiene CI gates."
---

# Repository Directory Structure, Formatting & Hygiene

## Summary

Evaluates repository directory structure, formatting & hygiene within SOLID Principles & Modularity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Compact top-level directory layout with clean separation of `src/`, `docs/`, `tests/`, `.gitignore`, and consistent formatting. Weak posture looks like: 20+ scattered top-level directories, duplicate `skills/` and `.agents/skills/` trees, temp log files at root, and noisy CRLF/whitespace Markdown lint warnings.

## Why It Matters

Meeting this bar strengthens solid principles & modularity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because repository directory structure, formatting & hygiene represents a distinct, verifiable capability inside Engineering Design & Architecture that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Standard Python `src/` Layout, XDG / Canonical Repo Taxonomy.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Group source under `src/`, tests under `tests/`, and documentation under `docs/` without cluttering the repository root.
- **When to relax**: Apply proportionally — Avoid duplicate agent configuration trees (`skills/` beside `.agents/skills/`) and untracked scratch files at repository root.

## References & Further Reading

- **[The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)** — Robert C. Martin (`article`, Dependency Rule & Component Boundaries)
  - *Why read:* Concise visual mental model for isolating pure domain logic from frameworks, UI, and storage.
  - *Agent research hint:* Evaluate `eng.org.repo-organization-and-hygiene` (internal-repo) against: Compact top-level directory layout with clean separation of `src/`, `docs/`, `tests/`, `.gitignore`, and consistent formatting.
- **[Domain-Driven Design Reference](https://www.domainlanguage.com/ddd/reference/)** — Eric Evans (`guide`, Bounded Contexts & Ubiquitous Language)
  - *Why read:* Clarifies how naming, module boundaries, and contracts prevent model drift across teams.
  - *Agent research hint:* Inspect whether domain terminology matches consistently across code symbols, schemas, and docs.

## Best Practices

- Group source under `src/`, tests under `tests/`, and documentation under `docs/` without cluttering the repository root.
- Enforce consistent LF line endings and clean Markdown formatting across all docs.

## Considerations

- Avoid duplicate agent configuration trees (`skills/` beside `.agents/skills/`) and untracked scratch files at repository root.

## Evaluation Methods

- Deterministic root-directory cardinality check, duplicate agent-root detector, and Markdown formatting/lint scan.

## Improvement Playbook

- Step 1: Consolidate scattered root folders under `src/`, `docs/`, and `tests/`
- Step 2: Deduplicate agent skills/rules into `.agents/`
- Step 3: Add `.editorconfig`, `.markdownlint.json`, and automated CI hygiene checks
