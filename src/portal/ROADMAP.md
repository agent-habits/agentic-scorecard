# Portal & UI/UX Roadmap — `Agentic Scorecard`

This roadmap defines the product UI/UX trajectory for **`Agentic Scorecard`** across its **Command Center Portal** (`src/portal/`), **5-Tab Governance Report** (`html_report.py`), and **Static Docs Site** (`docs/site/`).

## Completed Phases (` –`)

- **Phase 1 — Brand Identity & Obsidian Command Center**: Standalone `Agentic Scorecard` hexagon mark (`docs/assets/brand/agentic-scorecard-mark.svg`), Obsidian Graphite (`#090b0e`) + Precision Teal (`#2dd4bf`) dual-theme tokens, 6-view console rail, `Ctrl+K` Command Palette, Slide-Over Inspector Drawer, and 21/21 component coverage.
- **Phase 2 — Deep-Link Shell Navigation**: `#view=...&repo=...` URL hash persistence in Command Center + `#tab=t1..t5` sync in 5-Tab Reports.
- **Phase 3 — SQLite Run Criterion Diff**: `GET /api/run-diff?repo=<name>` & Inspector `Run Diff` view showing improved/regressed criteria and quiet version-migration notes.
- **Phase 4 — Brand Badge Exporter & Headless CDP Interactive QA**: `--export-badge` SVG posture badge generator and `--audit-ui-e2e` zero-dependency 14-point headless Chrome click-through UX experience scorer (`10.00 / 10`).
- **Phase 5 — Dynamic Directory & Local Ollama Scan Manager**: `/api/workspaces`, `/api/ollama/status`, `/api/scan`, and interactive Repositories scan console for registering directories, inspecting local Ollama models, and launching Static or Live Ollama scans.

## Next Horizon (Planned Enhancements)

- **Live SSE Streaming Progress**: Stream chunk/batch progress events over Server-Sent Events during `POST /api/rescore` and batched `--llm-live` debates.
- **Per-Component Earned Autonomy Controls**: Interactive threshold & auto-merge readiness controls per component backed by GitHub operational telemetry.
