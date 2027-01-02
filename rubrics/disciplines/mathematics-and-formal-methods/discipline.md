---
id: mathematics-and-formal-methods
weight: 1.1
scope: extended
origin: extended
maturityStatus: beta
tiers:
  - comprehensive
curriculumSources:
  - "MIT OCW 18.06 Linear Algebra"
  - "MIT OCW 18.05 Probability & Statistics"
  - "MIT OCW 6.042 Math for CS"
  - "TLA+ / Lean Formal Specs"
enhancementUrl: "https://github.com/agent-habits/agentic-scorecard/issues/new?template=rubric_proposal.yml"
persona:
  role: "Formal Methods & Applied Mathematics Reviewer"
  personality: "Precise, invariant-focused, skeptical of hand-waved numeric claims."
  expertise:
    - "Formal Specifications"
    - "Numerical Stability"
    - "Probability & Statistics"
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
domainIds:
  - math.proofs-and-formal-specs
  - math.numerical-and-probabilistic
industryStandards:
  - "MIT OCW 6.042 Mathematics for CS"
  - "TLA+ Specification Language"
---

# Mathematics, Proofs & Formal Methods

## Summary

Evaluates mathematical invariants, formal specifications, numerical stability, and explicit probabilistic assumptions in analytical or critical code.

## What It Means

Makes algorithmic invariants, edge conditions, floating-point tolerances, and statistical assumptions explicit and testable.

## Why It Matters

Silent rounding errors, invalid assumptions, and unverified state transitions cause subtle failures invisible to basic happy-path tests.

## Justification

Derived from MIT OCW 18.06/18.05/6.042 and formal verification curricula (Lean/TLA+).

## Perspectives & Trade-offs

- **Formal rigor**: State invariants, preconditions, and numerical bounds explicitly before optimizing implementations.
- **Engineering balance**: Reserve heavy theorem proving for high-risk kernels; property tests fit most application code.

## References & Further Reading

- **[MIT OCW 6.042: Mathematics for CS](https://ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-fall-2010/)** — MIT OCW (`course`, Proofs & Invariants)
  - *Why read:* Grounds induction, invariants, and discrete reasoning for software.
  - *Agent research hint:* Look for explicit loop/state invariants and edge proofs.
- **[MIT OCW 18.06: Linear Algebra](https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/)** — Gilbert Strang, MIT (`course`, Conditioning & Stability)
  - *Why read:* Explains numerical conditioning and matrix behavior in computation.
  - *Agent research hint:* Inspect floating-point solvers for conditioning checks.

## Best Practices

- Document explicit scope, assumptions, and authoritative curriculum references for Mathematics, Proofs & Formal Methods and tie claims to inspectable repository artifacts.

## Considerations

- Opt-in evaluation (`--disciplines mathematics-and-formal-methods`). Apply proportionally to repository scope and risk; consult domain disclaimers where regulated.

## Evaluation Methods

- Repository artifact and metadata inspection
- Primary-source citation and scope review
- Structured domain peer review

## Improvement Playbook

- Step 1: Document explicit scope, assumptions, and primary syllabus references in repository docs.
- Step 2: Add repeatable verification checks or structured peer-review records tied to concrete files.

## Action Item Templates

- Add missing provenance, scope, or verification artifacts for `mathematics-and-formal-methods`.

## Agent Instructions

- Evaluate `mathematics-and-formal-methods` strictly against concrete repository evidence; note any missing primary references or disclaimers clearly.
