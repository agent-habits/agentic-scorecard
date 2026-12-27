# `src/portal/` — Agent Habits Command Center Sub-Project

The local Governance Portal (`http://127.0.0.1:8765/`) is an independently governed and independently scored sub-project of **`Agentic Scorecard`** (see [`ROADMAP.md`](ROADMAP.md) and [`docs/BRAND_IDENTITY.md`](../../docs/BRAND_IDENTITY.md)).

## Quickstart

Launch from the repository root on Windows (PowerShell/CMD), macOS, or Linux:

```text
python scorecard.py --serve-portal . --port 8765
```

Check runtime health and loaded asset sizes:

```text
GET http://127.0.0.1:8765/api/health
```

## Architecture

- **Design System & Client Shell**: `src/portal/assets/command-center.css`, `src/portal/assets/command-center.js`, and `src/portal/assets/command-center-workbench.js` (zero-CDN, inlined into standalone HTML and served at `/portal-assets/*`).
- **Python View Renderers**: `src/python/agentic_scorecard/portal_ui.py` (fail-loud asset loader), `src/python/agentic_scorecard/portal_views.py`, and `src/python/agentic_scorecard/workbench_views.py`.
- **Workbench & Mutation APIs**: `src/python/agentic_scorecard/posture_workbench.py` and `src/python/agentic_scorecard/scan_manager.py`.
- **HTTP Runtime**: `src/python/agentic_scorecard/portfolio_portal.py` reading directly from each repository's gitignored `<repo>/.repo-scoring/` (or container fallback when mounted `:ro`).
- **Automated Surface & CSS Auditor**: `src/python/agentic_scorecard/ui_auditor.py` (`audit_portal_component`, `audit_css_variables`, `audit_portal_assets`, and `audit_command_center_surface`).

## 8 Command Center Views

1. **Posture Overview (`overview`)**: Posture ring, KPI cards, sortable repository table, and static-vs-hybrid posture chart.
2. **Repositories (`repos`)**: Dynamic workspace registration, local Ollama status, async/sync scan launcher, and 5-tab report links.
3. **Discipline Matrix (`matrix`)**: Cross-repo rubric discipline heatmap with weakest-cell highlighting.
4. **Rubrics & Config (`rubrics`)**: Interactive rubric explorer, tier/parameter controls, and suggested config diffs.
5. **Components & Anomalies (`anomalies`)**: Subsystem topology with severity filter and triage actions (`register`, `allow-dip`, `exclude`).
6. **Agent Habits & Ops (`habits`)**: Seven Habits compliance breakdown, live GitHub/CI telemetry, and Dynamic Model Router.
7. **CI & Integrations (`integrations`)**: Operational integration catalog, planned stubs, and on-demand offline ZIP generator.
8. **Portal Sub-Project (`portal-meta`)**: Independent `src/portal` component score, Command Center UX checks, `docs/site/index.html` checks, and roadmap progress.

## Keyboard Shortcuts

- `Ctrl+K` / `Cmd+K` / `/`: Open Command Palette (jump views, inspect repo, run re-scan, run PR gate, toggle theme, print PDF).
- `Esc`: Close Command Palette or Right-Side Inspector Drawer.

## Live Local API Endpoints

- `GET /api/health`: Portal status, view count (`8`), workspace count, and loaded asset byte sizes.
- `GET /api/portfolio`: Aggregated summary across active workspace repos.
- `GET /api/workspaces`, `POST /api/workspaces`, `DELETE /api/workspaces?name=<slug>`: Dynamically register or remove target repository directories.
- `GET /api/ollama/status?url=<url>`: Inspect Ollama reachability, installed models, and curated role picks.
- `GET /api/scan` & `POST /api/scan`: Launch and poll async/sync Static or Live Local Ollama scans.
- `GET /api/route-model?repo=<name>&vram=<gb>&discipline=<id>`: Dynamic Proposer/Prosecutor/Arbiter routing.
- `GET /api/run-diff?repo=<name>`: Criterion delta between latest two SQLite runs.
- `POST /api/rescore`: Re-evaluates `{repo}` cleanly into `<repo>/.repo-scoring/`.
- `POST /api/pr-gate`: Evaluates `{repo, baseBranch, minScore}` and returns verdict + `prCommentMarkdown`.
- `POST /api/sync-plan`: Generates dry-run config/issue bundle inside `.repo-scoring/sync-plan/`.
- `POST /api/repo-config` & `POST /api/triage-action`: Persist config updates and component triage actions.
