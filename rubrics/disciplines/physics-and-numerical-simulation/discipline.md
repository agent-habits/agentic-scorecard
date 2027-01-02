---
id: physics-and-numerical-simulation
weight: 1.05
scope: extended
origin: extended
maturityStatus: beta
tiers:
  - comprehensive
curriculumSources:
  - "MIT OCW 8.01-8.04 Physics Sequence"
  - "Computational Physics Verification Standards"
enhancementUrl: "https://github.com/agent-habits/agentic-scorecard/issues/new?template=rubric_proposal.yml"
persona:
  role: "Computational Physics & Simulation Verifier"
  personality: "Checks units, conservation laws, step-size convergence, and reproducible configs."
  expertise:
    - "Dimensional Analysis"
    - "Conservation Laws"
    - "Solver Convergence"
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
domainIds:
  - phys.dimensional-and-conservation
  - phys.solvers-and-convergence
industryStandards:
  - "SI Units / Dimensional Analysis"
  - "ASME V&V Simulation Verification"
---

# Physics & Numerical Simulation

## Summary

Evaluates dimensional consistency, physical conservation invariants, solver convergence tests, and reproducible simulation configurations.

## What It Means

Ensures numerical simulations obey physical units, symmetries, and documented discretization tolerances.

## Why It Matters

A simulation can execute without throwing exceptions while silently violating energy conservation or mixing metric and imperial units.

## Justification

Derived from MIT 8.01-8.04 physics foundations and computational verification practices.

## Perspectives & Trade-offs

- **Physical validity**: Check units and conservation laws directly inside automated verification tests.
- **Compute pragmatism**: Verify coarse-grid convergence cheaply in CI and run full-resolution sweeps periodically.

## References & Further Reading

- **[MIT OCW 8.01: Classical Mechanics](https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/)** — MIT OCW (`course`, Units & Conservation)
  - *Why read:* Core framework for dimensional checks and conservation laws.
  - *Agent research hint:* Inspect simulation code for explicit units and conserved quantities.
- **[SI Brochure (BIPM)](https://www.bipm.org/en/publications/si-brochure)** — BIPM (`standard`, International System of Units)
  - *Why read:* Authoritative unit definitions and conversion standards.
  - *Agent research hint:* Look for typed unit systems or unit conversion constants.

## Best Practices

- Document explicit scope, assumptions, and authoritative curriculum references for Physics & Numerical Simulation and tie claims to inspectable repository artifacts.

## Considerations

- Opt-in evaluation (`--disciplines physics-and-numerical-simulation`). Apply proportionally to repository scope and risk; consult domain disclaimers where regulated.

## Evaluation Methods

- Repository artifact and metadata inspection
- Primary-source citation and scope review
- Structured domain peer review

## Improvement Playbook

- Step 1: Document explicit scope, assumptions, and primary syllabus references in repository docs.
- Step 2: Add repeatable verification checks or structured peer-review records tied to concrete files.

## Action Item Templates

- Add missing provenance, scope, or verification artifacts for `physics-and-numerical-simulation`.

## Agent Instructions

- Evaluate `physics-and-numerical-simulation` strictly against concrete repository evidence; note any missing primary references or disclaimers clearly.
