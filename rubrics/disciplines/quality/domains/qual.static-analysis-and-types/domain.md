---
id: qual.static-analysis-and-types
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: "Static Analysis & AST Tooling Lead"
  personality: Insists that deterministic linters, schemas, and AST walkers catch structural defects at $0 cost before LLMs ever run.
  expertise:
    - Static Analyzers
    - Python AST Linting
    - "Cyclomatic Complexity & Cycle Graphs"
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - src/python/agentic_scorecard/structural_linter.py
categories:
  - id: qual.static.tooling-and-ast
    title: "Ecosystem Analyzers & Native AST Audits"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: "Static Analysis & Deterministic Tooling Judge"
      personality: Uncompromising on strict lint gates and honest complexity measurement.
      expertise:
        - Static Code Analysis
        - "Linters & Typecheckers"
        - AST Cyclomatic Complexity
    docsToFollow:
      - docs/FRAMEWORK_ARCHITECTURE.md
    bestPractices:
      - Pair JSON schema, drift, PEP 621, and AST linters with clean machine-readable reports.
    considerations:
      - Surface genuine high-complexity functions instead of hiding them behind relaxed limits.
    evaluationMethods:
      - Execute discoverAndEvaluateStaticAnalyzers() and structural_linter
    criteriaIds:
      - qual.static.analyzer-adoption-and-outcomes
      - qual.static.ast-complexity-and-cycles
---

# Static Code Analyzers & AST Inspection

## Summary

Evaluates adoption of automated static analyzers, linters, type checks, AST complexity limits, and import-cycle detection.

## What It Means

Static tools catch syntax errors, circular imports, dead variables, and overly complex functions in milliseconds before tests even run.

## Why It Matters

Provides zero-LLM, deterministic quality feedback on every save and PR with virtually zero runtime cost.

## Justification

Humans waste review energy spotting style and structural bugs that compilers and linters detect reliably every time.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in NIST static-analysis guidance and language-standard linting (ruff/mypy, ESLint/TypeScript).
- **Pragmatic delivery**: Enable high-signal correctness and complexity checks first; avoid noisy formatting wars handled automatically by formatters.
- **When to relax**: Legacy vendor drops or generated files should be explicitly excluded rather than disabling checks repo-wide.

## References & Further Reading

- **[TypeScript Handbook](https://www.typescriptlang.org/docs/handbook/intro.html)** — Microsoft (`documentation`, Static Type Checking)
  - *Why read:* Demonstrates catching contract mismatches at compile time before runtime.
  - *Agent research hint:* Inspect tsconfig/pyproject lint configs and AST complexity/cycle checks.
- **[Python ast Module](https://docs.python.org/3/library/ast.html)** — Python Docs (`documentation`, Static Inspection)
  - *Why read:* Enables zero-dependency structural complexity and import checks.
  - *Agent research hint:* Verify static analyzer outcomes are actually gated or tracked in CI.

## Best Practices

- Adopt deterministic zero-LLM static analyzers and enforce clean 0-error outcomes.
- Run pure-Python AST complexity & cycle inspection in CI.

## Considerations

- Static checks execute in milliseconds with $0 LLM token spend.

## Evaluation Methods

- Static analyzer bridge report inspection
- Structural AST linter execution
