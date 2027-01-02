---
id: math.formal.proof-and-property-verification
weight: 1.0
origin: extended
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
probeId: probe:math.formal.proof-and-property-verification
docsToFollow:
  - docs/DISCIPLINE_AND_DOMAIN_CATALOG.md
industryStandards:
  - "Property-Based Testing"
  - "Lean / Formal Verification"
persona:
  role: "Property-Based & Proof Verification Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Property-Based & Proof Verification"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Property-Based & Proof Verification against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Property-Based & Proof Verification

## Summary

Checks whether mathematical functions are verified across generated input spaces rather than only fixed examples.

## What It Means

Validates algebraic laws (idempotency, symmetry, monotonicity) with property tests or proofs.

## Why It Matters

Example-only tests miss degenerate boundary inputs.

## Justification

Grounded in formal verification and algebraic specification testing.

## Perspectives & Trade-offs

- **Canonical standard**: Grounded directly in Property-Based Testing expectations for rigorous, auditable practice.
- **Pragmatic adoption**: Apply proportionally to repository risk and document clear scope rather than over-engineering.

## References & Further Reading

- **[QuickCheck Principles](https://www.cs.tufts.edu/~nr/cs257/archive/john-hughes/quick.pdf)** — Claessen & Hughes (`paper`, Random Property Testing)
  - *Why read:* Classic foundation for algebraic property tests.
  - *Agent research hint:* Check test suites for property-based or fuzz testing.
- **[Lean Theorem Prover](https://lean-lang.org/documentation/)** — Lean Community (`documentation`, Formal Proofs)
  - *Why read:* Modern machine-checked proof framework.
  - *Agent research hint:* Inspect proof scripts or law-based assertions.

## Improvement Playbook

- Step 1: Document baseline expectations and invariants for property-based & proof verification.
- Step 2: Add automated checks or structured peer review evidence tied to repository files.

## 1-10 Enablement Guide

- **1**: No property tests or proof checks exist.
- **5**: Key algebraic properties are tested on broadened edge fixtures. | *Evidence:* Documented baseline artifacts in repo. | *How-to:* Record explicit assumptions and primary checks.
- **7**: Property-based tests validate core mathematical invariants automatically. | *Evidence:* Repeatable verification tests or structured review records. | *How-to:* Automate boundary checks in test suite.
- **9**: Shrinking, deterministic seeds, and formal checks cover critical paths. | *Evidence:* Comprehensive edge-case verification and drift monitoring. | *How-to:* Audit edge cases and failure modes before release.
- **10**: Machine-checked proofs accompany core mathematical specifications.

## Best Practices

- Document explicit expectations and evidence sources for `math.formal.proof-and-property-verification`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`deterministic-no-llm`).
