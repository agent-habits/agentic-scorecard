---
id: devtool.docs-adoption
weight: 0.95
origin: extended
tiers:
  - comprehensive
persona:
  role: Staff Developer Advocate
  personality: "Evaluates documentation from a cold-start developer's perspective."
  expertise:
    - Diátaxis Framework
    - Runnable Quickstarts
docsToFollow:
  - README.md
  - examples/
categories:
  - id: devtool.cat.docs-recipes
    title: "Quickstart & Cookbook Clarity"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: Docs Quality Assessor
      personality: Checks runnable snippets vs hand-wavy prose.
      expertise:
        - Diátaxis
        - Copy-Paste Recipes
    docsToFollow:
      - README.md
    bestPractices:
      - Separate quickstart tutorials from deep reference specs cleanly.
    considerations:
      - Improves human onboarding and LLM agent accuracy alike.
    evaluationMethods:
      - Check README, examples/, and docs index structure
    criteriaIds:
      - devtool.docs.diataxis-quickstart-and-recipes
      - devtool.docs.runnable-examples-and-changelog
---

# Diátaxis Documentation & 60-Second Onboarding

## Summary

Governs diátaxis documentation & 60-second onboarding under Developer Tools, CLIs, SDKs & Plugin Platforms so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong diátaxis documentation & 60-second onboarding means teams ship copy-paste runnable examples verified in CI. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent diátaxis documentation & 60-second onboarding reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about developer tools sdk quality.

## Justification

Included under Developer Tools, CLIs, SDKs & Plugin Platforms because diátaxis documentation & 60-second onboarding catches failure modes that generic code metrics miss, viewed through the lens of Staff Developer Advocate.

## Perspectives & Trade-offs

- **Canonical origin**: Informed by Command Line Interface Guidelines (`clig.dev`), Semantic Versioning, and Google API Design Guide.
- **Pragmatic delivery**: Start with the highest-signal baseline: Ship copy-paste runnable examples verified in CI.
- **When to relax**: Adapt proportionality carefully — Documentation that goes stale breaks trust.

## References & Further Reading

- **[Command Line Interface Guidelines](https://clig.dev/)** — clig.dev (`guide`, UX & Diagnostics for CLIs)
  - *Why read:* Widely adopted handbook for humane, scriptable developer CLIs.
  - *Agent research hint:* Inspect help text, exit codes, JSON/YAML outputs, and error guidance.
- **[Semantic Versioning 2.0.0](https://semver.org/)** — Tom Preston-Werner (`standard`, API Compatibility Contracts)
  - *Why read:* Defines clear expectations for major/minor/patch upgrades.
  - *Agent research hint:* Verify version contracts, changelogs, and deprecation notices.

## Best Practices

- Ship copy-paste runnable examples verified in CI.

## Considerations

- Documentation that goes stale breaks trust.

## Evaluation Methods

- Examples, quickstart, and docs audit
