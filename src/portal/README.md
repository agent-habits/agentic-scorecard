# `src/portal/` — Agent Habits Command Center Sub-Project

The local Governance Portal (`http://127.0.0.1:8765/`) is an independently governed, independently scored sub-project of **`Agentic Scorecard`** (`src/portal/`, see [`src/portal/ROADMAP.md`](ROADMAP.md) & [`docs/BRAND_IDENTITY.md`](../../docs/BRAND_IDENTITY.md)).

## Architecture

- **Design System & Client Shell**: `src/portal/assets/command-center.css` & `src/portal/assets/command-center.js` (zero-CDN, inlined into standalone HTML and served at `/portal-assets/*`).
- **Python View Renderers**: `src/python/agentic_scorecard/portal_ui.py` & `src/python/agentic_scorecard/portal_views.py`.
- **HTTP Runtime & Live APIs**: `src/python/agentic_scorecard/portfolio_portal.py` reading directly from each repository's gitignored `<repo>/.repo-scoring/`.
- **Automated UX Auditor**: `src/python/agentic_scorecard/ui_auditor.py` (`audit_command_center_surface` — 12-point Command Center rubric + 8-point baseline UX rubric).

## Six Command Center Views

1. **Overview (`overview`)**: Posture ring, executive telemetry KPIs, high-density sortable repository assessment table, and static-vs-hybrid posture chart.
2. **Repositories (`repos`)**: Filterable repo workspace cards with gatekeeper state, coverage, SQLite delta, 5-tab report launch, and live re-scan triggers.
3. **Discipline Matrix (`matrix`)**: Cross-repo rubric discipline heatmap with weakest-cell / variance highlighting.
4. **Components & Anomalies (`anomalies`)**: Unified subsystem topology across all workspaces with severity filter (`ALL`, `warning`, `info`) for `UNCATEGORIZED_COMPONENT`, `UNTAGGED_COMPONENT`, `NO_MATCHING_TESTS`, `OVERSIZED_COMPONENT_FILE`, and `MATURITY_MISMATCH`.
5. **Agent Habits & CI Ops (`habits`)**: 4-Habit compliance scorecard (`State Transparency`, `Small Slices`, `Adversarial Audit`, `Defers Irreversibility`), live GitHub/CI telemetry, and live Dynamic Model Router selector.
6. **Portal Sub-Project (`portal-meta`)**: Independent `src/portal/` component score, 12-point Command Center UX checks, `docs/site/index.html` UX checks, and `src/portal/ROADMAP.md` progress.

## Keyboard Shortcuts

- `Ctrl+K` / `Cmd+K` / `/`: Open Command Palette (jump views, inspect repo, run re-scan, run PR gate, toggle theme, print PDF).
- `Esc`: Close Command Palette or Right-Side Inspector Drawer.

## Live Local API Endpoints

- `GET /api/portfolio`: Aggregated summary across active workspace repos.
- `GET /api/workspaces` & `POST /api/workspaces` & `DELETE /api/workspaces?name=<slug>`: Dynamically register or remove target repository directories.
- `GET /api/ollama/status?url=<url>`: Inspect Ollama reachability, installed models, and curated Chair / Prosecutor picks.
- `GET /api/scan` & `POST /api/scan`: Launch and poll async/sync Static or Live Local Ollama scans.
- `GET /api/route-model?repo=<name>&vram=<gb>&discipline=<id>`: Dynamic Chair/Prosecutor/Arbiter routing.
- `GET /api/run-diff?repo=<name>`: Criterion delta between latest two SQLite runs.
- `POST /api/rescore`: Re-evaluates `{repo}` cleanly into `<repo>/.repo-scoring/`.
- `POST /api/pr-gate`: Evaluates `{repo, baseBranch, minScore}` and returns verdict + `prCommentMarkdown`.
- `POST /api/sync-plan`: Generates dry-run human-approved config/issue bundle inside `.repo-scoring/sync-plan/`.
