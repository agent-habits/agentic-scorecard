---
trigger: always_on
description: Enforces Human-Led Process, Multi-Dimensional Pre-PR Scoring Gates, and Scoped Module Discipline in agentic-scorecard.
---

# Agentic Scorecard Workspace Governance Rule

1. **Branch-First, PR-Only `main` Protection**:
   - **Never push directly to `main`.** Always create a dedicated branch (`feat/<slug>`, `fix/<slug>`, `docs/<slug>`, `chore/<slug>`) for all development work and merge into `main` exclusively through a Pull Request with passing CI checks (`.github/branch-protection-ruleset.json`).
2. **Human-Led Traceability**:
   - Trace architectural decisions, evaluation rules, and changes via GitHub Issues/PRs, `docs/FRAMEWORK_ARCHITECTURE.md`, `docs/EVALUATION_PLAN_LOCK.md`, and `agentic-scorecard.config.json`.
3. **Multi-Dimensional Collateral Impact Check**:
   - When implementing a feature task, always run `npm run score:self` (or `node src/node/bin/agentic-scorecard.mjs --mode ticket-intent --ticket <TASK-ID>`) to verify that adding the feature did not introduce collateral detractors in `security`, `reliability`, `engineering-design` (SRP file bounds `<= 350` lines), or `quality`.
4. **Scoped Subdirectory Respect & Frontend Build Policy**:
   - Honor component scopes in `agentic-scorecard.config.json` and local `.repo-score.json` bounds (`<= 320` lines for core engine modules under `src/python/agentic_scorecard/` and `src/node/core/`, `<= 350` lines for `src/portal/app/src/**/*.{ts,tsx}`).
   - Runtime packages remain zero-dependency; `src/portal/app/package.json` may hold build/test `devDependencies` (`dependencies: {}`) producing committed `src/portal/dist/` with zero CDN references.
5. **Pre-Commit & Pre-PR Gate**:
   - Run `PYTHONPATH=src/python python -m agentic_scorecard --lint-structure --check`, `PYTHONPATH=src/python python -m agentic_scorecard --lint-rubrics --check`, `npm test`, `npm run score:self`, and `npm run validate:drift` before every commit and PR.
6. **Docs & Site Screenshot Refresh on Major/Minor Changes**:
   - Whenever a major or minor UX or feature change is shipped, run `npm run capture:screenshots` to regenerate all `docs/assets/screenshots/*.png` files using sanitized public-safe fixtures and commit the refreshed images alongside the docs update.
