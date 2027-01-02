---
id: eng.cs.concurrency-and-resource-safety
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:eng.cs.concurrency-and-resource-safety
docsToFollow:
  - AGENTS.md
  - docs/FRAMEWORK_ARCHITECTURE.md
parameters:
  - key: maxLockWaitTimeoutSec
    label: Max lock or I/O wait timeout
    default: 30
    unit: seconds
    min: 5
    max: 300
    step: 5
    rationale: Explicit bounded waits prevent silent deadlocks and hung worker threads under contention; tighten for interactive APIs or relax for batch jobs.
industryStandards:
  - MIT 6.1810 Operating System Engineering
  - ACM/IEEE CS2023 Concurrency & Parallelism
persona:
  role: "Concurrency, Lock Ordering & Resource Safety Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Concurrency, Lock Ordering & Resource Safety"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Concurrency, Lock Ordering & Resource Safety against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Concurrency, Lock Ordering & Resource Safety

## Summary

Evaluates whether concurrent tasks, threads, queues, and external handles enforce bounded waits, deterministic cleanup, and clear ownership of shared mutable state.

## What It Means

Safe concurrency isolates mutable state behind explicit locks, atomic file replacements, or message queues, closes descriptors in `finally`/context blocks, and avoids unbounded thread spawning.

## Why It Matters

Race conditions, resource leaks, and deadlocks are notoriously hard to reproduce in local tests and often appear only under real multi-user or multi-repo load.

## Justification

Derived from MIT 6.1810 Operating System Engineering and ACM/IEEE CS2023 concurrency outcomes: explicit synchronization invariants prevent silent state corruption before production incidents occur.

## Perspectives & Trade-offs

- **Correctness first**: Prefer message passing, immutable snapshots, and atomic writes over fine-grained shared-memory locking.
- **Pragmatic scope**: Single-threaded scripts and read-only CLIs do not need complex concurrency machinery beyond proper handle cleanup.

## References & Further Reading

- **[MIT 6.1810: Operating System Engineering](https://pdos.csail.mit.edu/6.828/)** — MIT PDOS (`course`, Locks, Scheduling & Crash Consistency)
  - *Why read:* Grounds mutual exclusion, lock ordering, and crash-safe persistence in practical systems code.
  - *Agent research hint:* Check background workers, file writes, and queue handlers for missing locks, timeouts, or cleanup blocks.
- **[ACM/IEEE CS2023 Curricula](https://csed.acm.org/)** — ACM & IEEE-CS (`standard`, Parallel & Distributed Computing)
  - *Why read:* Maps core safety invariants expected of production concurrent software.
  - *Agent research hint:* Inspect shared globals mutated across threads or async tasks without explicit synchronization.

## Improvement Playbook

- Step 1: Wrap shared files, sockets, and subprocesses in context managers with explicit timeouts.
- Step 2: Replace in-place JSON/state overwrites with temp-file plus atomic rename.
- Step 3: Add a deterministic concurrency stress test covering queue ordering and shutdown.

## 1-10 Enablement Guide

- **1**: Unbounded threads or shared files mutated without synchronization or cleanup.
- **3**: Basic exception handling exists, though timeouts or atomic writes are inconsistent.
- **5**: Core I/O paths use context managers and basic locks or queues for shared state. | *Evidence:* Context managers and lock/queue primitives in I/O modules. | *How-to:* Audit shared writers and add atomic rename helpers.
- **7**: Bounded timeouts, FIFO worker queues, and graceful shutdown are consistently enforced. | *Evidence:* Queue worker tests and timeout configuration. | *How-to:* Document lock ordering and verify shutdown paths under load.
- **9**: Automated race/stress tests run regularly and resource leak checks stay clean. | *Evidence:* Stress test suite covering concurrent writes and cancellations. | *How-to:* Add deterministic interleaving tests for state transitions.
- **10**: Exemplary crash-safe, lock-minimal architecture with verified bounded concurrency.

## Best Practices

- Document explicit expectations and evidence sources for `eng.cs.concurrency-and-resource-safety`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
