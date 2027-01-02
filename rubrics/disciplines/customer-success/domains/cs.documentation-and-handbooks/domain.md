---
id: cs.documentation-and-handbooks
weight: 0.9
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: "Technical Documentation & Adoption Portal Architect"
  personality: Believes self-service wikis and downloadable instruction bundles eliminate adopter friction.
  expertise:
    - GitHub Wiki Architecture
    - Static Adoption Portals
    - Downloadable Agent Bundles
docsToFollow:
  - docs/wiki/Home.md
  - docs/site/index.html
  - docs/PACKAGING_AND_DISTRIBUTION.md
categories:
  - id: cs.docs.wiki-and-portals
    title: "Adoption Portal, Wiki Guide & Downloadable Bundles"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: Developer Documentation Judge
      personality: Checks completeness of self-service guides and downloadable bundle instructions.
      expertise:
        - Wiki Navigation
        - Static Documentation Sites
        - Troubleshooting Playbooks
    docsToFollow:
      - docs/wiki/Home.md
      - docs/site/index.html
    bestPractices:
      - "Maintain synchronized wiki guides, static HTML src/portal (`docs/site/index.html`), and OS-specific install bundles."
    considerations:
      - "Ensure `agent-habits.github.io` badge and attribution render consistently across docs and site."
    evaluationMethods:
      - "Verify `docs/wiki/`, `docs/site/index.html`, and `docs/site/downloads/`"
    criteriaIds:
      - cs.docs.troubleshooting-and-wiki-completeness
      - cs.docs.cli-and-api-reference-accuracy
      - cs.docs.copywriting-and-anti-slop-clarity
---

# Wiki Suites, Site Portal & Troubleshooting

## Summary

Evaluates accuracy, clarity, and conciseness of handbooks, troubleshooting guides, CLI/API references, and plain-English prose.

## What It Means

Docs explain real workflows directly, link accurately to valid commands/endpoints, and avoid vague buzzwords or filler prose.

## Why It Matters

Clear writing saves hours of user debugging and prevents AI coding agents from hallucinating obsolete flags.

## Justification

Stale or bloated documentation erodes trust faster than having concise, verified basics.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in Diátaxis reference/how-to guidelines and plain-language technical writing standards.
- **Pragmatic delivery**: Generate API/CLI references from source truth where possible and prune outdated sections aggressively.
- **When to relax**: Deep conceptual architecture essays naturally allow longer prose than quick-reference pages.

## References & Further Reading

- **[Google Developer Documentation Style Guide](https://developers.google.com/style)** — Google (`guide`, Clarity & Conciseness)
  - *Why read:* Battle-tested rules for clear, direct technical writing.
  - *Agent research hint:* Audit docs for broken commands, buzzword filler, and accurate troubleshooting steps.
- **[Diátaxis: How-to & Reference](https://diataxis.fr/reference/)** — Daniele Procida (`guide`, Task vs Fact Separation)
  - *Why read:* Prevents mixing step-by-step troubleshooting with raw option tables.
  - *Agent research hint:* Confirm CLI flags, API routes, and wiki guides match live code.

## Best Practices

- Ship cohesive multi-page wikis, offline static src/portal HTML, and 1-command downloadable install scripts.

## Considerations

- Documentation must stay synchronized with compiled CLI flags and Agent Habits branding.

## Evaluation Methods

- Inspect `docs/wiki/`, `docs/site/index.html`, and `docs/site/downloads/`
