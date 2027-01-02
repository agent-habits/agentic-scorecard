---
id: eng.cs.parser-and-boundary-grammar-safety
weight: 0.9
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
probeId: probe:eng.cs.parser-and-boundary-grammar-safety
docsToFollow:
  - AGENTS.md
  - rubrics/source/RUBRIC_FORMAT_SPEC.md
parameters:
  - key: maxInputPayloadKb
    label: Max parsed input payload size
    default: 2048
    unit: KB
    min: 64
    max: 51200
    step: 64
    rationale: Explicit input size limits protect parsers from runaway memory and catastrophic regex backtracking on malformed or adversarial inputs.
industryStandards:
  - Stanford CS143 Compilers
  - OWASP Input Validation Cheat Sheet
persona:
  role: "Parser Discipline & Boundary Grammar Safety Reviewer"
  personality: "Evidence-driven, anti-inflationary, and constructive."
  expertise:
    - "Parser Discipline & Boundary Grammar Safety"
    - "Governance Verification"
tierEvaluation:
  lite: "Omitted in lite tier."
  standard: "Omitted in standard tier unless explicitly selected."
  comprehensive: "Audits Parser Discipline & Boundary Grammar Safety against verifiable repository artifacts, syllabus standards, and calibrated rank-guide expectations."
---

# Parser Discipline & Boundary Grammar Safety

## Summary

Evaluates whether untrusted text, YAML, Markdown, JSON, CSV, and CLI inputs are parsed by structured grammars with explicit validation, escaping, and bounded complexity.

## What It Means

Boundary inputs flow through real tokenizers/parsers or strict allowlists instead of brittle string concatenation, `eval`, or unbounded nested regular expressions.

## Why It Matters

Ad-hoc string parsing invites silent data corruption, injection bugs, and catastrophic backtracking vulnerabilities that break both users and coding agents.

## Justification

Derived from Stanford CS143 Compilers and OWASP input validation guidance: explicit grammar boundaries prevent untrusted data from ever becoming executable instructions.

## Perspectives & Trade-offs

- **Security & precision**: Prefer simple explicit state-machine parsers and schema checks over clever regexes or dynamic code evaluation.
- **Zero-bloat balance**: For constrained internal formats, compact stdlib parsers are ideal when backed by positive and negative round-trip tests.

## References & Further Reading

- **[Stanford CS143: Compilers](https://web.stanford.edu/class/cs143/)** — Stanford University (`course`, Lexing, Parsing & Syntax Errors)
  - *Why read:* Clarifies the separation between lexical scanning, grammar parsing, and semantic validation.
  - *Agent research hint:* Look for `eval`, `exec`, unsafe deserializers, or regexes parsing nested markup/code.
- **[OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)** — OWASP Foundation (`guide`, Allowlisting & Syntactic Validation)
  - *Why read:* Practical guidance for validating untrusted strings, paths, and numbers at system edges.
  - *Agent research hint:* Verify HTML/YAML/CSV exporters escape special characters and reject malformed payloads cleanly.

## Improvement Playbook

- Step 1: Replace ad-hoc string slicing or unsafe loaders with explicit grammar/stdlib parsers.
- Step 2: Add negative tests for malformed inputs, path traversal, escaping, and oversized payloads.
- Step 3: Enforce clear actionable syntax errors reporting line numbers and recovery hints.

## 1-10 Enablement Guide

- **1**: Uses dynamic evaluation or unchecked string splitting on external input.
- **3**: Uses standard parsers in some paths, with ad-hoc regexes remaining at boundaries.
- **5**: Structured parsers handle external inputs with basic error handling and escaping. | *Evidence:* Parser modules and escaping helpers tested on valid inputs. | *How-to:* Remove remaining unsafe string interpolation on external fields.
- **7**: Strict validation, bounded sizes, and negative malformed-input tests cover key edges. | *Evidence:* Round-trip and negative parser test suites. | *How-to:* Add fuzz/edge tests for unicode, quoting, and nesting limits.
- **9**: Line-numbered diagnostics and parity tests guard every format boundary. | *Evidence:* Cross-runtime parser parity tests and strict fuzz checks. | *How-to:* Document formal grammar rules alongside parser code.
- **10**: Formally specified grammars with zero unsafe parsing paths and full adversarial test coverage.

## Best Practices

- Document explicit expectations and evidence sources for `eng.cs.parser-and-boundary-grammar-safety`.

## Considerations

- Apply checks proportionally to repository risk, scale, and opted-in discipline scope.

## Evaluation Methods

- Structured repository inspection (`deterministic-no-llm`).
