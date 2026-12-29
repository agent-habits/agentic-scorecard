# Governance Console Design System & Architecture (`src/portal/`)

The local **Agentic Scorecard Governance Console** (`http://127.0.0.1:8765/`) is built with **Vite + Preact + TypeScript** (`src/portal/app/`) and committed as a zero-CDN, zero-runtime-dependency static bundle in `src/portal/dist/`. The Python HTTP server (`src/python/agentic_scorecard/portal_server.py`) serves `dist/` directly alongside the versioned `/api/v1/*` JSON API.

## 1. Visual Identity & Tokens (`Console` & `Paper`)

Tokens live in [`app/src/styles/tokens.css`](app/src/styles/tokens.css) and align with the Agent Habits ecosystem palette:

| Token | Console (dark, default) | Paper (light) | Role |
| :--- | :--- | :--- | :--- |
| `--bg` | `#111111` | `#fcfcfa` | Page ground |
| `--surface` | `#1a1a19` | `#ffffff` | Panels, rail, cards |
| `--surface-2` | `#242423` | `#f3f3ef` | Inset controls, zebra rows |
| `--rule` | `#2e2e2c` | `#d9d9d2` | Hairline borders |
| `--ink` / `--ink-2` / `--ink-3` | `#ecebe6` / `#c9c8c1` / `#a09f97` | `#141414` / `#333331` / `#6b6b66` | Typography hierarchy |
| `--seal` | `#d9727f` | `#8a1c2e` | Brand accent only |
| `--pass` / `--advisory` / `--hold` / `--block` | `#57ab5a` / `#6cb6ff` / `#d4a72c` / `#f47067` | `#1a7f37` / `#0969da` / `#9a6700` / `#cf222e` | Semantic posture status |

Typography uses vendored Latin WOFF2 files (OFL licensed, zero external CDN requests): **IBM Plex Sans** (UI), **IBM Plex Mono** (tabular scores, IDs, paths, commands), and **Source Serif 4** (editorial headings).

## 2. Information Architecture (4 Groups)

1. **Posture**: Overview (`/`), Findings queue (`/findings`, `/findings/:id`)
2. **Repositories**: Repositories (`/repos`, `/repos/new`), 6-tab Repo Detail (`/repos/:repo`), Criterion Detail (`/repos/:repo/criteria/:criterionId`)
3. **Operations**: Scans console with live SSE timeline (`/scans`, `/scans/:id`), PR Gates console (`/gates`, `/gates/:id`)
4. **Governance**: Policy catalog (`/policy`, `/policy/criteria/:criterionId`), Seven Agent Habits lens (`/habits`, `/habits/:habitId`), Settings (`/settings`, `/settings/:section`)

Global shortcuts: `Ctrl+K` / `Cmd+K` opens the command palette; `Esc` closes overlays.

## 3. API v1 Contract & Consistency Rules

* Versioned Draft 2020-12 JSON Schemas live in [`api-schema/`](api-schema/) (`>= 8` schemas) and generate TypeScript types (`npm run gen:types` in `src/portal/app/`).
* Core endpoints: `/api/v1/health`, `/api/v1/portfolio`, `/api/v1/findings`, `/api/v1/repos`, `/api/v1/scans` (+ SSE stream), `/api/v1/gates`, `/api/v1/policy/catalog`, `/api/v1/habits`, `/api/v1/settings/providers`, `/api/v1/settings/integrations`, and `/api/v1/exports/offline-zip`.
* Every view reads the latest saved run; live PR gate evaluations are clearly labelled **"Live, not saved"** and never overwrite saved run history.

## 4. Quality Gates & Budgets

* **Zero runtime dependencies**: `dependencies: {}` in `src/portal/app/package.json`; Docker runtime copies `src/portal/dist/` only (no Node runtime required).
* **Bundle budgets** (`scripts/check-budget.mjs`): JS gzip `<= 120 KB`, CSS gzip `<= 30 KB`, vendored fonts `<= 250 KB`, `0` external CDN references.
* **Accessibility & E2E** (`e2e/portal.spec.ts`): deterministic 5-state fixtures (`pass`, `hold`, `block`, `never-scanned`, `stale`), `@axe-core/playwright` `0` serious/critical violations across 10 routes x 2 themes (`console`, `paper`) x 2 viewports (`1440x900`, `390x844`), Overview interactive `< 1 s`, and zero self-awarded UX badges inside the UI.
* **Honest component auditing**: `src/python/agentic_scorecard/portal_auditor.py` scores `src/portal` strictly from real build artifacts, budgets, schemas, and Playwright/axe reports (`portal-qa.json`).
