# Contributing to `Agentic Scorecard` (`agentic-scorecard`)

Thank you for your interest in contributing to **Agentic Scorecard** (`@agent-habits/agentic-scorecard`), part of the **[Agent Habits (`agent-habits`)](https://agent-habits.github.io)** organization.

This project provides a structured, 4-level hierarchical governance and scoring framework (`Discipline → Domain → Category → Criterion`) enabling **Human-Above-the-Loop** oversight for agentic software development and multi-industry repositories.

Please review our [Code of Conduct](CODE_OF_CONDUCT.md) and [Security Policy](SECURITY.md) before opening an issue or Pull Request.

---

## 1. What Contributions Are Welcome

We actively welcome contributions in the following areas:

* **New Domain & Category Rubric Packs**: Well-calibrated 1–10 YAML rubrics under `rubrics/disciplines/` (`lite`, `standard`, `comprehensive`, or custom industry packs).
* **Deterministic Probes & Static Analyzers**: Fast, zero-dependency, read-only probes in `src/python/agentic_scorecard/` and `src/node/probes/` that ground rubric evaluations in measurable truth.
* **Real-World Case Studies & Examples**: Example configurations in `examples/` showing how `Agentic Scorecard` governs real projects.
* **Command Center Portal UX (`src/portal/`)**: Zero-CDN visualizations, telemetry cards, and accessibility improvements.
* **Calibration Refinements**: Improvements to 1–10 slot descriptions that reduce ambiguity and prevent LLM score inflation.

---

## 2. Branching & Pull Request Policy (`main` Protection)

`main` is protected against direct pushes, force pushes, and deletion (see [`.github/branch-protection-ruleset.json`](.github/branch-protection-ruleset.json)):

1. **Always Branch From `main`**: Create a dedicated branch for every feature, fix, rubric change, or docs update (`feat/<slug>`, `fix/<slug>`, `docs/<slug>`, `refactor/<slug>`, `test/<slug>`).
2. **Pull Requests Only**: Never push directly to `main`. Open a Pull Request targeting `main` and resolve all review threads.
3. **Required CI Checks**: Both CI gates in [`.github/workflows/ci.yml`](.github/workflows/ci.yml) (`PR-to-Main Python Structure, Size & AST Lint Gate` and `Polyglot Tests, Drift Audit, S-Tier Self-Score & Downloadable Artifacts`) must pass before merge.

> **Maintainers:** Import [`.github/branch-protection-ruleset.json`](.github/branch-protection-ruleset.json) via **GitHub Settings → Rules → Rulesets → Import a ruleset** (or `gh api --method POST repos/agent-habits/agentic-scorecard/rulesets --input .github/branch-protection-ruleset.json`).

---

## 3. Contribution Standards & Verification Gates

Because `Agentic Scorecard` grades itself against its own rubric, every Pull Request must satisfy zero-dependency purity, structural line bounds, and automated verification:

1. **Follow Atomic Commit Discipline**: Keep commits small, single-purpose, and prefixed with conventional commit types (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`).
2. **Respect Zero-Dependency & SRP Line Ceilings**:
   * **Zero external runtime dependencies**: Python core (`src/python/agentic_scorecard/`) uses Python `>= 3.9` stdlib only; Node companion (`src/`) uses Node `>= 18` built-ins only.
   * **Core module line limit**: `<= 320` lines for `src/python/agentic_scorecard/*.py` and `src/node/core/*.mjs` (`<= 350` lines general modules).
3. **Validate Single-Source Markdown Rubrics & Plan Locks**: If editing `rubrics/disciplines/` (including adding criteria, expanding a `maturityStatus: stub` discipline, or tuning parameter defaults), validate readability and refresh manifests/locks:
   ```bash
   PYTHONPATH=src/python python -m agentic_scorecard --lint-rubrics --check
   PYTHONPATH=src/python python -m agentic_scorecard --human-readability
   PYTHONPATH=src/python python -m agentic_scorecard --compile-rubrics
   PYTHONPATH=src/python python -m agentic_scorecard --lock-plan --profile comprehensive
   ```

4. **Run the Full Verification Suite**:
   ```bash
   PYTHONPATH=src/python python -m agentic_scorecard --lint-structure --check
   PYTHONPATH=src/python python -m agentic_scorecard --lint-rubrics --check
   PYTHONPATH=src/python python -m unittest discover -s tests/python -v
   PYTHONPATH=src/python python -m agentic_scorecard --audit-plan rubrics/evaluation-plan.lock.yaml
   npm test
   npm run validate:drift
   ```

---

## 4. Pull Request Checklist

When opening a Pull Request (see [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)), please include:

* **Summary**: Clear description of what changed and why.
* **Related Issue / Discussion**: Link to the motivating GitHub issue or rubric proposal.
* **Related Agent Habit(s)**: Which of the [Seven Habits](https://agent-habits.github.io/habits/) this change strengthens.
* **Verification Output**: Confirmation that Python lint/unit tests, `npm test`, `npm run validate:drift`, and `--audit-plan` pass with zero secrets or workstation-local paths.

---

## 5. Maintainer & License

Created and curated by **Inbar Rose** (<https://inbarrose.com>).
By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).
