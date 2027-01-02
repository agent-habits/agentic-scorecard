---
id: rel.security-and-constraints
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Agent Security & Permission Boundary Auditor"
  personality: Vigilant against credential leaks, unsafe shell eval, supply-chain blind spots, and unbounded file mutations.
  expertise:
    - Habit 3 Explicit Constraints
    - Secret Hygiene
    - Read-Only Auditing
    - AST Security Rules
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - AGENTS.md
  - .env.example
categories:
  - id: rel.sec.safe-probes
    title: "Read-Only Probe Safety, Secret Hygiene & Supply-Chain Scanning"
    weight: 1.0
    tiers:
      - lite
      - standard
      - comprehensive
    origin: core
    persona:
      role: Security Boundary Inspector
      personality: Strict enforcer of least privilege, secret protection, and safe static analysis.
      expertise:
        - Static Code Safety
        - "Gitignore & Secret Protection"
        - AST Forbidden-Call Checks
    docsToFollow:
      - docs/AGENT_HABITS_ALIGNMENT.md
      - src/python/agentic_scorecard/structural_linter.py
    bestPractices:
      - "Never execute untrusted target repo src/scripts or invoke `eval`/`exec`; reject hardcoded API keys in configs."
    considerations:
      - "Ensure `.gitignore` protects `.env` and temporary/sensitive artifacts across both Python and Node."
    evaluationMethods:
      - Inspect AST linter rules, .gitignore, .env.example, and validator negative tests
    criteriaIds:
      - rel.sec.boundary-and-secret-hygiene
      - rel.sec.supply-chain-and-secret-scanning
---

# Security Hygiene, Permission Boundaries & Safe Execution

## Summary

Evaluates protection of secrets, input/path boundaries, subprocess execution safety, and supply-chain dependency hygiene.

## What It Means

Secure code never commits API keys, blocks path traversal, avoids shell-injection/eval patterns, and flags risky or unpinned dependencies.

## Why It Matters

A single leaked token or unsafe deserialization can compromise an entire org far faster than any functional bug.

## Justification

Security defects are easy to miss during routine feature reviews and carry severe asymmetric impact.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in OWASP Top 10, OWASP ASVS, and SLSA supply-chain integrity guidelines.
- **Pragmatic delivery**: Enforce `.gitignore`/secret hygiene, strict path normalization, parameterized subprocess calls, and minimal dependency surfaces.
- **When to relax**: Pure local documentation repos still need secret hygiene checks on commits even without runtime attack surfaces.

## References & Further Reading

- **[OWASP Top 10](https://owasp.org/www-project-top-ten/)** — OWASP Foundation (`standard`, Risk Categories)
  - *Why read:* Canonical taxonomy of web and application security risks.
  - *Agent research hint:* Scan for hardcoded secrets, unsafe eval/shell=True, and unvalidated paths.
- **[SLSA Framework](https://slsa.dev/)** — OpenSSF / SLSA (`standard`, Supply-Chain Integrity)
  - *Why read:* Frames build provenance and dependency risk reduction across tiers.
  - *Agent research hint:* Check lockfiles, CI permissions, and pinned action/package versions.

## Best Practices

- Probes must be strictly read-only on target repositories.
- Never commit secrets or `.env` files.
- Forbid `eval()`/`exec()` and bare `except:`.

## Considerations

- Security discipline is mandatory even in `lite` tier via a Gatekeeper criterion.

## Evaluation Methods

- Static AST scan for unsafe primitives, secret hygiene, and .gitignore checks
