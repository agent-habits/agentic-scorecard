<div align="center">

<img src="docs/assets/brand/agentic-scorecard-mark.svg" alt="Agentic Scorecard Emblem" width="76" />

# Agentic Scorecard

**Precision 4-level governance, rubric telemetry, and Human-Above-the-Loop posture scoring for agentic software repositories.**

[![Practices Agent Habits](docs/assets/badges/practices-agent-habits.svg)](https://agent-habits.github.io)
[![Status: Early Preview (Alpha)](https://img.shields.io/badge/Status-Early%20Preview%20%C2%B7%20Alpha%20(v0.3.0--alpha.5)-d29922)](docs/VISION_AND_ORIGIN.md)
[![Self-Score: 7.13 / 10.00 (B-Tier)](https://img.shields.io/badge/Self--Score-7.13%2F10.00%20(B--Tier)-2dd4bf)](docs/RUBRIC_CORPUS_AND_TIER_AUDIT.md)
[![Rubrics: 21 Disciplines / 173 Criteria](https://img.shields.io/badge/Rubrics-21%20Disciplines%20%2F%20173%20Criteria-0f766e)](docs/RUBRIC_CORPUS_AND_TIER_AUDIT.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-3fb950)](LICENSE)

[Quickstart](#1-quickstart-start-in-every-mode-windows-macos-linux) &bull;
[Air-Gapped ZIP](#air-gapped-offline-markdown-zip-kit) &bull;
[Channels](#2-optional-distribution-channels) &bull;
[Command Center](#3-unified-command-center-posture-workbench--5-tab-report) &bull;
[Rubric Tiers](#4-4-level--4-tier-rubric-10--53--91--173-criteria-across-21-disciplines) &bull;
[Self-Config](#repository-self-configuration-agentic-scorecardconfigjson) &bull;
[Docs](docs/FRAMEWORK_ARCHITECTURE.md)

</div>

---

> [!NOTE]
> **Early Preview (Alpha — `v0.3.0-alpha.12`)**: Agentic Scorecard is in active early development. Rubrics, CLI options, schemas, and the local portal are still evolving and may change between releases.

AI coding agents write, refactor, and test code at a velocity where line-by-line human PR inspection breaks down. `Agentic Scorecard` shifts human effort **above the loop** — encoding architectural constraints, coding standards, security checks, and operational signals into a deterministic `1.00–10.00` scorecard (`Disciplines -> Domains -> Categories -> Criteria`) with zero runtime dependencies.

> Read the complete philosophy and design principles in [docs/VISION_AND_ORIGIN.md](docs/VISION_AND_ORIGIN.md) and [docs/FRAMEWORK_ARCHITECTURE.md](docs/FRAMEWORK_ARCHITECTURE.md).

---

## 1. Quickstart: Start in Every Mode (Windows, macOS, Linux)

Clone or download this repository as a ZIP archive. **Every command below uses `python scorecard.py` and works identically in PowerShell, CMD, bash, and zsh** — no `PYTHONPATH=`, no `pip install`, and no external runtime dependencies (`Python >= 3.9` and optional `Node.js >= 18`).

| Mode | Copy-Paste Command | Result |
| --- | --- | --- |
| **Discover & Init Setup** | `python scorecard.py --discover --target . --format md` | Detects repo type, disciplines/domains & drafts config (`--init-config` saves root file) |
| **Static Score + 5-Tab Report** | `python scorecard.py --target . --feedback-report` | Auto-discovers on first run + HTML/MD/JSON/Agent Brief reports |
| **Coding-Agent Action Brief** | `python scorecard.py --target . --export-agent-report AGENT_BRIEF.md` | Self-contained Markdown/JSON brief with reasoning, why & Agent Habits links |
| **Local Governance Console** | `python scorecard.py --serve-portal . --port 8765` | Opens default Console/Paper SPA at `http://127.0.0.1:8765/` (`--portal legacy` deprecated) |
| **Live LLM Score (Host Ollama / `.env`)** | `python scorecard.py --llm-live` | Scores with your local Ollama or OpenAI-compatible server |
| **Docker Server (Portal + API)** | `python scorecard.py docker --target . --mode byo-host` | Portal `:8765`, API `:8780/v1/health`, target mounted `:ro` |
| **Docker Server + Bundled Ollama** | `python scorecard.py docker --target . --mode bundled-llm` | Self-provisions Ollama LLM container + pulls model |
| **Stop Docker Server** | `python scorecard.py docker --action down` | Stops and removes running containers |
| **Offline Air-Gapped `.zip` Kit** | `python scorecard.py --export-zip` | SHA-256 verified bundle in `.repo-scoring/exports/` |
| **Companion Node.js CLI** | `node src/node/bin/agentic-scorecard.mjs --target . --mode once --profile standard` | Zero-dep Node rubric & PR-gate runner |

Prefer raw Docker Compose without Python? Run directly from the repository root:

```text
docker compose -f docker/docker-compose.yml up -d --build
```

See [docker/README.md](docker/README.md) for GPU acceleration, Hugging Face GGUF models, and LM Studio / remote LLM presets. Run `python scorecard.py modes` for a compact terminal table or `python scorecard.py --help` for grouped flags.

### Air-Gapped Offline Markdown `.zip` Kit

For locked-down enterprise or on-premises networks with no access to GitHub, npm, or PyPI, generate an on-demand SHA-256 verified Markdown bundle (`21` discipline rubrics, `.agents/` skills & governance rules, config templates, and offline guide) into `.repo-scoring/exports/` with configurable tier, discipline, and section toggles:

```text
python scorecard.py --export-zip
python scorecard.py --export-zip --zip-tier standard --zip-disciplines agent-habits,security
```

Also downloadable and configurable directly from the Command Center **Integrations Hub** (`/api/export-zip?tier=standard&disciplines=agent-habits`).

---

## 2. Optional Distribution Channels

| Channel | Entry Point / Artifact | Best For |
| --- | --- | --- |
| **Standalone Python CLI** | `python scorecard.py` | CI gates, PR diffs, SQLite history, Command Center portal |
| **Editable / Wheel Install** | `pip install -e .` then `agentic-scorecard --help` | Multi-repo workstations and Python automation scripts |
| **Companion Node.js CLI** | `node src/node/bin/agentic-scorecard.mjs` (`npm test`) | Rubric compilation, drift validation, static docs generation |
| **Universal Agent Skill Kit** | [.agents/skills/agentic-scorecard/SKILL.md](.agents/skills/agentic-scorecard/SKILL.md) | Codex, Cursor, Claude Code, Antigravity, Copilot agents |
| **GitHub Actions Gate** | [.github/workflows/ci.yml](.github/workflows/ci.yml) & [action.yml](action.yml) | Automated PR structural/AST lint, plan-lock & score blocking |
| **Self-Provisioned Docker** | [docker/docker-compose.yml](docker/docker-compose.yml) | Air-gapped BYO or bundled Hugging Face GGUF Ollama judging |
| **Air-Gapped Markdown `.zip`** | `python scorecard.py --export-zip` (`.repo-scoring/exports/`) | On-prem enterprise import generated on demand with custom toggles |

---

## 3. Unified Command Center, Posture Workbench & 5-Tab Report

All web surfaces share a unified **Console & Paper** Governance UI with live `.repo-scoring/` SQLite telemetry. The interactive workbench lets reviewers inspect all `173` criteria with scoped overrides, view aggregated 2-level fix-action collectors, browse scan history & tokenomics, configure SIEM/MCP/GitHub integrations, and export **Coding-Agent Action Briefs** — while the core Python and Node CLIs remain 100% functional headless without any UI.

| Governance Console Overview & Fix Actions | Policy Criterion Workbench (4 Tabs) |
| :---: | :---: |
| ![Governance Console Overview](docs/assets/screenshots/portal-dark.png) | ![Policy Criterion Workbench](docs/assets/screenshots/portal-rubrics.png) |

| Configurable Integrations, SIEM & MCP | Repository Posture Overview |
| :---: | :---: |
| ![Integrations and SIEM Hub](docs/assets/screenshots/portal-integrations.png) | ![Repository Governance Overview](docs/assets/screenshots/report-tab1.png) |

| Findings & 2-Level Fix Action Collectors | Static GitHub Pages Portal |
| :---: | :---: |
| ![Findings 2-Level Collectors](docs/assets/screenshots/report-tab2.png) | ![Static Docs Site](docs/assets/screenshots/site-dark.png) |

See all 11 refreshed screenshots (`npm run capture:screenshots`) in [docs/assets/README.md](docs/assets/README.md) and [examples/SAMPLE_OUTPUTS.md](examples/SAMPLE_OUTPUTS.md).

---

## 4. 4-Level & 4-Tier Rubric (`10 / 53 / 91 / 173` Criteria across `21` Disciplines)

Every criterion belongs to a four-level YAML taxonomy (`Disciplines -> Domains -> Categories -> Criteria`), inherits chair personas and best practices downward, passes automated YAML/schema/link linting (`--lint-rubrics --check`), and locks cleanly against drift (`--audit-plan rubrics/evaluation-plan.lock.yaml`).

| Tier Profile | Criteria Count | Scope & Intended Cadence |
| --- | :---: | --- |
| **`lite`** | `10` | Fast PR-diff structural, hygiene, test, and security gatekeepers |
| **`standard`** | `53` | Default single-repo governance scorecard across 9 core disciplines |
| **`comprehensive`** | `91` | Full engineering, UX, product, FinOps, AI agent & 7-Habit audit |
| **`full-catalog`** | `173` (`21` disciplines / `72` domains) | Includes 12 extended domain packs (every discipline >= 2 domains & >= 2 criteria/domain) |

### Repository Self-Configuration (`agentic-scorecard.config.json`)

This repository scores itself using its own root configuration ([agentic-scorecard.config.json](agentic-scorecard.config.json)), defining `22` scoped components, Python primary language rules, `320`/`350`-line bounds, Markdown lint (`0` violations), and compact 8-directory hygiene (`eng.org.repo-organization-and-hygiene`). Verify locally at any time:

```text
python scorecard.py --lint-structure --check
python -m unittest discover -s tests/python
python -m unittest discover -s tests/e2e
npm test && npm run validate:drift
```

### Ecosystem & Attribution

* Part of the **[Agent Habits (`agent-habits.github.io`)](https://agent-habits.github.io)** open engineering ecosystem and created by **[Inbar Rose (`inbarrose.com`)](https://inbarrose.com)**.
* Designed for reproducible, zero-dependency Human-Above-the-Loop governance across any software or AI-agent repository.
* Contributions, rubrics, and issue reports are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and [LICENSE](LICENSE).
