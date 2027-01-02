---
id: rel.persist.schema-migration-and-plan-locks
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:persist-plan-locks"
component: compiler-and-migration
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Verifies versioned schema migration (`version-migration-engine.mjs`) AND SHA-256 evaluation plan locking (`rubrics/evaluation-plan.lock.yaml` via `--lock-plan` / `--audit-plan`)."
persona:
  role: "Migration & Plan-Lock Integrity Judge"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Schema Versioning
    - Plan-Lock SHA Auditing
    - Cross-Version Comparability
docsToFollow:
  - src/node/core/version-migration-engine.mjs
  - src/python/agentic_scorecard/rubric_compiler.py
  - rubrics/evaluation-plan.lock.yaml
slotAnchors:
  msp: Config files carry a manual version string.
  benchmark: Version fingerprinting and legacy migration engine are tested across schema versions.
  aaa: Backward-compatible migration engine plus cryptographic SHA-256 plan-locking and automated drift verification covering all source docs and user extensions.
  low: Breaking schema change silently crashes old user configs with no provenance fingerprint or lock.
  high: "`migrateRubricPack()` + `evaluation-plan.lock.json` audited via `repo-score --audit-plan`."
---

# Backward-Compatible Schema Migration & Auditable Plan-Locks

## Summary

Evaluates backward-compatible schema migration & auditable plan-locks within Schema Migration, Snapshots & Plan-Locks (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Version fingerprinting and legacy migration engine are tested across schema versions. Weak posture looks like: Breaking schema change silently crashes old user configs with no provenance fingerprint or lock.

## Why It Matters

Meeting this bar strengthens schema migration, snapshots & plan-locks outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because backward-compatible schema migration & auditable plan-locks represents a distinct, verifiable capability inside Reliability, Observability & Operational Safety that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Flyway / Alembic Forward Schema Migration, Hash-Verified Immutable Run Locks.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Hash every source rubric doc and extension file into an auditable lock before scoring and migrate legacy configs safely.
- **When to relax**: Apply proportionally — Guarantees reproducible audits months after an evaluation ran.

## References & Further Reading

- **[Site Reliability Engineering](https://sre.google/sre-book/table-of-contents/)** — Betsy Beyer, Chris Jones, Jennifer Petoff, Niall Murphy (`book`, Embracing Risk & Effective Troubleshooting)
  - *Why read:* Establishes practical engineering habits for SLOs, error budgets, observability, and calm incident recovery.
  - *Agent research hint:* Evaluate `rel.persist.schema-migration-and-plan-locks` (internal-repo) against: Version fingerprinting and legacy migration engine are tested across schema versions.
- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Configuration, Secrets & Validation)
  - *Why read:* Provides concrete, verifiable security controls aligned to repository risk tiers.
  - *Agent research hint:* Audit input validation, credential handling, subprocess safety, and boundary trust assumptions.

## Best Practices

- Hash every source rubric doc and extension file into an auditable lock before scoring and migrate legacy configs safely.

## Considerations

- Guarantees reproducible audits months after an evaluation ran.

## Evaluation Methods

- Verify migration tests and plan-lock generation/audit round-trips.

## Improvement Playbook

- Step 1: Tag every rubric pack and report with explicit `schemaVersion` & `rubricVersion`
- Step 2: Provide idempotent `--migrate` transforms for legacy reports
- Step 3: Lock compiled rubric fingerprints before live scoring and audit before finalizing
