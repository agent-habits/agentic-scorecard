---
id: rel.obs.longitudinal-trend-tracking
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:trend-tracking"
component: trend-analyzer
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies history ledger persistence (`self-score.history.json`) and negative delta comparison logic (`trend-analyzer.mjs`)."
  comprehensive: "Verifies longitudinal history ledger, negative delta blocker, AND scheduled periodic CI snapshots (`.github/workflows/periodic-score.yml`)."
persona:
  role: Longitudinal Telemetry Architect
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Trend Analysis
    - Regression Blocking
    - Scheduled CI Snapshots
docsToFollow:
  - docs/VISION_AND_ORIGIN.md
  - .github/workflows/periodic-score.yml
slotAnchors:
  msp: Point-in-time score report is generated on demand.
  benchmark: Historical scores are saved to a JSON ledger for comparison and regression checking.
  aaa: Automated trend-analyzer + deduplicated history ledger + scheduled periodic CI snapshot workflow + external regression alerting.
  low: Ephemeral console output with no historical record or delta comparison.
  high: "`compareScoreReports()` + `appendToHistoryLedger()` + `.github/workflows/periodic-score.yml`."
---

# Longitudinal Score History Ledger & Regression Detection

## Summary

Evaluates longitudinal score history ledger & regression detection within Observability, Logging & Regression Monitoring (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Historical scores are saved to a JSON ledger for comparison and regression checking. Weak posture looks like: Ephemeral console output with no historical record or delta comparison.

## Why It Matters

Meeting this bar strengthens observability, logging & regression monitoring outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because longitudinal score history ledger & regression detection represents a distinct, verifiable capability inside Reliability, Observability & Operational Safety that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Google SRE Service Level Objectives (SLOs), DORA Metrics Longitudinal Tracking.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Persist score snapshots to reports/*.history.json, compute discipline deltas, and run scheduled periodic workflows.
- **When to relax**: Apply proportionally — Avoid duplicate consecutive snapshots when scores are unchanged.

## References & Further Reading

- **[Site Reliability Engineering](https://sre.google/sre-book/table-of-contents/)** — Betsy Beyer, Chris Jones, Jennifer Petoff, Niall Murphy (`book`, Embracing Risk & Effective Troubleshooting)
  - *Why read:* Establishes practical engineering habits for SLOs, error budgets, observability, and calm incident recovery.
  - *Agent research hint:* Evaluate `rel.obs.longitudinal-trend-tracking` (internal-repo) against: Historical scores are saved to a JSON ledger for comparison and regression checking.
- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Configuration, Secrets & Validation)
  - *Why read:* Provides concrete, verifiable security controls aligned to repository risk tiers.
  - *Agent research hint:* Audit input validation, credential handling, subprocess safety, and boundary trust assumptions.

## Best Practices

- Persist score snapshots to reports/*.history.json, compute discipline deltas, and run scheduled periodic workflows.

## Considerations

- Avoid duplicate consecutive snapshots when scores are unchanged.

## Evaluation Methods

- Check trend-analyzer.mjs, .repo-scoring/reports/self-score.history.json, and .github/workflows/periodic-score.yml.

## Improvement Playbook

- Step 1: Persist deduplicated score snapshots with commit SHAs in history JSON/SQLite
- Step 2: Diff every PR score against the `main` baseline per discipline
- Step 3: Schedule nightly cron runs to detect silent governance drift
