# Governance Console Roadmap — `Agentic Scorecard`

This roadmap tracks the UI/UX architecture of **`Agentic Scorecard`** across the **Governance Console** (`src/portal/`), **5-Tab Governance Report** (`html_report.py`), and **Static Docs Site** (`docs/site/`).

## Completed Milestones

* **API v1, Verdicts & Findings Engine**: Normalized `verdicts.py`, stable-ID `findings.py`, `finding_state.py`, 8 Draft 2020-12 JSON Schemas (`src/portal/api-schema/`), and server split (`portal_server.py`, `api_v1.py`, `api_v1_views.py`).
* **Vite + Preact + TS Console (`src/portal/app/` -> `src/portal/dist/`)**: Zero runtime deps, vendored IBM Plex & Source Serif 4 WOFF2 fonts, Console (dark) & Paper (light) tokens, bundle budget & dist-drift CI gates.
* **Single-Pane-of-Glass Views**: Overview + heatmap + sparklines, faceted Findings queue, Repositories onboarding + 6-tab detail + config diff workbench, live SSE Scans console, live-vs-saved PR Gates console, Policy catalog, Seven Agent Habits lens, and Settings console.
* **Playwright + Axe Accessibility Gate & Honest Auditor**: 5-state fixture E2E suite (`pass`, `hold`, `block`, `never-scanned`, `stale`), `0` serious/critical `@axe-core/playwright` violations across 10 routes x 2 themes x 2 viewports, shared Console/Paper tokens in `html_report.py`, and evidence-based `portal_auditor.py`.
* **Default Cutover**: `--portal next` is now the default Governance Console; `--portal legacy` stays deprecated for one release cycle.

## Upcoming

* **Legacy Removal**: Remove deprecated `portal_ui.py`, `portal_views.py`, `workbench_views.py`, `src/portal/assets/*`, and legacy `/api/*` (`410` with v1 pointer) after the one-release transition window.
* **Per-Component Earned Autonomy Controls**: Interactive threshold and auto-merge readiness controls backed by live CI/operational telemetry.
