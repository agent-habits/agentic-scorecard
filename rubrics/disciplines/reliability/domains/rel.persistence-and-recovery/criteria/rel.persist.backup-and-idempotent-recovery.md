---
id: rel.persist.backup-and-idempotent-recovery
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:rel.persist.backup-and-idempotent-recovery"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Audits baseline idempotent storage & safe recovery."
  comprehensive: "Audits full idempotent storage & safe recovery with strict evidence verification."
persona:
  role: Reliability Storage Engineer
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Reliability Storage Engineer
    - ACID Persistence
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
slotAnchors:
  msp: Repeated runs produce consistent storage without corrupting prior records.
  benchmark: Atomic writes, SQLite WAL/transactions, and clean re-run recovery tested.
  aaa: Automated backup verification and corruption-injection recovery tests in CI.
  low: Partial writes corrupt history databases or config files on crash.
  high: Transactional SQLite writes and atomic config persistence with recovery tests.
---

# Idempotent Storage & Safe Recovery

## Summary

Evaluates idempotent storage & safe recovery within Schema Migration, Snapshots & Plan-Locks (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Atomic writes, SQLite WAL/transactions, and clean re-run recovery tested. Weak posture looks like: Partial writes corrupt history databases or config files on crash.

## Why It Matters

Meeting this bar strengthens schema migration, snapshots & plan-locks outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because idempotent storage & safe recovery represents a distinct, verifiable capability inside Reliability, Observability & Operational Safety that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in ACID Persistence, Idempotent Operations.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Atomic writes, SQLite WAL/transactions, and clean re-run recovery tested.
- **When to relax**: Apply proportionally — Verify concrete evidence for idempotent storage & safe recovery rather than aspirational prose.

## References & Further Reading

- **[Site Reliability Engineering](https://sre.google/sre-book/table-of-contents/)** — Betsy Beyer, Chris Jones, Jennifer Petoff, Niall Murphy (`book`, Embracing Risk & Effective Troubleshooting)
  - *Why read:* Establishes practical engineering habits for SLOs, error budgets, observability, and calm incident recovery.
  - *Agent research hint:* Evaluate `rel.persist.backup-and-idempotent-recovery` (internal-repo) against: Atomic writes, SQLite WAL/transactions, and clean re-run recovery tested.
- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Configuration, Secrets & Validation)
  - *Why read:* Provides concrete, verifiable security controls aligned to repository risk tiers.
  - *Agent research hint:* Audit input validation, credential handling, subprocess safety, and boundary trust assumptions.

## Best Practices

- Atomic writes, SQLite WAL/transactions, and clean re-run recovery tested.

## Considerations

- Verify concrete evidence for idempotent storage & safe recovery rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Use SQLite transactions and atomic file replacement
- Step 2: Add re-run idempotency test
