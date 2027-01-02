---
id: phys.dimensional-and-conservation
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: "Computational Physics & Simulation Verifier"
  personality: "Checks units, conservation laws, step-size convergence, and reproducible configs."
  expertise:
    - "Dimensional Consistency & Conservation Laws"
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: phys.dim.cat
    title: "Dimensional Consistency & Conservation Laws"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: "Computational Physics & Simulation Verifier"
      personality: Concise and evidence-focused.
      expertise:
        - "Dimensional Consistency & Conservation Laws"
    docsToFollow:
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
    bestPractices:
      - "Verify concrete repository evidence for every criterion in Dimensional Consistency & Conservation Laws."
    considerations:
      - Avoid redundant checks across sibling categories.
    evaluationMethods:
      - Structured artifact and primary-source review
    criteriaIds:
      - phys.dim.units-and-dimensional-consistency
      - phys.cons.conservation-and-symmetry-invariants
---

# Dimensional Consistency & Conservation Laws

## Summary

Checks explicit unit conventions and conservation/symmetry verification tests.

## What It Means

Prevents silent unit mismatches and non-physical drift in simulation kernels.

## Why It Matters

Dimensional errors are among the costliest bugs in scientific and engineering software.

## Justification

Foundational outcome across physics and engineering mechanics curricula.

## Perspectives & Trade-offs

- **Unit clarity**: Annotate or type every physical quantity with explicit SI units.
- **Invariant tests**: Assert energy, mass, or momentum conservation within documented tolerance.

## References & Further Reading

- **[SI Brochure (BIPM)](https://www.bipm.org/en/publications/si-brochure)** — BIPM (`standard`, Unit Definitions)
  - *Why read:* Prevents ambiguous unit conversions.
  - *Agent research hint:* Check constants and parameters for explicit unit labels.
- **[MIT OCW 8.01](https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/)** — MIT OCW (`course`, Conservation Laws)
  - *Why read:* Provides exact analytical invariants for tests.
  - *Agent research hint:* Look for conservation assertions in simulation tests.

## Best Practices

- Maintain verifiable standards, explicit assumptions, and primary-source citations across Dimensional Consistency & Conservation Laws.

## Considerations

- Balance depth and maintainability inside `phys.dimensional-and-conservation`; adapt proportionality to repository maturity.

## Evaluation Methods

- Deterministic checks where applicable and structured artifact review.
