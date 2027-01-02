---
id: qual.static.analyzer-adoption-and-outcomes
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:static-code-analyzers"
component: drift-and-static-analyzers
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Discovers configured deterministic analyzers (`pyproject.toml`, drift, schema validator, SRP linter) and verifies 0-error pass outcomes."
  comprehensive: "Evaluates internal static analyzers plus external ecosystem linter/typechecker strictness (`ruff`, `mypy`, `eslint`, `tsc --noEmit`) recorded in `.repo-scoring/reports/static-analysis.report.json`."
persona:
  role: "Static Analysis & Deterministic Tooling Judge"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Static Code Analysis
    - "Linters & Typecheckers"
    - Zero-LLM Verification Outcomes
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
industryStandards:
  - SARIF Static Analysis Standard
  - "PEP 8 / Ruff & ESLint Hygiene"
  - Continuous Static Gatekeeping
slotAnchors:
  msp: At least 1 deterministic static analyzer or drift checker is configured and passes.
  benchmark: 2+ ecosystem static analyzers are configured with strict rules and zero errors.
  aaa: "4+ multi-layer static analyzers plus external `ruff`/`mypy`/`eslint` CI enforcement passing with 0 errors and full SHA provenance."
  low: No static analysis tools configured; relying exclusively on unstructured LLM prompts to spot syntax or schema bugs.
  high: "`npm run score:static` and `python -m agentic_scorecard --lint-structure --check` verifying multi-layer static checks in milliseconds."
---

# Static Code Analyzer Adoption, Configuration & Clean Outcomes

## Summary

Checks whether language-appropriate linters, type checkers, and AST complexity checks are configured and actually passing.

## What It Means

Good: ruff/mypy, TypeScript/ESLint, or built-in AST checks catch defects automatically on every PR. Bad: zero static checks or ignored configs with hundreds of warnings.

## Why It Matters

Static analyzers catch entire classes of bugs deterministically in seconds at zero LLM token cost.

## Justification

Manual review misses typos, dead imports, type mismatches, and creeping complexity that tools catch consistently.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in NIST static analysis guidance and industry-standard language tooling.
- **Pragmatic delivery**: Adopt high-signal correctness checks first and keep warnings near zero so real regressions stand out immediately.
- **When to relax**: Very small single-file scripts may rely on interpreter checks and light linting until the codebase grows.

## References & Further Reading

- **[TypeScript Static Type Checking](https://www.typescriptlang.org/docs/handbook/2/basic-types.html)** — Microsoft (`documentation`, Strict Mode)
  - *Why read:* Highlights preventing runtime type errors statically.
  - *Agent research hint:* Inspect linter/typecheck configs and verify clean CI execution.
- **[Ruff / Python Static Analysis](https://docs.astral.sh/ruff/)** — Astral Docs (`documentation`, Fast Python Linting)
  - *Why read:* Shows practical modern Python static analysis workflows.
  - *Agent research hint:* Confirm configured analyzers actually run and produce passing outcomes.

## Best Practices

- Require strict configuration and 100% clean outcomes (0 errors) before triggering expensive LLM gears.

## Considerations

- Static analysis criteria must run in milliseconds with zero LLM dependency.

## Evaluation Methods

- Run discoverAndEvaluateStaticAnalyzers() and inspect .repo-scoring/reports/static-analysis.report.json.

## Improvement Playbook

- Step 1: Wire zero-dependency structural linters alongside optional Ruff/ESLint runners
- Step 2: Surface concrete file:line diagnostics on violations
- Step 3: Enforce exit-code blocking on structural regressions in CI
