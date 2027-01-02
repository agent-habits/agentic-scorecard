---
id: eng.perf.complexity-and-latency-budgets
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:perf-latency-budgets"
component: sre-observability
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Evaluates single-pass traversal efficiency, bounded LLM context batching, and verified sub-second static execution telemetry (`--sre-report`)."
persona:
  role: "Performance & Complexity Assessor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Big-O Traversal Efficiency
    - Latency Telemetry
    - Bounded Context Batching
docsToFollow:
  - src/python/agentic_scorecard/sre_observability.py
  - src/python/agentic_scorecard/orchestrator.py
slotAnchors:
  msp: CLI completes within a few seconds on small repositories without hanging.
  benchmark: Sub-second static scan across 100+ files with instrumented phase timing output.
  aaa: Instrumented single-pass pipeline running at < 2 ms/file with enforced CI latency regression budgets across benchmark fixtures.
  low: Repeatedly spawning subprocesses per file causing 30-second static runs on small repos.
  high: "Pure Python in-memory `os.walk` + `ast.parse` achieving ~1.1 ms/file with full phase breakdown in `.repo-scoring/reports/sre-observability.report.json`."
---

# Algorithmic Complexity & Sub-Second Static Latency Budgets

## Summary

Evaluates algorithmic complexity & sub-second static latency budgets within Complexity, Latency & Memory Discipline (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Sub-second static scan across 100+ files with instrumented phase timing output. Weak posture looks like: Repeatedly spawning subprocesses per file causing 30-second static runs on small repos.

## Why It Matters

Meeting this bar strengthens complexity, latency & memory discipline outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because algorithmic complexity & sub-second static latency budgets represents a distinct, verifiable capability inside Engineering Design & Architecture that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Google RAIL / CLI Latency Budgets, Single-Pass $O(N)$ AST Traversal.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Measure per-phase wall-clock latency (`ms/file`) and cap file reads to relevant source/config paths.
- **When to relax**: Apply proportionally — Avoid redundant directory walks across probes, linters, and SRE telemetry.

## References & Further Reading

- **[The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)** — Robert C. Martin (`article`, Dependency Rule & Component Boundaries)
  - *Why read:* Concise visual mental model for isolating pure domain logic from frameworks, UI, and storage.
  - *Agent research hint:* Evaluate `eng.perf.complexity-and-latency-budgets` (internal-repo) against: Sub-second static scan across 100+ files with instrumented phase timing output.
- **[Domain-Driven Design Reference](https://www.domainlanguage.com/ddd/reference/)** — Eric Evans (`guide`, Bounded Contexts & Ubiquitous Language)
  - *Why read:* Clarifies how naming, module boundaries, and contracts prevent model drift across teams.
  - *Agent research hint:* Inspect whether domain terminology matches consistently across code symbols, schemas, and docs.

## Best Practices

- Measure per-phase wall-clock latency (`ms/file`) and cap file reads to relevant source/config paths.

## Considerations

- Avoid redundant directory walks across probes, linters, and SRE telemetry.

## Evaluation Methods

- Check presence and measured latency of SRE telemetry and bounded batch planner.

## Improvement Playbook

- Step 1: Eliminate redundant directory walks and quadratic re-reads across probes
- Step 2: Instrument wall-clock timings per phase (`ms/file`)
- Step 3: Track scan latency budgets against regressions in SRE reports
