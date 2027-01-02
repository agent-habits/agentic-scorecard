---
id: cs.docs.troubleshooting-and-wiki-completeness
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:cs-wiki-and-portal"
component: docs-and-site
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies `docs/wiki/` guide suite, `docs/site/index.html`, and downloadable instruction bundles in `docs/site/downloads/`."
  comprehensive: Audits wiki breadth, troubleshooting coverage, synchronized Agent Habits badges, and live src/portal/artifact freshness.
persona:
  role: Adopter Documentation Assessor
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Wiki Suites
    - Static Portals
    - Bundle Distribution
docsToFollow:
  - docs/wiki/Home.md
  - docs/site/index.html
  - docs/PACKAGING_AND_DISTRIBUTION.md
slotAnchors:
  msp: Basic usage notes in root README.
  benchmark: Dedicated multi-page wiki guides plus static adoption src/portal with downloadable bundles.
  aaa: Complete searchable wiki, live-synced static portal, downloadable installer bundles, and interactive troubleshooting playbooks.
  low: Single outdated README paragraph referencing renamed CLI flags.
  high: "`docs/wiki/*` + `docs/site/index.html` + `docs/site/downloads/AGENTIC_SCORECARD_INSTRUCTIONS_BUNDLE.md`."
---

# Multi-Page Wiki Suite, Static Site Portal & Download Bundles

## Summary

Evaluates multi-page wiki suite, static site portal & download bundles within Wiki Suites, Site Portal & Troubleshooting (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Dedicated multi-page wiki guides plus static adoption src/portal with downloadable bundles. Weak posture looks like: Single outdated README paragraph referencing renamed CLI flags.

## Why It Matters

Meeting this bar strengthens wiki suites, site portal & troubleshooting outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because multi-page wiki suite, static site portal & download bundles represents a distinct, verifiable capability inside Customer Success, Onboarding & Ecosystem Adoption that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Diátaxis Documentation Framework (Tutorials, How-To, Reference, Explanation), Self-Service Knowledge Bases.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Ship standalone wiki pages covering architecture, onboarding, packaging, and downloadable instruction bundles.
- **When to relax**: Apply proportionally — Keep static src/portal HTML generated directly from live score data rather than hand-edited numbers.

## References & Further Reading

- **[Diátaxis Documentation Framework](https://diataxis.fr/)** — Daniele Procida (`guide`, Four Documentation Modes)
  - *Why read:* Separates learning tutorials, task how-tos, technical reference, and conceptual explanation cleanly.
  - *Agent research hint:* Evaluate `cs.docs.troubleshooting-and-wiki-completeness` (internal-repo) against: Dedicated multi-page wiki guides plus static adoption src/portal with downloadable bundles.
- **[Open Source Guides — Starting an Open Source Project](https://opensource.guide/starting-a-project/)** — GitHub (`guide`, README, Contributing & Templates)
  - *Why read:* Practical baseline for welcoming contributors and setting clear expectations.
  - *Agent research hint:* Confirm README commands, example configs, and issue/PR templates reflect current repo state.

## Best Practices

- Ship standalone wiki pages covering architecture, onboarding, packaging, and downloadable instruction bundles.

## Considerations

- Keep static src/portal HTML generated directly from live score data rather than hand-edited numbers.

## Evaluation Methods

- Check `docs/wiki/`, `docs/site/index.html`, and `docs/site/downloads/`.

## Improvement Playbook

- Step 1: Organize docs into progressive wiki pages covering onboarding, architecture, and troubleshooting
- Step 2: Synchronize static docs/site src/portal links and downloadable instruction bundles
- Step 3: Audit internal doc links automatically to guarantee zero 404/broken anchors
