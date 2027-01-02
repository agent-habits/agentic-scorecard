---
id: cs.onboarding-and-examples
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Developer Onboarding & Examples Lead"
  personality: Believes concrete working examples teach 10x faster than abstract theory.
  expertise:
    - Starter Kits
    - Real-World Case Studies
    - Documentation Clarity
docsToFollow:
  - README.md
  - examples/README.md
categories:
  - id: cs.examples.reference-packs
    title: "Multi-Archetype Reference Examples & Community Channels"
    weight: 1.0
    tiers:
      - lite
      - standard
      - comprehensive
    origin: core
    persona:
      role: Onboarding Experience Judge
      personality: Tests whether a new user can understand, run, and extend the framework in under 60 seconds.
      expertise:
        - Time-to-First-Value
        - Example-Driven Documentation
        - Community Templates
    docsToFollow:
      - README.md
      - examples/README.md
      - CONTRIBUTING.md
    bestPractices:
      - Include ready-to-inspect examples across project sizes paired with clear GitHub community templates.
    considerations:
      - Every example config and custom rubric doc must be valid and documented.
    evaluationMethods:
      - "Inspect README.md, examples/**, CONTRIBUTING.md, LICENSE, and .github/"
    criteriaIds:
      - cs.examples.pioneer-case-studies
      - cs.examples.community-and-ci-templates
---

# Reference Examples, Pioneer Case Studies & Quickstart

## Summary

Checks whether runnable starter examples, realistic case studies, and opt-in CI templates help adopters succeed on day one.

## What It Means

A new user can copy a tested starter config or opt into a sample workflow with clear cost disclosures instead of guessing from scratch.

## Why It Matters

Cuts time-to-first-value dramatically and proves the framework works outside its own repository.

## Justification

Docs without tested examples drift quickly and leave adopters stuck on subtle configuration errors.

## Perspectives & Trade-offs

- **Canonical origin**: Informed by Diátaxis tutorials and developer-relations time-to-hello-world benchmarks.
- **Pragmatic delivery**: Keep a handful of small, CI-verified examples covering common repo archetypes and disclose optional CI/LLM costs honestly.
- **When to relax**: Internal private libraries may focus on team onboarding templates over public case studies.

## References & Further Reading

- **[Diátaxis: Tutorials](https://diataxis.fr/tutorials/)** — Daniele Procida (`guide`, Learning-Oriented Onboarding)
  - *Why read:* Shows how to craft safe, working first-run experiences.
  - *Agent research hint:* Verify starter examples run cleanly and optional CI actions ask human opt-in.
- **[GitHub Actions Starter Workflows](https://docs.github.com/en/actions/using-workflows/about-workflows)** — GitHub Docs (`documentation`, Workflow Reuse)
  - *Why read:* Explains maintainable, opt-in workflow templates.
  - *Agent research hint:* Check that workflow templates avoid unexpected paid runner or LLM assumptions.

## Best Practices

- Provide examples for lightweight projects, interactive/game apps, full governance, and custom rubric extensions.

## Considerations

- Ground examples in `reference repositories`, `reference repositories`, and `reference repositories` patterns.

## Evaluation Methods

- Verify examples/ directory and README.md quickstart
