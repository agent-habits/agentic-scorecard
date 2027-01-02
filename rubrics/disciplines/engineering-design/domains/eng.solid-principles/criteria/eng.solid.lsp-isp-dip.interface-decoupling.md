---
id: eng.solid.lsp-isp-dip.interface-decoupling
weight: 0.9
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:interface-decoupling"
component: polyglot-architecture
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: Audits interface segregation across probes, orchestrators, reporters, and pluggable LLM/storage adapters so high-level policy never imports concrete HTTP transport or terminal I/O details directly.
persona:
  role: "Interface & Dependency Inversion Reviewer"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Dependency Inversion
    - "Narrow Ports & Adapters"
    - Polyglot Parity
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - src/python/agentic_scorecard/__init__.py
  - src/node/index.mjs
slotAnchors:
  msp: Rollup logic is callable programmatically without invoking CLI stdout/stderr parsing.
  benchmark: Clear separation between domain rollup math, filesystem probes, HTTP LLM connectors, and Markdown/HTML formatters.
  aaa: Strict hexagonal separation where core rollup and compiler modules perform zero network I/O and accept injectable probe/extension/provider adapters.
  low: Rollup engine directly parses sys.argv, makes blocking HTTP requests, and prints raw ANSI tables inside weighted sum loops.
  high: Pure engine.py / rollup-engine.mjs consuming compiled packs, probe maps, and injectable hooks with clean CLI shells.
---

# Interface Segregation & Dependency Inversion Across Polyglot Runtimes

## Summary

Evaluates interface segregation & dependency inversion across polyglot runtimes within SOLID Principles & Modularity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Clear separation between domain rollup math, filesystem probes, HTTP LLM connectors, and Markdown/HTML formatters. Weak posture looks like: Rollup engine directly parses sys.argv, makes blocking HTTP requests, and prints raw ANSI tables inside weighted sum loops.

## Why It Matters

Meeting this bar strengthens solid principles & modularity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because interface segregation & dependency inversion across polyglot runtimes represents a distinct, verifiable capability inside Engineering Design & Architecture that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Interface Segregation Principle (ISP), Dependency Inversion Principle (DIP).
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Depend on narrow dicts/schemas between probes, engines, and reporters; isolate HTTP transport in dedicated provider adapter modules.
- **When to relax**: Apply proportionally — Avoid coupling core evaluation math to CLI argparse/process.argv or live HTTP clients.

## References & Further Reading

- **[The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)** — Robert C. Martin (`article`, Dependency Rule & Component Boundaries)
  - *Why read:* Concise visual mental model for isolating pure domain logic from frameworks, UI, and storage.
  - *Agent research hint:* Evaluate `eng.solid.lsp-isp-dip.interface-decoupling` (internal-repo) against: Clear separation between domain rollup math, filesystem probes, HTTP LLM connectors, and Markdown/HTML formatters.
- **[Domain-Driven Design Reference](https://www.domainlanguage.com/ddd/reference/)** — Eric Evans (`guide`, Bounded Contexts & Ubiquitous Language)
  - *Why read:* Clarifies how naming, module boundaries, and contracts prevent model drift across teams.
  - *Agent research hint:* Inspect whether domain terminology matches consistently across code symbols, schemas, and docs.

## Best Practices

- Depend on narrow dicts/schemas between probes, engines, and reporters; isolate HTTP transport in dedicated provider adapter modules.

## Considerations

- Avoid coupling core evaluation math to CLI argparse/process.argv or live HTTP clients.

## Evaluation Methods

- Inspect import graph across src/python/agentic_scorecard/ and src/node/core/ to confirm engine purity.

## Improvement Playbook

- Step 1: Define narrow DTO dicts/schemas between probes, engines, and reporters
- Step 2: Inject HTTP/LLM/file adapters via explicit constructors
- Step 3: Assert zero transport imports inside core scoring engines
