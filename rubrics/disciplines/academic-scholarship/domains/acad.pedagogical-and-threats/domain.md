---
id: acad.pedagogical-and-threats
weight: 0.9
origin: extended
tiers:
  - comprehensive
persona:
  role: "Pedagogy & Research Validity Chair"
  personality: Evaluates how effectively novices learn the model and whether authors honestly surface blind spots.
  expertise:
    - Pedagogical Diagrams
    - Worked Case Studies
    - Threats to Validity
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - docs/LIGHTWEIGHT_VS_COMPREHENSIVE.md
categories:
  - id: acad.ped.teaching-and-validity
    title: "Pedagogical Diagrams & Honest Limitations Analysis"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: "Pedagogy & Validity Auditor"
      personality: Rewards crystal-clear visual teaching aids paired with candid caveats.
      expertise:
        - Pedagogical Visualization
        - Threats to Validity Analysis
    docsToFollow:
      - docs/FRAMEWORK_ARCHITECTURE.md
      - docs/MVP_ASSESSMENT_AND_IMPROVEMENT_PROPOSALS.md
    bestPractices:
      - Surface methodological limitations alongside worked multi-repo examples.
    considerations:
      - Extended academic domain shard.
    evaluationMethods:
      - Inspect architecture diagrams, worked case studies, and ADR limitation disclosures
    criteriaIds:
      - acad.ped.diagrams-and-threats-to-validity
      - acad.ped.worked-examples-and-notation-clarity
---

# Pedagogical Clarity, Diagrams & Threats to Validity

## Summary

Governs pedagogical clarity, diagrams & threats to validity under Academic Scholarship, Citations & Pedagogical Clarity so repositories maintain verifiable, maintainable practices.

## What It Means

In practice, strong pedagogical clarity, diagrams & threats to validity means teams pair formal equations with intuitive walkthroughs, tables, diagrams, and explicit Threats to Validity sections. Weak posture leaves these controls ad-hoc, undocumented, or broken across updates.

## Why It Matters

Consistent pedagogical clarity, diagrams & threats to validity reduces avoidable rework, clarifies review expectations, and helps both humans and AI agents reason safely about academic scholarship quality.

## Justification

Included under Academic Scholarship, Citations & Pedagogical Clarity because pedagogical clarity, diagrams & threats to validity catches failure modes that generic code metrics miss, viewed through the lens of Pedagogy & Research Validity Chair.

## Perspectives & Trade-offs

- **Canonical origin**: Reflects ACM Artifact Review and Badging guidelines and open-science transparency norms.
- **Pragmatic delivery**: Start with the highest-signal baseline: Pair formal equations with intuitive walkthroughs, tables, diagrams, and explicit Threats to Validity sections.
- **When to relax**: Adapt proportionality carefully — Honest Threats to Validity prevents overselling preliminary MVP benchmarks.

## References & Further Reading

- **[ACM Artifact Review and Badging](https://www.acm.org/publications/policies/artifact-review-and-badging-current)** — ACM (`standard`, Evaluated & Reproducible)
  - *Why read:* Clear definitions for functional, reusable, and reproducible research artifacts.
  - *Agent research hint:* Inspect replication docs, citation metadata, and threat-to-validity disclosures.
- **[Diátaxis Explanation Mode](https://diataxis.fr/explanation/)** — Daniele Procida (`guide`, Conceptual Clarity)
  - *Why read:* Helps distinguish explanatory pedagogy from raw technical reference.
  - *Agent research hint:* Check whether concepts, assumptions, and worked examples teach clearly.

## Best Practices

- Pair formal equations with intuitive walkthroughs, tables, diagrams, and explicit Threats to Validity sections.

## Considerations

- Honest Threats to Validity prevents overselling preliminary MVP benchmarks.

## Evaluation Methods

- Inspect pedagogical diagrams, worked examples, and documented limitations
