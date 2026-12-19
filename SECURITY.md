# Security Policy — `Agentic Scorecard` (`agentic-scorecard`)

## Supported Versions

| Version | Supported |
|:--- |:---: |
| `1.x` (`main`) | Yes |
| `< 1.0` | No |

---

## Core Security Guarantees

1. **Read-Only Repository Probes**: Static probes and AST analyzers inspect target files strictly read-only without executing evaluated target code (`eval()` / `exec()` and bare `except:` are disallowed by `structural_linter.py` and verified in CI).
2. **Local-First & Explicit Opt-In Model Endpoints**: Zero telemetry is sent externally by default (`--no-llm` / `--static-only`). Live LLM evaluation occurs only when explicitly enabled (`--llm-live` or `--llm-config`), using local Ollama or user-configured endpoints.
3. **Secret & Local Workspace Hygiene**:
   - `.env` is strictly git-ignored (`tests/node/dotenv-and-live-endpoint-compatibility.test.mjs`).
   - Target repository caches and SQLite run histories live in `<target>/.repo-scoring/`, excluded from source scoring and ignored by Git.
   - Structural and static gates enforce zero committed secrets, keys, or workstation-local paths in PR checks.

---

## Reporting a Vulnerability

Please **do not open a public GitHub issue** for suspected security vulnerabilities.

Instead, report vulnerabilities privately through one of these channels:

1. GitHub Security Advisories (**Security → Advisories → Report a vulnerability**) on this repository.
2. Direct maintainer contact via <https://inbarrose.com>.

Please include:

* A description of the vulnerability and potential impact (for example, probe execution escape, secret leakage in reports/exports, or path traversal in src/portal endpoints).
* Minimal reproduction steps or proof-of-concept inputs.

You can expect an initial acknowledgment within **72 hours** and coordinated disclosure once a fix is verified.
