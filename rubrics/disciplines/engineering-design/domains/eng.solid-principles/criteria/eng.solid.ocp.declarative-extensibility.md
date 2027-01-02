---
id: eng.solid.ocp.declarative-extensibility
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ocp-extensibility"
component: rubric-presets
tierEvaluation:
  lite: Omitted in lite tier; covered structurally via eng.solid.srp.file-cohesion.
  standard: Verifies declarative rubric presets exist independently of rollup engine math without hardcoded domain switch statements.
  comprehensive: Verifies single-source Markdown rubric compilation, explicit tier subsets, schema validation, and user extension attachment hooks without editing engine code.
persona:
  role: Open/Closed Architecture Judge
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Data-Driven Design
    - Declarative Taxonomies
    - Extension Point Architecture
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - rubrics/source/RUBRIC_FORMAT_SPEC.md
industryStandards:
  - Open/Closed Principle (OCP)
  - Declarative Configuration as Code
  - Schema-Driven Compiler Pipelines
slotAnchors:
  msp: Core logic accepts external configuration objects without hardcoded criterion switch statements.
  benchmark: Multiple declarative presets (lite, standard, comprehensive) run through the identical unmodified rollup engine.
  aaa: Single-source Markdown definitions compile losslessly into all tier packs plus custom user extensions without code edits to the core engine.
  low: Hardcoded switch/case statements for every criterion inside the scoring engine.
  high: "Single-source rubrics/source/disciplines/*.md compiled via rubric_compiler into tier presets and merged user extensions."
---

# Open/Closed Declarative Preset & Extension Architecture

## Summary

Allows adding new rules, disciplines, extensions, or modes through declarative data and config instead of editing core engine switches.

## What It Means

Good: adding a new rubric or custom extension drops in a `.md`/`.yaml` file and runs without touching `engine.py`. Bad: every new feature edits five hardcoded `if/elif` chains.

## Why It Matters

Reduces regression risk in mature engines and enables teams to customize governance cleanly without maintaining forked branches.

## Justification

Closed engines force constant edits to central files, causing merge conflicts and accidental breakage across unrelated features.

## Perspectives & Trade-offs

- **Canonical origin**: Bertrand Meyer and Robert C. Martin's Open/Closed Principle: open for extension, closed for modification.
- **Pragmatic delivery**: Extract data-driven registries once you have 3+ variants rather than over-engineering plugin loaders for a single case.
- **When to relax**: Simple scripts with one fixed workflow do not need registry indirection until real extension needs appear.

## References & Further Reading

- **[Open-Closed Principle](https://blog.cleancoder.com/uncle-bob/2014/05/12/TheOpenClosedPrinciple.html)** — Robert C. Martin (`article`, OCP Overview)
  - *Why read:* Clarifies designing stable extension seams where requirements change most.
  - *Agent research hint:* Check whether new rules/presets load declaratively via manifests or require core edits.
- **[Twelve-Factor App: Config](https://12factor.net/config)** — Adam Wiggins (`guide`, III. Config)
  - *Why read:* Separating changing configuration from stable engine code.
  - *Agent research hint:* Verify extension paths and overrides work without modifying framework source.

## Best Practices

- Define disciplines, domains, categories, and criteria once in declarative source docs and compile tier subsets generically.

## Considerations

- Verify that custom disciplines and attached child nodes can be loaded without modifying engine source files.

## Evaluation Methods

- Verify separation of rubrics/source/ and rubrics/presets/*.json from engine evaluation logic.

## Improvement Playbook

- Step 1: Move hardcoded criteria lists into declarative Markdown/JSON specs
- Step 2: Build generic compilation & merge hooks
- Step 3: Verify extensions register without modifying core engine code
