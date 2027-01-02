---
id: eng.performance-and-concurrency
weight: 0.85
origin: core
tiers:
  - comprehensive
persona:
  role: "Principal Performance & Systems Efficiency Engineer"
  personality: Numbers-driven, measuring algorithmic complexity, millisecond latency, and memory headroom.
  expertise:
    - Time Complexity Budgets
    - Bounded Payloads
    - "Streaming & Batching"
docsToFollow:
  - docs/SRE_OBSERVABILITY_AND_COVERAGE.md
  - src/python/agentic_scorecard/sre_observability.py
categories:
  - id: eng.perf.latency-and-memory
    title: "Algorithmic Complexity, Latency & Bounded State"
    weight: 1.0
    tiers:
      - comprehensive
    origin: core
    persona:
      role: "Latency & Memory Budget Judge"
      personality: Intolerant of unmeasured $O(n^2)$ directory scans or unbounded memory growth.
      expertise:
        - Latency Budgets
        - Single-Pass Traversals
        - Deterministic State
    docsToFollow:
      - src/python/agentic_scorecard/sre_observability.py
      - src/python/agentic_scorecard/orchestrator.py
    bestPractices:
      - Measure every pipeline phase in milliseconds and enforce hard character/file caps per LLM batch.
    considerations:
      - Ensures scaling cleanly from 50-file MVPs to 5,000-file monorepos.
    evaluationMethods:
      - Inspect SRE phase timings and batch planner bounds
    criteriaIds:
      - eng.perf.complexity-and-latency-budgets
      - eng.perf.deterministic-state-and-memory
      - eng.cs.concurrency-and-resource-safety
---

# Complexity, Latency & Memory Discipline

## Summary

Checks whether hot paths avoid unbounded resource usage, accidental quadratic loops, non-deterministic state mutation, and memory leaks.

## What It Means

Well-engineered tools bound caches, batch sizes, and query limits so scans stay predictable even on large multi-repo workspaces.

## Why It Matters

Prevents sluggish feedback loops, out-of-memory crashes, and flaky race conditions when scans run concurrently or in CI.

## Justification

Small test fixtures hide algorithmic bottlenecks and shared-state races until real production repos trigger them.

## Perspectives & Trade-offs

- **Canonical origin**: Draws from Google SRE performance engineering, Little's Law, and deterministic concurrency design.
- **Pragmatic delivery**: Measure first, bound caches/queues, and avoid shared mutable globals in request/worker handlers.
- **When to relax**: Infrequent setup scripts running once over tiny configs rarely need micro-optimization.

## References & Further Reading

- **[Python Performance & Profiling](https://docs.python.org/3/library/profile.html)** — Python Docs (`documentation`, Profiling & Bounds)
  - *Why read:* Built-in profiling guidance for spotting genuine hot spots before optimizing.
  - *Agent research hint:* Inspect LRU caps, pagination defaults, and lock usage around shared stores.
- **[Google SRE: Addressing Cascading Failures](https://sre.google/sre-book/addressing-cascading-failures/)** — Google SRE (`book`, Resource Bounds & Queues)
  - *Why read:* Illustrates how unbounded queues and retries turn small slowdowns into outages.
  - *Agent research hint:* Look for explicit timeouts, bounded caches, and thread-safe atomic writes.

## Best Practices

- Keep full static repo scans under 500 ms and memory payloads bounded without quadratic file re-reads.
- Budget LLM prompts explicitly.

## Considerations

- Performance guarantees keep CLI checks sub-second in git pre-commit and PR workflows.

## Evaluation Methods

- Latency profiling via SRE observability telemetry
- Static payload & loop inspection
