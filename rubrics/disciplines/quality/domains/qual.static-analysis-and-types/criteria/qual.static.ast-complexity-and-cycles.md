---
id: qual.static.ast-complexity-and-cycles
weight: 0.9
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ast-complexity-and-cycles"
component: structural-ast-linter
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Runs pure-Python `ast.walk` McCabe cyclomatic complexity and module dependency cycle detection across `src/python/agentic_scorecard/`, penalizing overly branchy functions (> 20 complexity) honestly."
persona:
  role: "AST Complexity & Architecture Graph Auditor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - McCabe Cyclomatic Complexity
    - Directed Acyclic Module Graphs
    - AST Static Analysis
docsToFollow:
  - src/python/agentic_scorecard/structural_linter.py
  - docs/FRAMEWORK_ARCHITECTURE.md
slotAnchors:
  msp: "Syntax-valid AST with zero dynamic `eval()`/`exec()` or bare `except:` blocks."
  benchmark: Zero circular module imports and automated AST cyclomatic complexity reporting in CI.
  aaa: "Zero module import cycles AND 100% of Python and JS/TS functions bounded at <= 20 McCabe cyclomatic complexity with ESM graph parity."
  low: Tangled circular imports and 200-branch monolith functions undetected by line-count checks.
  high: Zero Python module import cycles + per-function AST complexity metrics identifying refactoring targets cleanly.
---

# Native AST Cyclomatic Complexity & Import-Cycle Hygiene

## Summary

Evaluates native ast cyclomatic complexity & import-cycle hygiene within Static Code Analyzers & AST Inspection (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Zero circular module imports and automated AST cyclomatic complexity reporting in CI. Weak posture looks like: Tangled circular imports and 200-branch monolith functions undetected by line-count checks.

## Why It Matters

Meeting this bar strengthens static code analyzers & ast inspection outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because native ast cyclomatic complexity & import-cycle hygiene represents a distinct, verifiable capability inside Quality, Testing & Verification that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in McCabe Cyclomatic Complexity Thresholds, Martin Acyclic Dependencies Principle (ADP).
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Maintain 0 circular imports across internal modules and refactor functions exceeding complexity 20.
- **When to relax**: Apply proportionally — Surface empirical high-complexity hotspots rather than raising limits artificially.

## References & Further Reading

- **[Software Engineering at Google — Testing Overview](https://abseil.io/resources/swe-book/html/ch11.html)** — Titus Winters, Tom Manshreck, Hyrum Wright (`book`, Ch. 11 Testing Overview)
  - *Why read:* Explains test sizes, flakiness budgets, and why testing public behavior beats brittle internal assertions.
  - *Agent research hint:* Evaluate `qual.static.ast-complexity-and-cycles` (internal-repo) against: Zero circular module imports and automated AST cyclomatic complexity reporting in CI.
- **[DORA Capability: Continuous Integration](https://dora.dev/capabilities/continuous-integration/)** — Google Cloud / DORA (`guide`, Research & Capabilities)
  - *Why read:* Links automated build/test feedback loops directly to software delivery stability and speed.
  - *Agent research hint:* Verify every pull request triggers fast deterministic checks and that failures block bad merges.

## Best Practices

- Maintain 0 circular imports across internal modules and refactor functions exceeding complexity 20.

## Considerations

- Surface empirical high-complexity hotspots rather than raising limits artificially.

## Evaluation Methods

- Run `analyze_python_complexity_and_cycles()` and inspect cycle and complexity findings.

## Improvement Playbook

- Step 1: Build directed module import graph via `ast.parse` and assert 0 cycles
- Step 2: Measure branch count per function and flag hotspots > complexity 15
- Step 3: Refactor high-complexity hubs into cohesive helper functions
