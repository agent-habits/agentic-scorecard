---
id: fin.roi.dependency-and-dead-code-control
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:fin.roi.dependency-and-dead-code-control"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full dependency minimalism & dead-code control with strict evidence verification."
persona:
  role: Principal Maintenance Engineer
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Principal Maintenance Engineer
    - Supply-Chain Minimalism
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - CONTRIBUTING.md
slotAnchors:
  msp: Runtime dependencies are documented and actively used.
  benchmark: Minimal or zero runtime dependencies keeping upgrade/CVE burden near zero.
  aaa: Automated unused-code, unused-export, and dependency-audit gates in CI.
  low: Dozens of stale packages and orphaned dead scripts increase maintenance cost.
  high: Zero third-party runtime dependencies across both Python and Node engines.
---

# Dependency Minimalism & Dead-Code Control

## Summary

Evaluates dependency minimalism & dead-code control within Engineering Leverage & Zero-Duplication ROI (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Minimal or zero runtime dependencies keeping upgrade/CVE burden near zero. Weak posture looks like: Dozens of stale packages and orphaned dead scripts increase maintenance cost.

## Why It Matters

Meeting this bar strengthens engineering leverage & zero-duplication roi outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because dependency minimalism & dead-code control represents a distinct, verifiable capability inside Financial, Token & Computational Efficiency that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Supply-Chain Minimalism, Software Maintainability ROI.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Minimal or zero runtime dependencies keeping upgrade/CVE burden near zero.
- **When to relax**: Apply proportionally — Verify concrete evidence for dependency minimalism & dead-code control rather than aspirational prose.

## References & Further Reading

- **[FinOps Framework Principles](https://www.finops.org/framework/principles/)** — FinOps Foundation (`guide`, Core Principles)
  - *Why read:* Establishes shared accountability and unit-cost thinking across engineering and operations.
  - *Agent research hint:* Evaluate `fin.roi.dependency-and-dead-code-control` (internal-repo) against: Minimal or zero runtime dependencies keeping upgrade/CVE burden near zero.
- **[Twelve-Factor App — Dependencies & Build](https://12factor.net/dependencies)** — Adam Wiggins (`guide`, II. Dependencies & V. Build, Release, Run)
  - *Why read:* Explains explicit, minimal dependency boundaries that keep maintenance and CI costs predictable.
  - *Agent research hint:* Check dependency manifests and bundle sizes for bloat, unused packages, or redundant tooling.

## Best Practices

- Minimal or zero runtime dependencies keeping upgrade/CVE burden near zero.

## Considerations

- Verify concrete evidence for dependency minimalism & dead-code control rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Audit runtime dependencies regularly for stdlib replacements
- Step 2: Prune unused files and legacy artifacts promptly
