---
id: rel.persistence-and-recovery
weight: 0.9
origin: core
tiers:
  - comprehensive
  - standard
persona:
  role: "Persistence & Auditability Architect"
  personality: Ensures configurations and evaluation plans are version-pinned, migratable, and cryptographically reproducible.
  expertise:
    - Schema Migration
    - Evaluation Plan-Locking
    - Fingerprint Drift Detection
docsToFollow:
  - src/node/core/version-migration-engine.mjs
  - rubrics/source/RUBRIC_FORMAT_SPEC.md
categories:
  - id: rel.persist.migration-and-locks
    title: "Schema Migration & Auditable Plan-Locks"
    weight: 1.0
    tiers:
      - comprehensive
      - standard
    origin: core
    persona:
      role: "State Integrity & Plan-Lock Auditor"
      personality: Verifies every scoring run can prove which exact rubric docs and rules produced it.
      expertise:
        - Forward Schema Migration
        - Cryptographic Plan Locking
    docsToFollow:
      - src/node/core/version-migration-engine.mjs
      - src/python/agentic_scorecard/rubric_compiler.py
    bestPractices:
      - Embed version provenance on reports and provide 1-command plan-lock + drift verification.
    considerations:
      - Lock files must cover both core Markdown sources and user extension overrides.
    evaluationMethods:
      - "Test `--migrate` and `--lock-plan` / `--audit-plan` determinism"
    criteriaIds:
      - rel.persist.schema-migration-and-plan-locks
      - rel.persist.backup-and-idempotent-recovery
      - rel.persist.scalability-robustness-and-dr
      - rel.cs.distributed-consensus-and-storage-migrations
---

# Schema Migration, Snapshots & Plan-Locks

## Summary

Verifies atomic state writes, versioned schema migrations, plan locks, backup/restore guidance, and resilient recovery from corrupted inputs.

## What It Means

If a scan or save is killed mid-write, temporary files + atomic rename ensure the previous good state stays intact.

## Why It Matters

Prevents silent data loss, broken historical comparisons, and unrecoverable workspace state during upgrades.

## Justification

State bugs rarely show up in short unit tests; they appear weeks later during upgrades, restarts, or power loss.

## Perspectives & Trade-offs

- **Canonical origin**: Derived from database ACID principles, Twelve-Factor disposability, and Well-Architected Reliability Pillar.
- **Pragmatic delivery**: Use temp-file + `os.replace`, explicit schema versions, and documented backup/restore steps sized to deployment tier.
- **When to relax**: Stateless libraries with zero disk persistence only need versioned contract locks rather than backup playbooks.

## References & Further Reading

- **[AWS Well-Architected Reliability Pillar](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html)** — AWS (`guide`, Recovery & Change Management)
  - *Why read:* Practical principles for fault isolation, backups, and predictable recovery.
  - *Agent research hint:* Inspect persistence helpers for atomic writes, migrations, and lock verification.
- **[SQLite Atomic Commit](https://www.sqlite.org/atomiccommit.html)** — SQLite (`documentation`, Crash Recovery)
  - *Why read:* Clear engineering explanation of durable writes across crashes.
  - *Agent research hint:* Verify DB/JSON state survives restart and malformed input gracefully.

## Best Practices

- Support forward schema migration (`--migrate`) and freeze auditable plan-locks (`--lock-plan` / `--audit-plan`) before scoring.

## Considerations

- Prevents silent baseline invalidation when rubrics or user configs evolve across versions.

## Evaluation Methods

- Verify version-migration-engine and plan-lock audit round-trips
