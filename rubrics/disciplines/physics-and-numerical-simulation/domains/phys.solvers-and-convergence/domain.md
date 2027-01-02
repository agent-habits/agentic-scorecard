---
id: phys.solvers-and-convergence
weight: 1.0
origin: extended
tiers:
  - comprehensive
persona:
  role: "Computational Physics & Simulation Verifier"
  personality: "Checks units, conservation laws, step-size convergence, and reproducible configs."
  expertise:
    - "Solver Convergence & Simulation Reproducibility"
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
categories:
  - id: phys.solv.cat
    title: "Solver Convergence & Simulation Reproducibility"
    weight: 1.0
    tiers:
      - comprehensive
    origin: extended
    persona:
      role: "Computational Physics & Simulation Verifier"
      personality: Concise and evidence-focused.
      expertise:
        - "Solver Convergence & Simulation Reproducibility"
    docsToFollow:
      - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
    bestPractices:
      - "Verify concrete repository evidence for every criterion in Solver Convergence & Simulation Reproducibility."
    considerations:
      - Avoid redundant checks across sibling categories.
    evaluationMethods:
      - Structured artifact and primary-source review
    criteriaIds:
      - phys.num.convergence-and-error-bounds
      - phys.sim.reproducible-simulation-configs
---

# Solver Convergence & Simulation Reproducibility

## Summary

Checks timestep/grid refinement tests, error bounds, and reproducible scenario configs.

## What It Means

Verifies numerical error decreases as discretization tightens and runs reproduce cleanly.

## Why It Matters

Coarse unverified meshes yield visually plausible yet numerically inaccurate conclusions.

## Justification

Essential computational physics verification outcome.

## Perspectives & Trade-offs

- **Verification vs validation**: Prove the solver converges numerically before tuning physical models.
- **Reproducible configs**: Store mesh, timestep, boundary conditions, and solver tolerances together.

## References & Further Reading

- **[NIST Digital Library of Mathematical Functions](https://dlmf.nist.gov/)** — NIST (`standard`, Special Functions & Numerics)
  - *Why read:* Authoritative analytical references for solver checks.
  - *Agent research hint:* Look for benchmark comparisons against closed-form solutions.
- **[MIT OCW 8.01](https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/)** — MIT OCW (`course`, Numerical Models)
  - *Why read:* Connects analytical physics to discrete approximations.
  - *Agent research hint:* Check solver configs for timestep and tolerance controls.

## Best Practices

- Maintain verifiable standards, explicit assumptions, and primary-source citations across Solver Convergence & Simulation Reproducibility.

## Considerations

- Balance depth and maintainability inside `phys.solvers-and-convergence`; adapt proportionality to repository maturity.

## Evaluation Methods

- Deterministic checks where applicable and structured artifact review.
