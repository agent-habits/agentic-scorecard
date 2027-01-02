---
id: ux.dx.collaboration-and-extensibility-readiness
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.5
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
verificationTracks:
  - static
  - adversarial
probeId: "probe:collaboration-extensibility"
component: core-engine-and-presets
tierEvaluation:
  standard: Check contributor guides, ownership metadata, runnable examples, and clear extension points.
  comprehensive: Verify new contributors can run, extend, and safely contribute without tribal help.
persona:
  role: "Collaboration & Extensibility Guide"
  personality: Welcoming, practical, focused on lowering friction for every contributor and adopter.
  expertise:
    - Open-Source Collaboration Workflows
    - "Extension & Plugin Seams"
    - Onboarding Ergonomics
docsToFollow:
  - CONTRIBUTING.md
  - README.md
  - examples/custom-rubric-extension/extension.manifest.yaml
industryStandards:
  - Open Source Community Standards (GitHub)
  - Open/Closed Extensibility Principle
  - "Developer Onboarding & DX Best Practices"
slotAnchors:
  low: Only the original author can modify or extend the project; setup steps and conventions are undocumented.
  msp: Contributors can follow README/CONTRIBUTING steps to run checks and propose changes.
  benchmark: Clear ownership, runnable examples, PR guides, and clean extension hooks enable smooth collaboration.
  high: New contributors and teams extend behavior declaratively with zero friction and fast feedback loops.
  aaa: Exemplary collaborative ecosystem with documented plugin contracts, templates, and welcoming review norms.
---

# Collaboration Ergonomics & Extensibility Readiness

## Summary

Evaluates how smoothly new contributors or sibling teams can understand, extend, review, and collaborate inside the repository.

## What It Means

Good: clear `CONTRIBUTING.md`, PR/issue templates, clean module extension seams, and working starter examples. Bad: undocumented tribal setup requiring a Slack DM to run tests or add a rule.

## Why It Matters

Unlocks parallel contribution across humans and agents without bottlenecking on a single original author.

## Justification

Hidden onboarding friction quietly kills open-source adoption and slows internal cross-team delivery.

## Perspectives & Trade-offs

- **Canonical origin**: Informed by GitHub Open Source Guides and collaborative engineering handbooks.
- **Pragmatic delivery**: Keep setup under 3 commands, maintain honest issue/PR templates, and document one clean extension recipe.
- **When to relax**: Private single-author prototypes need concise README notes rather than heavy community governance templates.

## References & Further Reading

- **[Open Source Guides — Building Welcoming Communities](https://opensource.guide/building-community/)** — GitHub (`guide`, Contributing & Templates)
  - *Why read:* Covers contributor onboarding, issue templates, and review expectations.
  - *Agent research hint:* Inspect CONTRIBUTING, issue/PR forms, and extension documentation.
- **[Diátaxis: How-to Guides](https://diataxis.fr/how-to-guides/)** — Daniele Procida (`guide`, Task-Oriented Extension Guides)
  - *Why read:* Guides writing crisp recipes for adding features or custom rules.
  - *Agent research hint:* Verify contributor docs walk through testing and extending cleanly.

## Best Practices

- Make local setup and verification runnable in one documented command.
- Provide declarative extension seams and runnable examples so adopters add features without editing core code.

## Considerations

- Great collaboration minimizes guesswork for first-time contributors, reviewers, and AI agents.

## Evaluation Methods

- Check CONTRIBUTING.md, CODEOWNERS, examples/, extension manifests, and 1-command dev scripts.

## Improvement Playbook

- Step 1: Add CONTRIBUTING.md, CODEOWNERS, and a 1-command local run/test workflow
- Step 2: Expose clean declarative config or extension hooks with runnable examples
- Step 3: Validate examples and onboarding guides continuously in CI

## 1–10 Enablement Guide

- **1**: Project requires author-only tribal knowledge to run, modify, or extend. | *Evidence:* No setup guide, contributor doc, or runnable examples. | *How-to:* Write clear install, run, and test commands in README.md.
- **2**: Basic README exists, yet extending or contributing safely remains unclear. | *Evidence:* Missing CONTRIBUTING.md and extension examples. | *How-to:* Add a concise CONTRIBUTING.md describing branch, PR, and review expectations.
- **3**: Setup works locally with manual steps, though extension requires editing core internals. | *Evidence:* Hardcoded switches with no declarative config or hook seams. | *How-to:* Expose one clean config option or plugin seam with a small example.
- **4**: Standard PR workflow is documented; some examples help newcomers get started. | *Evidence:* CONTRIBUTING.md and initial example files present. | *How-to:* Add CODEOWNERS or clear review guidance so contributors know who to tag.
- **5**: Contributors can follow README/CONTRIBUTING steps to run checks and propose changes. | *Evidence:* Working 1-command test/build scripts plus contributor guide. | *How-to:* Walk a fresh setup mentally (or in CI) and remove undocumented prerequisites.
- **6**: Extension points and conventions are documented so parallel work avoids merge collisions. | *Evidence:* Config/extension schemas and clean module boundaries. | *How-to:* Have an uninvolved reviewer attempt a small extension using only docs.
- **7**: Clear ownership, runnable examples, PR guides, and clean extension hooks enable smooth collaboration. | *Evidence:* CODEOWNERS, examples/, declarative extensions, and tested PR workflows. | *How-to:* Keep runnable examples validated automatically in CI so they never rot.
- **8**: New contributors and teams extend behavior declaratively with zero friction and fast feedback loops. | *Evidence:* Fast first-PR cycle time and healthy external/team contributions. | *How-to:* Gather onboarding feedback from new contributors and simplify top friction points.
- **9**: Self-service templates and scaffolders let anyone add plugins, docs, or workflows consistently. | *Evidence:* Working scaffold commands and validated extension manifests. | *How-to:* Highlight community/team extensions in a curated index.
- **10**: Exemplary collaborative ecosystem with documented plugin contracts, templates, and welcoming review norms. | *Evidence:* Thriving multi-contributor activity with zero regressions across extension seams. | *How-to:* Maintain semantic compatibility promises and deprecation guides for extenders.
