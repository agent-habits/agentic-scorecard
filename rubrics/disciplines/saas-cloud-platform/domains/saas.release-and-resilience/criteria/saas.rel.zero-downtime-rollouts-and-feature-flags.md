---
id: saas.rel.zero-downtime-rollouts-and-feature-flags
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:saas.rel.zero-downtime-rollouts-and-feature-flags"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full safe rollouts, feature flags & rollback plan with strict evidence verification."
persona:
  role: Release Engineering Lead
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Release Engineering Lead
    - Progressive Delivery
docsToFollow:
  - docs/PACKAGING_AND_DISTRIBUTION.md
  - .github/workflows/ci.yml
slotAnchors:
  msp: Changes deploy cleanly with clear rollback instructions.
  benchmark: Opt-in config flags decouple risky behaviors from default releases.
  aaa: Canary rollouts with automated metric-driven rollback gates.
  low: Big-bang irreversible releases with no config toggles or rollback path.
  high: Opt-in snapshot/feature flags and clean atomic commits enabling rollback.
---

# Safe Rollouts, Feature Flags & Rollback Plan

## Summary

Evaluates safe rollouts, feature flags & rollback plan within Rollout Safety & Traffic Resilience (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Opt-in config flags decouple risky behaviors from default releases. Weak posture looks like: Big-bang irreversible releases with no config toggles or rollback path.

## Why It Matters

Meeting this bar strengthens rollout safety & traffic resilience outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because safe rollouts, feature flags & rollback plan represents a distinct, verifiable capability inside SaaS Architecture, Cloud APIs & SRE Operations that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Progressive Delivery, Twelve-Factor Config.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Opt-in config flags decouple risky behaviors from default releases.
- **When to relax**: Apply proportionally — Verify concrete evidence for safe rollouts, feature flags & rollback plan rather than aspirational prose.

## References & Further Reading

- **[The Twelve-Factor App](https://12factor.net/)** — Adam Wiggins (`guide`, Factors I–XII)
  - *Why read:* Timeless checklist for portable, resilient cloud services.
  - *Agent research hint:* Evaluate `saas.rel.zero-downtime-rollouts-and-feature-flags` (internal-repo) against: Opt-in config flags decouple risky behaviors from default releases.
- **[Google SRE Workbook](https://sre.google/workbook/table-of-contents/)** — Google SRE (`book`, SLOs, Alerting & Releases)
  - *Why read:* Practical patterns for reliable SaaS operations and safe rollouts.
  - *Agent research hint:* Look for IaC specs, rollback playbooks, and SLO/error-budget docs.

## Best Practices

- Opt-in config flags decouple risky behaviors from default releases.

## Considerations

- Verify concrete evidence for safe rollouts, feature flags & rollback plan rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Gate new persistence or publishing features behind opt-in config flags
- Step 2: Keep changes atomic so git revert stays clean and safe
