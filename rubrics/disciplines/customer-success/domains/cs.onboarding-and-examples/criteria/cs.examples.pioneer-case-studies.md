---
id: cs.examples.pioneer-case-studies
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:onboarding-examples"
component: onboarding-and-examples
tierEvaluation:
  lite: "Verifies README quickstart and multiple starter example configurations exist under `examples/`."
  standard: "Verifies 3+ domain example packs (`lightweight-starter`, `game-and-interactive-app`, `full-product-governance`) derived from pioneer repos plus `examples/README.md`."
  comprehensive: Audits quickstart clarity, pioneer lineage attribution, custom-extension examples, and benchmark freshness in CI.
persona:
  role: Customer Onboarding Architect
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Reference Architectures
    - Developer Quickstarts
docsToFollow:
  - README.md
  - examples/README.md
industryStandards:
  - Stripe / Tailwind 60-Second Quickstart DX
  - Progressive Onboarding Examples
  - Runnable Reference Archetypes
slotAnchors:
  msp: README explains how to install and run the tool.
  benchmark: Multi-archetype sample configurations and a clear quickstart guide are included.
  aaa: "Comprehensive README + 4+ domain examples in `examples/` derived from pioneer repos + live benchmark tests executing every example in CI."
  low: Abstract documentation with zero working example configurations.
  high: "`examples/lightweight-starter`, `game-and-interactive-app`, `full-product-governance`, and `custom-rubric-extension`."
---

# Real-World Reference Examples & 60-Second Quickstart Onboarding

## Summary

Verifies runnable starter examples and honest real-world case studies showing how the tool scores and configures different repo archetypes.

## What It Means

Good: working starter configs/examples tested in CI plus clear sample outputs showing real findings and trade-offs. Bad: abstract theory with zero runnable example repos.

## Why It Matters

Concrete examples teach faster than ten pages of prose and prove defaults work outside the author's own repo.

## Justification

Unverified sample snippets rot quickly and destroy new-user trust on their very first command.

## Perspectives & Trade-offs

- **Canonical origin**: Inspired by Diátaxis tutorial design and docs-tested-in-CI engineering.
- **Pragmatic delivery**: Maintain 2–3 small, realistic examples (starter config, custom extension, sample outputs) validated automatically.
- **When to relax**: Internal domain-specific tools may use anonymized internal examples instead of public showcases.

## References & Further Reading

- **[Diátaxis: Tutorials](https://diataxis.fr/tutorials/)** — Daniele Procida (`guide`, Concrete First Steps)
  - *Why read:* Shows how repeatable starter paths turn curiosity into real adoption.
  - *Agent research hint:* Check `examples/` contents, sample outputs, and CI validation.
- **[Write the Docs: Code Samples](https://www.writethedocs.org/guide/docs-as-code/)** — Write the Docs (`guide`, Tested Examples)
  - *Why read:* Explains preventing broken examples via automated checks.
  - *Agent research hint:* Verify starter configs parse cleanly with current loaders.

## Best Practices

- Provide 3+ concrete example configurations in `examples/` plus a crisp 60-second README quickstart with copy-pasteable commands.

## Considerations

- Showcase lightweight, interactive game, enterprise governance, and custom extension archetypes.

## Evaluation Methods

- Verify `examples/` subdirectories, JSON configs, and `README.md`.

## Improvement Playbook

- Step 1: Include runnable minimal, intermediate, and enterprise configs under `examples/`
- Step 2: Include expected sample output reports with sanitized paths
- Step 3: Smoke-test every example project inside automated CI tests
