---
id: acad.rigor-and-pedagogy
weight: 1.0
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: Academic Peer Reviewer
  personality: Demands explicit mathematical definitions, honest trade-off analysis, and clear teaching artifacts.
  expertise:
    - Formal Specification
    - Academic Integrity
    - Pedagogical Case Studies
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - docs/VISION_AND_ORIGIN.md
categories:
  - id: acad.schol.formalism-and-lineage
    title: "Formal Mathematical Specification, Citations & Threats to Validity"
    weight: 1.0
    tiers:
      - lite
      - standard
      - comprehensive
    origin: extended
    persona:
      role: "Scholarship & Formalism Judge"
      personality: Checks for formal definitions, primary citations, and threats-to-validity transparency.
      expertise:
        - Formal Methods
        - Peer Review Standards
        - Primary Source Verification
    docsToFollow:
      - docs/FRAMEWORK_ARCHITECTURE.md
      - docs/FRAMEWORK_ARCHITECTURE.md
    bestPractices:
      - Provide explicit mathematical formulas and verify every foundational citation back to primary commits/PRs/DOIs.
    considerations:
      - Check ADRs and docs for explicit Consequences / Trade-Off sections.
    evaluationMethods:
      - "Inspect `FRAMEWORK_ARCHITECTURE.md`, `VISION_AND_ORIGIN.md`, and `docs/adr/*.md`"
    criteriaIds:
      - acad.schol.lineage-and-formal-rigor
      - acad.cite.primary-source-verification
      - acad.rhetoric.thesis-evidence-and-counterarguments
---

# Formal Notation, Lineage Attribution & Pedagogical Clarity

## Summary

Governs formal notation, lineage attribution & pedagogical clarity under Academic Scholarship, Citations & Pedagogical Clarity so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong formal notation, lineage attribution & pedagogical clarity means teams include formal mathematical rollup equations, architecture diagrams, and negative/trade-off sections in ADRs. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent formal notation, lineage attribution & pedagogical clarity reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about academic scholarship quality.

## Justification

Included under Academic Scholarship, Citations & Pedagogical Clarity because formal notation, lineage attribution & pedagogical clarity catches failure modes that generic code metrics miss, viewed through the lens of Academic Peer Reviewer.

## Perspectives & Trade-offs

- **Canonical origin**: Reflects ACM Artifact Review and Badging guidelines and open-science transparency norms.
- **Pragmatic delivery**: Start with the highest-signal baseline: Include formal mathematical rollup equations, architecture diagrams, and negative/trade-off sections in ADRs.
- **When to relax**: Adapt proportionality carefully — Makes complex frameworks teachable, verifiable, and properly attributed.

## References & Further Reading

- **[ACM Artifact Review and Badging](https://www.acm.org/publications/policies/artifact-review-and-badging-current)** — ACM (`standard`, Evaluated & Reproducible)
  - *Why read:* Clear definitions for functional, reusable, and reproducible research artifacts.
  - *Agent research hint:* Inspect replication docs, citation metadata, and threat-to-validity disclosures.
- **[Diátaxis Explanation Mode](https://diataxis.fr/explanation/)** — Daniele Procida (`guide`, Conceptual Clarity)
  - *Why read:* Helps distinguish explanatory pedagogy from raw technical reference.
  - *Agent research hint:* Check whether concepts, assumptions, and worked examples teach clearly.

## Best Practices

- Include formal mathematical rollup equations, architecture diagrams, and negative/trade-off sections in ADRs.

## Considerations

- Makes complex frameworks teachable, verifiable, and properly attributed.

## Evaluation Methods

- Verify formal math equations, lineage citations, and ADR trade-off sections
