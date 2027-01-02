---
id: sec.appsec.owasp-asvs-and-input-validation
weight: 1.1
origin: extended
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 7.0
evidenceSource: internal-repo
probeId: "probe:industry.sec.appsec"
tierEvaluation:
  lite: "Verifies `.gitignore`, `SECURITY.md`, and zero unsafe `eval`/`exec`/`shell=True` calls."
  standard: Verifies typed request schemas and negative malformed-input security tests.
  comprehensive: Verifies fuzz/injection regression suites and automated SAST CI enforcement.
persona:
  role: "Injection & Schema Defense Judge"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - OWASP ASVS V5
    - Injection Prevention
docsToFollow:
  - SECURITY.md
slotAnchors:
  msp: Zero hardcoded secrets tracked and basic input checks present.
  benchmark: Typed schema validation on entrypoints paired with passing negative boundary tests.
  aaa: Zero SAST findings, automated fuzz/injection tests in CI, and strict CSP/TLS defaults.
  low: "Raw `eval()`/`shell=True` usage or `.env` committed to Git."
  high: Zero-shell subprocess arrays + strict schema validation + Semgrep/CodeQL CI gate.
---

# Input Validation, Injection Defense & Safe Execution

## Summary

Evaluates input validation, injection defense & safe execution within Application & Authorization Integrity (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Typed schema validation on entrypoints paired with passing negative boundary tests. Weak posture looks like: Raw `eval()`/`shell=True` usage or `.env` committed to Git.

## Why It Matters

Meeting this bar strengthens application & authorization integrity outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because input validation, injection defense & safe execution represents a distinct, verifiable capability inside Security, AppSec & Supply-Chain Governance that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in OWASP ASVS V5, CWE-78 / CWE-89 / CWE-94 Mitigation.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Never pass unvalidated user/LLM strings into shell, SQL, or template engines.
- **When to relax**: Apply proportionally — Distinguish static documentation repos from networked runtimes.

## References & Further Reading

- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, Application Security Verification)
  - *Why read:* Authoritative verification baseline organized by application risk level.
  - *Agent research hint:* Evaluate `sec.appsec.owasp-asvs-and-input-validation` (internal-repo) against: Typed schema validation on entrypoints paired with passing negative boundary tests.
- **[NIST SSDF (SP 800-218)](https://csrc.nist.gov/publications/detail/sp/800-218/final)** — NIST (`standard`, Secure Software Development)
  - *Why read:* Industry-standard practices for embedding security throughout the SDLC.
  - *Agent research hint:* Check CI security workflows, lockfiles, SECURITY.md, and vulnerability reporting.

## Best Practices

- Never pass unvalidated user/LLM strings into shell, SQL, or template engines.

## Considerations

- Distinguish static documentation repos from networked runtimes.

## Evaluation Methods

- AST call inspection & negative test density check

## Improvement Playbook

- 1) Ban `shell=True`, `eval()`, `exec()` in linters
- 2) Enforce Pydantic/Zod/JSON-Schema validation on all inputs
- 3) Add negative injection tests

## Action Item Templates

- Add parameterized malformed-input + injection security tests in `tests/`

## Agent Instructions

Identify any dynamic execution or unvalidated boundary and write the exact schema/test patch needed.
