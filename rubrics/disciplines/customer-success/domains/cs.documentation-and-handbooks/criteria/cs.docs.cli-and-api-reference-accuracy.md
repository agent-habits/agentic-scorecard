---
id: cs.docs.cli-and-api-reference-accuracy
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:cs.docs.cli-and-api-reference-accuracy"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Audits baseline cli & api reference accuracy."
  comprehensive: "Audits full cli & api reference accuracy with strict evidence verification."
persona:
  role: Developer Education Lead
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Developer Education Lead
    - Diataxis Framework
docsToFollow:
  - README.md
  - docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md
slotAnchors:
  msp: README quickstart commands run cleanly without broken file paths.
  benchmark: CLI flags, config options, and package status accurately match repository code.
  aaa: Automated doc-command smoke tests execute README snippets in CI.
  low: Docs advertise nonexistent script paths or unpublished install commands.
  high: Every documented command matches live CLI flags and clearly labels Coming Soon items.
---

# CLI & API Reference Accuracy

## Summary

Evaluates cli & api reference accuracy within Wiki Suites, Site Portal & Troubleshooting (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: CLI flags, config options, and package status accurately match repository code. Weak posture looks like: Docs advertise nonexistent script paths or unpublished install commands.

## Why It Matters

Meeting this bar strengthens wiki suites, site portal & troubleshooting outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because cli & api reference accuracy represents a distinct, verifiable capability inside Customer Success, Onboarding & Ecosystem Adoption that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Diataxis Framework, Executable Documentation.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: CLI flags, config options, and package status accurately match repository code.
- **When to relax**: Apply proportionally — Verify concrete evidence for cli & api reference accuracy rather than aspirational prose.

## References & Further Reading

- **[Diátaxis Documentation Framework](https://diataxis.fr/)** — Daniele Procida (`guide`, Four Documentation Modes)
  - *Why read:* Separates learning tutorials, task how-tos, technical reference, and conceptual explanation cleanly.
  - *Agent research hint:* Evaluate `cs.docs.cli-and-api-reference-accuracy` (internal-repo) against: CLI flags, config options, and package status accurately match repository code.
- **[Open Source Guides — Starting an Open Source Project](https://opensource.guide/starting-a-project/)** — GitHub (`guide`, README, Contributing & Templates)
  - *Why read:* Practical baseline for welcoming contributors and setting clear expectations.
  - *Agent research hint:* Confirm README commands, example configs, and issue/PR templates reflect current repo state.

## Best Practices

- CLI flags, config options, and package status accurately match repository code.

## Considerations

- Verify concrete evidence for cli & api reference accuracy rather than aspirational prose.

## Evaluation Methods

- Deterministic repository probe or structured operational adapter check.

## Improvement Playbook

- Step 1: Audit README and site snippets against actual CLI entrypoints
- Step 2: Mark unpublished package registries explicitly as Coming Soon
