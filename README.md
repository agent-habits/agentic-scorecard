<div align="center">

<img src="docs/assets/brand/agentic-scorecard-mark.svg" alt="Agentic Scorecard Emblem" width="76" />

# Agentic Scorecard

**Precision 4-level governance, rubric telemetry, and Human-Above-the-Loop posture scoring for agentic software repositories.**

[![Practices Agent Habits](docs/assets/badges/practices-agent-habits.svg)](https://agent-habits.github.io)
[![Self-Score: 7.14 / 10.00 (B-Tier)](https://img.shields.io/badge/Self--Score-7.14%2F10.00%20(B--Tier)-2dd4bf)](docs/RUBRIC_CORPUS_AND_TIER_AUDIT.md)
[![Offline Kit: 20 Disciplines / 149 Criteria](https://img.shields.io/badge/Rubrics-20%20Disciplines%20%2F%20149%20Criteria-0f766e)](docs/RUBRIC_CORPUS_AND_TIER_AUDIT.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-3fb950)](LICENSE)

[Quickstart](#1-run-without-npm-or-pypi-30-seconds) &bull;
[Air-Gapped ZIP](#air-gapped-offline-markdown-zip-kit) &bull;
[Channels](#2-optional-distribution-channels) &bull;
[Command Center](#3-unified-command-center-posture-workbench--5-tab-report) &bull;
[Rubric Tiers](#4-4-level--4-tier-rubric-9--46--83--149-criteria-across-20-disciplines) &bull;
[Self-Config](#repository-self-configuration-agentic-scorecardconfigjson) &bull;
[Docs](docs/FRAMEWORK_ARCHITECTURE.md)

</div>

---

AI coding agents write, refactor, and test code at a velocity where line-by-line human PR inspection breaks down. `Agentic Scorecard` shifts human effort **above the loop** — encoding architectural constraints, coding standards, security checks, and operational signals into a deterministic `1.00–10.00` scorecard (`Disciplines -> Domains -> Categories -> Criteria`) with zero runtime dependencies.

> Read the complete philosophy and design principles in [docs/VISION_AND_ORIGIN.md](docs/VISION_AND_ORIGIN.md) and [docs/FRAMEWORK_ARCHITECTURE.md](docs/FRAMEWORK_ARCHITECTURE.md).

---

## 1. Run Without npm or PyPI (30 Seconds)

Clone or download this repository as a ZIP archive — **both runtimes use 100% standard libraries (`Python >= 3.9` and `Node.js >= 18`) with zero third-party runtime dependencies**.

```bash
# 1. Primary Python CLI (0 external deps): full score + 5-tab interactive HTML/Markdown/JSON report
PYTHONPATH=src/python python -m agentic_scorecard --target . --feedback-report

# 2. Companion Node.js CLI: build rubric tiers, score target repo, emit dashboard & static docs site
node src/node/bin/agentic-scorecard.mjs --target . --strictness enterprise-strict --horizon next-step --check --min-score 6.5

# 3. Launch the Obsidian Graphite Web Command Center & Posture Workbench (http://127.0.0.1:8765/)
PYTHONPATH=src/python python -m agentic_scorecard --serve-portal . --port 8765

# 4. Or score with a local Ollama / OpenAI-compatible server via git-ignored .env (or host-mounted Docker stack)
PYTHONPATH=src/python python -m agentic_scorecard --llm-live
./src/scripts/deploy_local_stack.sh --target /path/to/your-repo --mode bundled-llm
```

### Air-Gapped Offline Markdown `.zip` Kit

For locked-down enterprise or on-premises networks with no access to GitHub, npm, or PyPI, generate an on-demand SHA-256 verified Markdown bundle (`20` discipline rubrics, `.agents/` skills & governance rules, config templates, and offline guide) into `.repo-scoring/exports/` with configurable tier, discipline, and section toggles:

```bash
PYTHONPATH=src/python python -m agentic_scorecard --export-zip
PYTHONPATH=src/python python -m agentic_scorecard --export-zip --zip-tier standard --zip-disciplines agent-habits,security
```

Also downloadable and configurable directly from the Command Center **Integrations Hub** (`/api/export-zip?tier=standard&disciplines=agent-habits`).

---

## 2. Optional Distribution Channels

| Channel | Entry Point / Artifact | Best For |
| --- | --- | --- |
| **Standalone Python CLI** | `PYTHONPATH=src/python python -m agentic_scorecard` | CI gates, PR diffs, SQLite history, Command Center portal |
| **Editable / Wheel Install** | `pip install -e .` then `agentic-scorecard --help` | Multi-repo workstations and Python automation scripts |
| **Companion Node.js CLI** | `node src/node/bin/agentic-scorecard.mjs` (`npm test`) | Rubric compilation, drift validation, static docs generation |
| **Universal Agent Skill Kit** | [.agents/skills/agentic-scorecard/SKILL.md](.agents/skills/agentic-scorecard/SKILL.md) | Codex, Cursor, Claude Code, Antigravity, Copilot agents |
| **GitHub Actions Gate** | [.github/workflows/ci.yml](.github/workflows/ci.yml) & [action.yml](action.yml) | Automated PR structural/AST lint, plan-lock & score blocking |
| **Self-Provisioned Docker** | [docker/docker-compose.yml](docker/docker-compose.yml) | Air-gapped BYO or bundled Hugging Face GGUF Ollama judging |
| **Air-Gapped Markdown `.zip`** | `python -m agentic_scorecard --export-zip` (`.repo-scoring/exports/`) | On-prem enterprise import generated on demand with custom toggles |

---

## 3. Unified Command Center, Posture Workbench & 5-Tab Report

All web surfaces share a unified **Obsidian Graphite & Precision Teal** interface, hexagon emblem, and live `.repo-scoring/` SQLite telemetry. The interactive workbench lets reviewers inspect all `149` criteria, inspect suggested remediation patches, triage component anomalies directly into `agentic-scorecard.config.json`, and trigger immediate rescans — while the core Python and Node CLIs remain 100% functional headless without any UI.

| Command Center Overview | Rubrics, Policy & Diff Studio |
| :---: | :---: |
| ![Command Center Dark Mode](docs/assets/screenshots/portal-dark.png) | ![Rubrics Policy Studio](docs/assets/screenshots/portal-rubrics.png) |

| CI, Offline ZIP & Integrations Hub | 5-Tab Governance Report |
| :---: | :---: |
| ![Integrations Hub](docs/assets/screenshots/portal-integrations.png) | ![5-Tab Report Overview](docs/assets/screenshots/report-tab1.png) |

| Discipline & Domain Breakdown | Static GitHub Pages Portal |
| :---: | :---: |
| ![Report Discipline Breakdown](docs/assets/screenshots/report-tab2.png) | ![Static Docs Site](docs/assets/screenshots/site-dark.png) |

See all 11 self-scored screenshots and E2E browser checks in [docs/assets/README.md](docs/assets/README.md) and [examples/SAMPLE_OUTPUTS.md](examples/SAMPLE_OUTPUTS.md).

---

## 4. 4-Level & 4-Tier Rubric (`9 / 46 / 83 / 149` Criteria across `20` Disciplines)

Every criterion belongs to a four-level YAML taxonomy (`Disciplines -> Domains -> Categories -> Criteria`), inherits chair personas and best practices downward, passes automated YAML/schema/link linting (`--lint-rubrics --check`), and locks cleanly against drift (`--audit-plan rubrics/evaluation-plan.lock.yaml`).

| Tier Profile | Criteria Count | Scope & Intended Cadence |
| --- | :---: | --- |
| **`lite`** | `9` | Fast PR-diff structural, hygiene, test, and security gatekeepers |
| **`standard`** | `46` | Default single-repo governance scorecard across 9 core disciplines |
| **`comprehensive`** | `83` | Full engineering, UX, product, FinOps, AI agent & 7-Habit audit |
| **`full-catalog`** | `149` (`20` disciplines / `68` domains) | Includes 11 extended domain packs (every discipline >= 2 domains & >= 2 criteria/domain) |

### Repository Self-Configuration (`agentic-scorecard.config.json`)

This repository scores itself using its own root configuration ([agentic-scorecard.config.json](agentic-scorecard.config.json)), defining `22` scoped components, Python primary language rules, `320`/`350`-line bounds, Markdown lint (`0` violations), and compact 8-directory hygiene (`eng.org.repo-organization-and-hygiene`). Verify locally at any time:

```bash
PYTHONPATH=src/python python -m agentic_scorecard --lint-structure --check
PYTHONPATH=src/python python -m unittest discover -s tests/python
PYTHONPATH=src/python python -m unittest discover -s tests/e2e
npm test && npm run validate:drift
```

### Ecosystem & Attribution

* Part of the **[Agent Habits (`agent-habits.github.io`)](https://agent-habits.github.io)** open engineering ecosystem and created by **[Inbar Rose (`inbarrose.com`)](https://inbarrose.com)**.
* Designed for reproducible, zero-dependency Human-Above-the-Loop governance across any software or AI-agent repository.
* Contributions, rubrics, and issue reports are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and [LICENSE](LICENSE).
