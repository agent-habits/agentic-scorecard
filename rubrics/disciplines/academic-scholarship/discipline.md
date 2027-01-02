---
id: academic-scholarship
weight: 1.0
scope: extended
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Tenured Academic Editor & Peer Review Chair"
  personality: Scholarly, rigorous on lineage attribution, formal notation, honest limitations, and pedagogical diagrams.
  expertise:
    - "Lineage & Citation Attribution"
    - Formal Mathematical Notation
    - Threats to Validity
    - Pedagogical Diagrams
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
  - docs/VISION_AND_ORIGIN.md
  - docs/FRAMEWORK_ARCHITECTURE.md
domainIds:
  - acad.rigor-and-pedagogy
  - acad.pedagogical-and-threats
  - acad.open-artifacts-and-replication
---

# Academic Scholarship, Citations & Pedagogical Clarity

## Summary

Evaluates citation accuracy, pedagogical clarity, threats-to-validity disclosure, and open replication artifacts across academic repositories.

## What It Means

Strong scholarly repos verify references, state limitations honestly, organize reading/teaching material clearly, and package clean replication artifacts.

## Why It Matters

Transparent limits and working replication kits let peers verify claims, teach others, and build safely on prior work.

## Justification

Academic rigor depends on verifiable attribution and replication quality beyond mere runnable code.

## Perspectives & Trade-offs

- **Canonical origin**: Reflects ACM Artifact Review and Badging guidelines and open-science transparency norms.
- **Pragmatic delivery**: Provide BibTeX/DOI references, a brief limitations section, and one clean script regenerating key claims.
- **When to relax**: Internal course drafts or early literature notes need lightweight citation notes rather than formal peer-review packaging.

## References & Further Reading

- **[ACM Artifact Review and Badging](https://www.acm.org/publications/policies/artifact-review-and-badging-current)** — ACM (`standard`, Evaluated & Reproducible)
  - *Why read:* Clear definitions for functional, reusable, and reproducible research artifacts.
  - *Agent research hint:* Inspect replication docs, citation metadata, and threat-to-validity disclosures.
- **[Diátaxis Explanation Mode](https://diataxis.fr/explanation/)** — Daniele Procida (`guide`, Conceptual Clarity)
  - *Why read:* Helps distinguish explanatory pedagogy from raw technical reference.
  - *Agent research hint:* Check whether concepts, assumptions, and worked examples teach clearly.

## Best Practices

- Explicitly cite prior work and exact pioneer commit/PR lineage.
- State mathematical formulations clearly.
- Document known limitations and trade-offs in every ADR.

## Considerations

- Applies to academic repositories, research papers, whitepapers, and formal specifications.

## Evaluation Methods

- Citation lineage, mathematical formulation, diagram clarity, and ADR trade-off audit

## Improvement Playbook

- Step 1: Document primary origin commits, citations, and prior art cleanly
- Step 2: Pair complex architecture claims with clean Mermaid/SVG diagrams
- Step 3: Include explicit Threats-to-Validity & trade-off subsections in ADRs

## Action Item Templates

- [P2] Add explicit Threats-to-Validity & trade-offs table to key ADRs
- [P2] Verify external citations with automated link checks

## Agent Instructions

Verify attribution accuracy, mathematical formula precision, and explicit limitations sections.
