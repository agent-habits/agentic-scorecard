# `src/portal/` — Agentic Scorecard Governance Console

The local Governance Console (`http://127.0.0.1:8765/`) is an independently governed sub-project of **`Agentic Scorecard`** (see [`DESIGN.md`](DESIGN.md), [`ROADMAP.md`](ROADMAP.md), and [`docs/BRAND_IDENTITY.md`](../../docs/BRAND_IDENTITY.md)).

## Quickstart

Launch the default Governance Console (`next`, built from `src/portal/dist/`) on Windows, macOS, or Linux:

```text
python scorecard.py --serve-portal . --port 8765
```

Check API v1 health and active portal mode:

```text
GET http://127.0.0.1:8765/api/v1/health
```

> **Deprecation note**: `--portal legacy` remains available temporarily during the one-release transition window and emits a deprecation notice on startup.

## Development & Verification (`src/portal/app/`)

```text
cd src/portal/app
npm ci
npm test
npm run build
npm run test:e2e
```

* `npm run build` runs TypeScript typechecking, Vite production build into committed `src/portal/dist/`, LF normalization, and bundle-budget/zero-CDN verification (`JS <= 120 KB gz`, `CSS <= 30 KB gz`, `fonts <= 250 KB`, `0` CDN hits).
* `npm run test:e2e` runs the Playwright 5-state fixture suite and `@axe-core/playwright` (`0` serious/critical violations across 10 routes x Console/Paper themes x desktop/mobile).

## Architecture

* **Frontend App (`src/portal/app/` -> `src/portal/dist/`)**: Vite + Preact + TypeScript (`dependencies: {}`, dev-only build/test toolchain), vendored IBM Plex & Source Serif 4 WOFF2 fonts, Console/Paper design tokens.
* **API v1 & HTTP Runtime**: `src/python/agentic_scorecard/portal_server.py`, `api_v1.py`, `api_v1_views.py`, `findings.py`, `finding_state.py`, `verdicts.py`, and `scan_manager.py` (phases, cancel, SSE stream).
* **API Schemas**: Draft 2020-12 JSON Schemas in `src/portal/api-schema/`.
* **Honest Evidence Auditor**: `src/python/agentic_scorecard/portal_auditor.py` and `ui_auditor.py`.

## Primary Routes

1. **Overview (`/`)**: Verdict strip, portfolio table with score meters & sparklines, discipline heatmap, and top findings.
2. **Findings (`/findings`, `/findings/:id`)**: Faceted queue, priority sorting, bulk exports, and triage actions.
3. **Repositories (`/repos`, `/repos/new`, `/repos/:repo`)**: Onboarding plus 6-tab detail (Summary, Scorecard tree, Findings, Components, History & Run diff, Config diff editor).
4. **Scans (`/scans`, `/scans/:id`)**: Live SSE phase timeline, logs, and cancel.
5. **Gates (`/gates`, `/gates/:id`)**: Live-vs-saved PR gate evaluation and Markdown copy.
6. **Policy (`/policy`, `/policy/criteria/:criterionId`)**: Registry catalog, tier selector, and anchor ladder.
7. **Agent Habits (`/habits`, `/habits/:habitId`)**: Seven Agent Habits lens with operational-data states and `agent-habits.github.io` attribution.
8. **Settings (`/settings`, `/settings/:section`)**: Providers, workspaces, integrations catalog, on-demand offline ZIP export, and diagnostics.

## Keyboard Shortcuts

* `Ctrl+K` / `Cmd+K`: Open Command Palette.
* `Esc`: Close Command Palette, drawer, or modal.
