---
id: rel.obs.sre-latency-and-coverage-telemetry
weight: 0.9
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:sre-telemetry"
component: sre-observability
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies `sre_observability.py` (`--sre-report`) records phase timings (`ms/file`, `files/sec`) and directory coverage percentages."
  comprehensive: "Verifies SRE phase latency telemetry (`fileDiscovery`, `probes`, `staticAnalyzers`, `astLint`, `rollup`), live vs. static timing separation (`docs/LIVE_OLLAMA_SCORING_REPORT.md`), and >= 85% repo file coverage."
persona:
  role: SRE Scan Telemetry Auditor
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Scan Latency Profiling
    - File Coverage Telemetry
    - Execution Transparency
docsToFollow:
  - docs/SRE_OBSERVABILITY_AND_COVERAGE.md
  - src/python/agentic_scorecard/sre_observability.py
slotAnchors:
  msp: Basic start-to-end execution timing is logged to stdout.
  benchmark: Per-phase latency and directory coverage breakdown are exported to JSON and Markdown reports.
  aaa: "Full SRE telemetry covering every phase, `ms/file`, `files/sec`, exact file inventories across static and live LLM passes, and automated latency SLO regression alerts."
  low: "Tool prints \"Done: 9.8/10\" in 50ms with zero visibility into what files were scanned or skipped."
  high: "`docs/SRE_OBSERVABILITY_AND_COVERAGE.md` detailing 95%+ coverage across 187+ files at ~1.1 ms/file."
---

# SRE Scan Observability, Throughput & Repo Coverage Accounting

## Summary

Evaluates sre scan observability, throughput & repo coverage accounting within Observability, Logging & Regression Monitoring (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Per-phase latency and directory coverage breakdown are exported to JSON and Markdown reports. Weak posture looks like: Tool prints "Done: 9.8/10" in 50ms with zero visibility into what files were scanned or skipped.

## Why It Matters

Meeting this bar strengthens observability, logging & regression monitoring outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because sre scan observability, throughput & repo coverage accounting represents a distinct, verifiable capability inside Reliability, Observability & Operational Safety that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Google SRE Golden Signals (Latency, Coverage, Errors, Saturation), OpenTelemetry Tracing Spans.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Explain why static runs finish in milliseconds (`ms/file`) and list exact scanned files and directories.
- **When to relax**: Apply proportionally — Directly counters skepticism when fast runs finish too quickly to inspect anything.

## References & Further Reading

- **[Site Reliability Engineering](https://sre.google/sre-book/table-of-contents/)** — Betsy Beyer, Chris Jones, Jennifer Petoff, Niall Murphy (`book`, Embracing Risk & Effective Troubleshooting)
  - *Why read:* Establishes practical engineering habits for SLOs, error budgets, observability, and calm incident recovery.
  - *Agent research hint:* Evaluate `rel.obs.sre-latency-and-coverage-telemetry` (internal-repo) against: Per-phase latency and directory coverage breakdown are exported to JSON and Markdown reports.
- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Configuration, Secrets & Validation)
  - *Why read:* Provides concrete, verifiable security controls aligned to repository risk tiers.
  - *Agent research hint:* Audit input validation, credential handling, subprocess safety, and boundary trust assumptions.

## Best Practices

- Explain why static runs finish in milliseconds (`ms/file`) and list exact scanned files and directories.

## Considerations

- Directly counters skepticism when fast runs finish too quickly to inspect anything.

## Evaluation Methods

- Run `run_sre_observed_evaluation()` and inspect `docs/SRE_OBSERVABILITY_AND_COVERAGE.md`.

## Improvement Playbook

- Step 1: Record millisecond latency and file counts per pipeline stage
- Step 2: Break down scanned vs skipped authored files by top-level directory
- Step 3: Publish coverage anomalies so no blind-spot directory escapes review
