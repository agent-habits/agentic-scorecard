---
id: rel.sec.boundary-and-secret-hygiene
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: true
minRequiredScore: 8.5
evidenceSource: internal-repo
probeId: "probe:security-hygiene"
component: security-boundaries
tierEvaluation:
  lite: "Verifies `.gitignore`, `.env` exclusion, and presence of explicit Habit 3 constraints in `AGENTS.md`."
  standard: "Verifies read-only probes, `.gitignore` + `.env.example` secret separation, and validator rejection of hardcoded API keys."
  comprehensive: "Audits pure-Python AST ban on `eval()`/`exec()`/`except:`, read-only target scanning, `.env` secret isolation, and explicit AGENTS.md permission boundaries."
persona:
  role: "Security & Constraint Gatekeeper"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Habit 3 Explicit Constraints
    - Safe Static Analysis
    - Secret Isolation
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - AGENTS.md
  - .env.example
industryStandards:
  - Principle of Least Privilege (PoLP)
  - OWASP Secrets Management Cheat Sheet
  - Static Untrusted-Repo Sandboxing
slotAnchors:
  msp: "No secrets committed to repository; `.gitignore` configured."
  benchmark: "Read-only probes, `.env` secret isolation, and documented permission rules enforced in tests."
  aaa: "100% read-only deterministic probes, AST ban on `eval`/`exec`, `.env` secret rejection tests, explicit Habit 3 constraints, and zero secret exposure."
  low: Scoring script executes arbitrary code from untrusted repos or commits plain-text API keys in config JSON.
  high: "Pure read-only AST/filesystem probes + `.env.example` + automated hardcoded-secret rejection in unit tests."
---

# Secret Hygiene, Permission Boundaries & Safe Defaults

## Summary

Protects repository secrets, prevents path traversal and unsafe eval/shell execution, and validates untrusted external inputs strictly.

## What It Means

Good: `.env` is git-ignored, subprocess calls avoid `shell=True`, paths resolve inside allowed roots, and zero tokens appear in source. Bad: committed API keys or raw user strings passed to `os.system`.

## Why It Matters

Prevents catastrophic credential leaks and arbitrary code execution vulnerabilities.

## Justification

Static secret and boundary checks are cheap, deterministic, and block the highest-impact security failures before commit.

## Perspectives & Trade-offs

- **Canonical origin**: Based on OWASP ASVS (Access Control, Validation, Configuration) and CWE-22/CWE-78/CWE-798.
- **Pragmatic delivery**: Keep `.env.example` placeholder-only, resolve paths canonically, and scan diffs automatically before push.
- **When to relax**: Never relax secret hygiene; even local throwaway prototypes should keep real API keys out of git history.

## References & Further Reading

- **[OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)** — OWASP Foundation (`standard`, V5 Validation & V14 Config)
  - *Why read:* Concrete verification checklist for input boundaries and secret safety.
  - *Agent research hint:* Scan for credentials, unsafe eval/exec/shell calls, and unvalidated path joins.
- **[CWE-78: OS Command Injection](https://cwe.mitre.org/data/definitions/78.html)** — MITRE (`standard`, Mitigations)
  - *Why read:* Explains why argument lists and strict allowlists beat shell string interpolation.
  - *Agent research hint:* Inspect subprocess invocations and path handling across CLI and server routes.

## Best Practices

- Keep probes 100% deterministic and read-only; zero hardcoded credentials or unsafe `eval()`/`exec()`.

## Considerations

- Verify explicit constraints in `AGENTS.md`, `rules/AGENTS.md`, and CI workflows.

## Evaluation Methods

- Scan source files via AST linter for unsafe calls/secrets and verify `.gitignore`/`.env.example`.

## Improvement Playbook

- Step 1: Prohibit shell execution of target repo build src/scripts inside static probes
- Step 2: Ban `eval`, `exec`, and bare `except:` across analysis code
- Step 3: Validate dotenv loaders and configs against committed secret patterns in unit tests
