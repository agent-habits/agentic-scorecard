# Agent Operating Guidelines — `Agentic Scorecard`

> **Organization:** [Agent Habits (`agent-habits`)](https://agent-habits.github.io)
> **Repository:** `agent-habits/agentic-scorecard`
> **Target Audience:** All AI Coding Assistants, Evaluator Subagents & Human Maintainers
> **Self-Governance Contract:** This repository is continuously graded against its own **Comprehensive Rubric (`enterprise-strict`)** and MUST maintain a passing calibrated gate ($\ge 6.50 / 10.00$, zero regressions) and pass all **Structural Discipline & E2E CI Tests** at all times.

---

## 1. Core Operating Principles

### A. Human-Led Process, "First We Record, Then We Operate" & Governance Traceability

* **Branch-First, PR-Only `main` Policy**: **NEVER push directly to `main`.** All features, bug fixes, rubric updates, and documentation changes MUST be developed on a dedicated branch (`feat/<slug>`, `fix/<slug>`, `docs/<slug>`, `refactor/<slug>`, `chore/<slug>`) and merged into `main` exclusively via Pull Request after all required CI checks pass (enforced via [`.github/branch-protection-ruleset.json`](.github/branch-protection-ruleset.json)).
* **Architectural & Proposal Traceability**: Contributors trace changes to GitHub Issues/PRs, [docs/FRAMEWORK_ARCHITECTURE.md](docs/FRAMEWORK_ARCHITECTURE.md), [docs/EVALUATION_PLAN_LOCK.md](docs/EVALUATION_PLAN_LOCK.md), and [CONTRIBUTING.md](CONTRIBUTING.md).
* **Atomic Commits & CI Validation**: Develop work in small, single-purpose atomic commits. Automated CI verifies code behavior, schema/plan-lock integrity, and SRP file bounds.

### B. Human-Above-the-Loop Governance & The 7 Agent Habits

* Every design choice, schema, probe, and report in `Agentic Scorecard` must embody the **[Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)**:
  1. **Clearly Bounded Role**: Maintain distinct 4-level personas (`Discipline → Domain → Category → Criterion`).
  2. **Embedded in Workflows**: Ensure all evaluations run deterministically via CLI (`npm run score:self`) and CI (`.github/workflows/ci.yml`).
  3. **Explicit Constraints**: Enforce Gatekeepers, hard score ceilings, and schema contracts.
  4. **Defers Irreversibility**: Block regressions and escalate gatekeeper failures to the human governor.
  5. **Optimizes for System Outcomes**: Balance all macro disciplines rather than gaming a single metric.
  6. **Progress Through Structure**: Use calibrated 1–10 behavioral rubrics with concrete slot expectations and examples.
  7. **Visible Accountability**: Every criterion evaluation must include clickable `evidence`, explicit `detractors`, and actionable `nextSteps`.

### C. Orthogonal Depth vs. Selectable Disciplines

* **Depth (`--profile lite | standard | comprehensive`)** controls *how deeply* each selected domain is evaluated.
* **Scope (`--disciplines <ids>` / `--domains <ids>`)** lets users freely select which Disciplines and Domains to evaluate across Software Engineering, Product, Financial, UX, Gameplay, Game Development, Narrative Writing, Artistic/Audiovisual, Scientific Methodology, and Academic Scholarship ([`docs/DISCIPLINE_AND_DOMAIN_CATALOG.md`](docs/DISCIPLINE_AND_DOMAIN_CATALOG.md)).

### D. Dual-Layer Adversarial Thinking & SDLC Prioritization

* **Adversarial Scrutiny on the Repo AND the Scoring Itself**: Use `src/node/core/adversarial-auditor.mjs` (`--adversarial-prompt <criterionId>`) to challenge any Discipline Chair's score and justification (*"How did you get to this score? Show verifiable evidence and counter-evidence"*).
* **SDLC & Risk-Weighted Prioritization**: Use `src/node/core/prioritization-engine.mjs` (`--sdlc <stage>`) to prioritize Next Steps by composite Priority Index ($P$), weighting Security, Reliability, Gatekeepers, sub-MSP Maturity Deficits, and SDLC phases ahead of cosmetic polish.

### E. Primary Language Choice (Python) & Zero-Bloat SOLID Purity ([Architecture](docs/FRAMEWORK_ARCHITECTURE.md))

* **Python is the Primary Language of Choice**: By architectural decision, **Python (`>= 3.9`, `src/python/agentic_scorecard/*.py` and `tests/python/test_repo_scoring.py`)** is the primary language and canonical native implementation of `Agentic Scorecard`, with Node.js/`npm` (`src/node/`) maintained as a synchronized polyglot companion package.
* **Zero External Runtime Dependencies**: Both the primary Python engine (`src/python/agentic_scorecard/`) and companion Node.js engine (`src/node/`) execute using 100% standard library modules with zero third-party runtime dependencies. The Governance Console UI toolchain in `src/portal/app/package.json` may declare `devDependencies` (Vite, Preact, TypeScript, Vitest, Playwright, `@axe-core/playwright`) solely for build and verification, keeping `dependencies: {}` and producing the committed zero-runtime-dep bundle in `src/portal/dist/`.
* **Single Responsibility Principle (SRP)**:
  * **Core engine modules (`src/python/agentic_scorecard/*.py` and `src/node/core/*.mjs`)**: $\le 320$ lines.
  * **Portal TypeScript/TSX modules (`src/portal/app/src/**/*.{ts,tsx}`) and general modules repo-wide**: $\le 350$ lines (hard ceiling: $600$ lines). `src/portal/dist/` is generated build output and exempt from line caps.

### F. Mandatory Verification & Self-Scoring Dogfooding

Before concluding any task or opening a PR, agents MUST run and pass:

1. `python -m unittest discover -s tests/python -v` & `python -m agentic_scorecard --lint-structure --check` — Runs Native Python tests, AST linting, and doc scalability checks (`0` violations).
2. `python -m agentic_scorecard --target . --profile comprehensive --check --min-score 6.5` (or `npm run score:python`) — Verifies the Native Python self-scoring gate.
3. `npm test` & `npm run score:self` & `npm run validate:drift` — Verifies all 17 polyglot test suites, 4-way version sync (`pyproject.toml`, `src/python/agentic_scorecard/__init__.py`, `package.json`, `src/node/core/version.mjs`), and report artifacts.
4. `npm run capture:screenshots` — On every major or minor UX/feature change, refresh all `docs/assets/screenshots/*.png` assets via Playwright using sanitized public-safe fixtures so `docs/site/` and `README.md` stay visually synchronized with the live Governance Console.
