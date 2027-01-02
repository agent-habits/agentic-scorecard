---
id: rel.cs.distributed-consensus-and-storage-migrations
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: true
probeId: probe:rel.cs.distributed-consensus-and-storage-migrations
docsToFollow:
  - AGENTS.md
  - docs/FRAMEWORK_ARCHITECTURE.md
parameters:
  - key: migrationIdempotencyRuns
    label: Required idempotent migration replay count
    default: 2
    unit: runs
    min: 2
    max: 5
    step: 1
    rationale: Running every schema migration at least twice verifies safe recovery after partial failure or repeated deploy restarts.
industryStandards:
  - MIT 6.824 Distributed Systems
  - CMU 15-445 Database Systems
persona:
  role: "Storage Indexing, Idempotent Migrations & Fault Tolerance Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Storage Indexing, Idempotent Migrations & Fault Tolerance"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Storage Indexing, Idempotent Migrations & Fault Tolerance against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Storage Indexing, Idempotent Migrations & Fault Tolerance

## Summary

Evaluates whether persistent stores define explicit indexes, versioned idempotent migrations, and clean retry/conflict semantics across restarts and partial failures.

## What It Means

Schema changes run forward safely without destructive drops, queries stay indexed as history grows, and multi-step writes avoid leaving half-applied state behind.

## Why It Matters

Unindexed tables slow down silently over months, while non-idempotent migrations turn routine upgrades into painful recovery incidents.

## Justification

Derived from CMU 15-445 Database Systems and MIT 6.824 Distributed Systems: durability, idempotency, and explicit consistency boundaries keep stored state trustworthy across crashes.

## Perspectives & Trade-offs

- **Evolution safety**: Prefer additive expand-then-contract migrations with version checks over destructive in-place rewrites.
- **Proportional complexity**: Single-node SQLite or JSON stores do not need Raft consensus—atomic transactions and clear version headers suffice.

## References & Further Reading

- **[MIT 6.824: Distributed Systems](https://pdos.csail.mit.edu/6.824/)** — MIT PDOS (`course`, Fault Tolerance, Idempotency & Crash Recovery)
  - *Why read:* Explains why duplicate requests and partial crashes require idempotent state transitions.
  - *Agent research hint:* Inspect write paths for retry safety, transaction boundaries, and duplicate-key handling.
- **[CMU 15-445: Database Systems](https://15445.courses.cs.cmu.edu/)** — Andy Pavlo, CMU (`course`, Storage, Indexing & Transactions)
  - *Why read:* Covers query indexing, write-ahead logging, and transactional isolation guarantees.
  - *Agent research hint:* Check SQL schemas for primary keys, indexes on filter columns, and versioned migrations.

## Improvement Playbook

- Step 1: Add schema version tracking and make every migration safe to re-run cleanly.
- Step 2: Index frequently filtered and sorted columns inside persistent databases.
- Step 3: Wrap multi-step mutations in transactions or atomic temp-file swaps and add restart tests.

## 1-10 Enablement Guide

- **1**: Ad-hoc mutable storage with no version tracking or transaction safety.
- **3**: Basic table creation exists, though upgrades risk partial writes or missing indexes.
- **5**: Versioned schema migrations run idempotently with transactional writes. | *Evidence:* Migration tests re-running cleanly on existing databases. | *How-to:* Add indexes for hot lookup paths and document backup steps.
- **7**: Expand-contract migrations, indexes, and conflict-safe retries are verified in tests. | *Evidence:* Forward migration tests from legacy schema fixtures. | *How-to:* Verify query performance on larger synthetic datasets.
- **9**: Crash-recovery tests and documented rollback procedures protect all durable state. | *Evidence:* Automated partial-failure simulation tests. | *How-to:* Document RPO/RTO targets and verify periodic restore drills.
- **10**: Exemplary durable storage design with proven idempotency, indexing, and zero-loss recovery.

## Best Practices

- Document explicit expectations and evidence sources for `rel.cs.distributed-consensus-and-storage-migrations`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`static-plus-llm`).
