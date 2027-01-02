---
id: acad.open.replication-package-and-licensing
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:acad.open.replication-package-and-licensing"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits full open license & self-contained replication package with strict evidence verification."
persona:
  role: Artifact Evaluation Chair
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Artifact Evaluation Chair
    - OSI Open Source Licensing
docsToFollow:
  - LICENSE
  - README.md
slotAnchors:
  msp: Repository includes a clear open-source license and usage guide.
  benchmark: Self-contained runnable scripts and examples require minimal setup.
  aaa: Archival immutable release package with checksums and reproducible builds.
  low: Missing license or broken scripts prevent independent replication.
  high: MIT licensed zero-dependency codebase with reproducible test harness.
---

# Open License & Self-Contained Replication Package

## Summary

Evaluates open license & self-contained replication package within Open Artifacts, Licensing & Citation Hygiene (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Self-contained runnable scripts and examples require minimal setup. Weak posture looks like: Missing license or broken scripts prevent independent replication.

## Why It Matters

Meeting this bar strengthens open artifacts, licensing & citation hygiene outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because open license & self-contained replication package represents a distinct, verifiable capability inside Academic Scholarship, Citations & Pedagogical Clarity that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in OSI Open Source Licensing, ACM Badging.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Self-contained runnable scripts and examples require minimal setup.
- **When to relax**: Apply proportionally — Verify concrete evidence for open license & self-contained replication package rather than aspirational prose.

## References & Further Reading

- **[ACM Artifact Review and Badging](https://www.acm.org/publications/policies/artifact-review-and-badging-current)** — ACM (`standard`, Evaluated & Reproducible)
  - *Why read:* Clear definitions for functional, reusable, and reproducible research artifacts.
  - *Agent research hint:* Evaluate `acad.open.replication-package-and-licensing` (internal-repo) against: Self-contained runnable scripts and examples require minimal setup.
- **[Diátaxis Explanation Mode](https://diataxis.fr/explanation/)** — Daniele Procida (`guide`, Conceptual Clarity)
  - *Why read:* Helps distinguish explanatory pedagogy from raw technical reference.
  - *Agent research hint:* Check whether concepts, assumptions, and worked examples teach clearly.

## Best Practices

- Self-contained runnable scripts and examples require minimal setup.

## Considerations

- Verify concrete evidence for open license & self-contained replication package rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Include explicit LICENSE and contributor metadata
- Step 2: Provide zero-setup commands reproducing all reported scores
