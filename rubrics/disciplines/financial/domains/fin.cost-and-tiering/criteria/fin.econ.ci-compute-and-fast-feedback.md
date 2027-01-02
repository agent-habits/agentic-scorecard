---
id: fin.econ.ci-compute-and-fast-feedback
weight: 0.85
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:fin-ci-compute"
component: ci-pipelines
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Inspects `.github/workflows/ci.yml` and `periodic-score.yml` for fail-fast job ordering (lint & unit tests first in < 15s) and avoiding redundant heavy steps."
persona:
  role: "CI FinOps & Compute Optimizer"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - CI Pipeline Budgeting
    - Fail-Fast Job Gating
docsToFollow:
  - .github/workflows/ci.yml
  - .github/workflows/periodic-score.yml
slotAnchors:
  msp: CI runs project tests on pull requests.
  benchmark: Fail-fast CI gate job runs structural checks cleanly before downstream verification and uploads.
  aaa: Minimal-minute fail-fast CI DAG with path filtering, caching, and quantified CI compute budget checks.
  low: Single serial 20-minute CI job compiling docs and uploading artifacts even when a syntax error fails in second 1.
  high: "Two-stage `.github/workflows/ci.yml` with `pr-structural-and-lint-gate` running before artifact upload."
---

# CI Workflow Compute Efficiency & Fast Developer Feedback Loops

## Summary

Evaluates ci workflow compute efficiency & fast developer feedback loops within Tiered Profile Economics & Token Budgeting (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Fail-fast CI gate job runs structural checks cleanly before downstream verification and uploads. Weak posture looks like: Single serial 20-minute CI job compiling docs and uploading artifacts even when a syntax error fails in second 1.

## Why It Matters

Meeting this bar strengthens tiered profile economics & token budgeting outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because ci workflow compute efficiency & fast developer feedback loops represents a distinct, verifiable capability inside Financial, Token & Computational Efficiency that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Green Software Foundation CI Carbon Efficiency, Fail-Fast Pipeline Staging.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Run lightweight Python structural lint & unit tests as an early gatekeeper job before artifact builds.
- **When to relax**: Apply proportionally — Avoids burning CI minutes when basic lint or syntax fails.

## References & Further Reading

- **[FinOps Framework Principles](https://www.finops.org/framework/principles/)** — FinOps Foundation (`guide`, Core Principles)
  - *Why read:* Establishes shared accountability and unit-cost thinking across engineering and operations.
  - *Agent research hint:* Evaluate `fin.econ.ci-compute-and-fast-feedback` (internal-repo) against: Fail-fast CI gate job runs structural checks cleanly before downstream verification and uploads.
- **[Twelve-Factor App — Dependencies & Build](https://12factor.net/dependencies)** — Adam Wiggins (`guide`, II. Dependencies & V. Build, Release, Run)
  - *Why read:* Explains explicit, minimal dependency boundaries that keep maintenance and CI costs predictable.
  - *Agent research hint:* Check dependency manifests and bundle sizes for bloat, unused packages, or redundant tooling.

## Best Practices

- Run lightweight Python structural lint & unit tests as an early gatekeeper job before artifact builds.

## Considerations

- Avoids burning CI minutes when basic lint or syntax fails.

## Evaluation Methods

- Inspect `.github/workflows/*.yml` job dependency graph and local test suite execution times.

## Improvement Playbook

- Step 1: Place sub-second structural lint and unit tests in an initial fail-fast CI job
- Step 2: Gate heavier artifact builds and multi-OS jobs on fast checks passing
- Step 3: Measure end-to-end PR workflow runtime and eliminate redundant matrix installs
