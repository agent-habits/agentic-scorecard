---
id: eng.solid-principles
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: SOLID Modularity Lead
  personality: Focused on small, single-purpose modules and clean interfaces.
  expertise:
    - Single Responsibility Principle (SRP)
    - Open/Closed Principle (OCP)
    - "Liskov Substitution & Interface Segregation"
    - Dependency Inversion
docsToFollow:
  - AGENTS.md
  - docs/FRAMEWORK_ARCHITECTURE.md
categories:
  - id: eng.solid.srp-and-ocp
    title: "Single Responsibility, Open/Closed & Interface Decoupling"
    weight: 1.0
    tiers:
      - lite
      - standard
      - comprehensive
    origin: core
    persona:
      role: Codebase Modularity Auditor
      personality: Methodical inspector of file boundaries, dependency inversion, and extension contracts.
      expertise:
        - Module Decomposition
        - "Plugin & Preset Taxonomies"
        - "Protocol & Adapter Contracts"
    docsToFollow:
      - AGENTS.md
    bestPractices:
      - One primary actor/responsibility per file.
      - Declarative single-source rubric loading with clean extension hooks.
    considerations:
      - Check every executable file in python/, src/, and bin/ for line bounds, branching depth, and coupling.
    evaluationMethods:
      - Deterministic file line-count probe
      - "Preset & compiler extensibility verification"
    criteriaIds:
      - eng.solid.srp.file-cohesion
      - eng.solid.ocp.declarative-extensibility
      - eng.solid.lsp-isp-dip.interface-decoupling
      - eng.org.repo-organization-and-hygiene
      - eng.solid.minimal-footprint-and-parsimony
---

# SOLID Principles & Modularity

## Summary

Checks whether source files stay focused on a single clear responsibility, extend cleanly through data/config, and avoid bloated or tangled interfaces.

## What It Means

Good SOLID design means adding a new rubric rule or feature touches one focused file instead of editing a 1,500-line central switch statement. Poor modularity forces risky edits across unrelated subsystems.

## Why It Matters

Keeps pull requests small, lowers regression risk, and dramatically improves how reliably both humans and AI agents locate and edit code.

## Justification

Without explicit cohesion and extensibility boundaries, every new feature widens the blast radius of existing files.

## Perspectives & Trade-offs

- **Canonical origin**: Derived from Robert C. Martin's SOLID principles (SRP, OCP, LSP, ISP, DIP) and Clean Architecture component rules.
- **Pragmatic delivery**: Split files when responsibilities diverge or PR conflicts pile up, keeping cohesive helpers together instead of over-fragmenting.
- **When to relax**: Generated code, declarative data manifests, and tiny throwaway scripts do not need strict interface indirection.

## References & Further Reading

- **[Clean Architecture](https://blog.cleancoder.com/uncle-bob/2020/10/18/Solid-Relevance.html)** — Robert C. Martin (`book`, Ch. 7–11 SOLID Principles)
  - *Why read:* Summarizes why SRP and OCP remain practical design lenses for modern teams.
  - *Agent research hint:* Inspect largest modules and extension seams for mixed concerns or shotgun edits.
- **[A Philosophy of Software Design](https://web.stanford.edu/~ouster/cgi-bin/book.php)** — John Ousterhout (`book`, Deep Modules & Complexity)
  - *Why read:* Provides a balanced counterpoint warning against shallow over-fragmentation.
  - *Agent research hint:* Evaluate whether module splits genuinely reduce cognitive load rather than shuffling lines.

## Best Practices

- Keep source files <= 350 lines ideally (<= 320 for core engines), and strictly <= 600 lines.
- Allow adding new rubrics, shards, or hooks without editing core engine logic.

## Considerations

- Generated data manifests and JSON presets are evaluated separately from executable source modules.

## Evaluation Methods

- Source file line-count & AST complexity distribution audit
- Extension point inspection
