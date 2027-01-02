# Agentic Scorecard — @agent-habits/agentic-scorecard (v0.6.0-alpha.1) — Downloadable Master Agent Instruction Set Bundle

> **Purpose:** Drop this single file into your repository or AI Coding Agent context window (or unpack its sections into `AGENTS.md`, `.agents/skills/agentic-scorecard/SKILL.md`, `.agents/rules/agentic-scorecard-governance.md`, and `agentic-scorecard.config.json`) to enforce 4-Level Human-Above-the-Loop Governance.  
> **Source Repository:** https://github.com/agent-habits/agentic-scorecard

---

## 1. Quick Installation Without Package Managers (Zero Runtime Deps)

> Note: Public PyPI and npm registry packages are **Coming Soon** (not yet published). Use a local clone, `pip install -e .`, or the Offline Markdown ZIP kit today.

```bash
# Option A: Python Primary CLI (clone + stdlib Python >= 3.9)
git clone https://github.com/agent-habits/agentic-scorecard.git
PYTHONPATH=agentic-scorecard/src/python python -m agentic_scorecard --target . --profile standard

# Option B: Auto-Export Skill, Rules & Starter Config via Node.js CLI
node agentic-scorecard/src/node/bin/agentic-scorecard.mjs --export-bundle /path/to/your/project
```

---

## 2. File 1: `.agents/skills/agentic-scorecard/SKILL.md`

```markdown
---
name: agentic-scorecard
description: >-
  4-Level Hierarchical Repository Governance & Scoring Skill (Disciplines -> Domains -> Categories -> Criteria).
  Use this skill to score any repository cleanly with deterministic static analyzers (--static-only), local Ollama /
  LM Studio / OpenAI-compatible / Anthropic / Gemini endpoints (--llm-live), or self-provisioned Docker Compose
  runtimes (bundled-llm & byo-host), across lite -> standard -> comprehensive -> full-catalog tiers. Also supports
  drop-in installation (--install-plugin), offline Markdown ZIP export (--export-zip), bundle export (--export-bundle),
  PR gates (--mode pr-diff), ticket intent verification (--mode ticket-intent), adversarial cross-examination
  (--adversarial-prompt), and the Web Command Center (--serve-portal / --serve-self).
---

# Agentic Scorecard Universal Agent Skill Guide

Evaluate repositories, Pull Requests, and agent implementations with **Agentic Scorecard (`@agent-habits/agentic-scorecard`)** using either the **Python primary engine** (`PYTHONPATH=src/python python -m agentic_scorecard`) or the **Node.js companion CLI** (`node src/node/bin/agentic-scorecard.mjs`) — both with **zero third-party runtime dependencies**.

---

## 1. Quick Drop-In Setup (Zero-Dependency Local Clone / Offline Kit)

> **Package Registry Note:** Public PyPI (`pip` / `pipx install agentic-scorecard`) and npm (`npx @agent-habits/agentic-scorecard`) registry packages are **Coming Soon** (not yet published). Run directly from a clone, an editable install (`pip install -e .`), or the self-contained Offline Markdown `.zip` Kit below.

```bash
# 1. Primary Python CLI from a clone (zero external dependencies)
PYTHONPATH=src/python python -m agentic_scorecard --target . --feedback-report

# Or editable local install in any virtualenv:
pip install -e .
agentic-scorecard --target . --profile standard

# 2. Generate the Air-Gapped Offline Markdown ZIP Kit on demand into .repo-scoring/exports/
PYTHONPATH=src/python python -m agentic_scorecard --export-zip --zip-tier standard --zip-disciplines agent-habits,security

# 3. Drop full plugin kit (.agents/skills, .agents/rules, plugin.json, .env.example, starter config) into any repo
PYTHONPATH=src/python python -m agentic_scorecard --install-plugin /path/to/target-repo

# 4. Companion Node.js CLI & instruction bundle export from a clone
node src/node/bin/agentic-scorecard.mjs --target . --mode once --profile lite --no-write
node src/node/bin/agentic-scorecard.mjs --export-bundle /path/to/target-repo
```

---

## 2. Progressive Tier Ladder (`lite` -> `standard` -> `comprehensive` -> `full-catalog`)

| Profile Tier | Disciplines | Criteria | Best Use Case |
|:--- |:---: |:---: |:--- |
| `lite` | 9 Core | 9 | Rapid `$0` baseline PR & prototype check (`< 200ms`) |
| `standard` | 9 Core | 49 | Balanced sprint health check across architecture, tests, UX & habits |
| `comprehensive` | 9 Core | 87 | Full software & 7-Habit Agent Habits governance audit |
| `full-catalog` | 21 Total (72 Domains) | 169 | Core 9 + Extended 12 tracks (Security, SaaS, SDK, Mobile, Game Dev, ML, Science) |

### Out-of-the-Box Discovery & Initialization Setup (Default Mode)

Both scripts/apps and coding agents share **one canonical discovery flow** (`src/python/agentic_scorecard/discovery.py`) so logic is never duplicated:

```bash
# 1. Inspect repo type, included/excluded disciplines & domains as a Markdown agent playbook (read-only)
python scorecard.py --discover --target . --format md

# 2. Optional: commit tailored root config (refuses overwrite without --force)
python scorecard.py --init-config --target .

# 3. Run governance scoring (first run auto-discovers into git-ignored .repo-scoring/config.json)
python scorecard.py --target . --feedback-report
# Force re-discovery or bypass auto-discovery:
python scorecard.py --target . --feedback-report --rediscover
python scorecard.py --target . --feedback-report --no-discover
```

Coding agents should execute step 1, review the printed inclusions/exclusions with the user when ambiguity exists, run step 2 only if a committed root config is desired, and then run step 3. The Governance Console exposes the same flow via `POST /api/v1/repos/:repo/discover`, and the companion Node CLI automatically honors any saved `discovery` filter in `agentic-scorecard.config.json`.

---

## 3. Canonical Execution Modes & Web Command Center

```bash
# A. Point-in-time static score ($0 tokens) or Live LLM evaluation
PYTHONPATH=src/python python -m agentic_scorecard --target . --profile standard --static-only
PYTHONPATH=src/python python -m agentic_scorecard --target /path/to/target-repo --profile comprehensive --llm-live

# A2. Machine-readable reports (JSON, YAML, pure-scores CSV, scorecard CSV, agent brief)
python scorecard.py --target . --profile standard --format json -o report.json
python scorecard.py --target . --profile standard --format yaml -o report.yaml
python scorecard.py --target . --profile standard --format scores-csv -o scores.csv
python scorecard.py --target . --export-agent-report AGENT_BRIEF.yaml --agent-report-format yaml

# B. Launch interactive Web Command Center & Scan Manager (http://127.0.0.1:8765)
PYTHONPATH=src/python python -m agentic_scorecard --serve-portal . --port 8765

# C. Periodic longitudinal snapshot & regression check
node src/node/bin/agentic-scorecard.mjs --self --mode periodic --cadence weekly

# D. Pull Request diff gate & non-zero CI enforcement
node src/node/bin/agentic-scorecard.mjs --target . --mode pr-diff --check --min-score 6.5

# E. Ticket / Task Intent & Collateral Impact Check
node src/node/bin/agentic-scorecard.mjs --target . --mode ticket-intent --ticket TASK-21 --target-disciplines product,engineering-design --check

# F. Hydrate 4-level Judge Prompt & Adversarial Prosecutor Challenge
node src/node/bin/agentic-scorecard.mjs --prompt eng.solid.srp.file-cohesion
node src/node/bin/agentic-scorecard.mjs --adversarial-prompt eng.solid.srp.file-cohesion
```

---

## 4. Bring-Your-Own-LLM (BYO-LLM) & Turnkey Docker Compose Runtime

Configure credentials in git-ignored `.env` (copied from `.env.example`, **never committed**) or environment variables:

* **`ollama-local`** (default): `http://127.0.0.1:11434/api/chat` (`llama3.2:latest`, `qwen2.5-coder:7b`, `gemma4:latest`)
* **LM Studio (`openai-compatible`)**: `http://127.0.0.1:1234/v1/chat/completions`
* **vLLM / Remote OpenAI-Compatible (`openai-compatible`)**: `https://<host>/v1/chat/completions`
* **Anthropic (`anthropic`) / Gemini (`gemini`)**: via `REPO_SCORE_LLM_PROVIDER` + `REPO_SCORE_LLM_API_KEY`

Or launch a sandboxed 3-service container stack mounting your target repo **read-only (`:ro`)**:

```powershell
# Bundled Hugging Face GGUF / Ollama container (CPU or NVIDIA GPU auto-detected)
.\src\scripts\deploy_local_stack.ps1 -Target /path/to/your-repo -Mode bundled-llm
```

```bash
# Linux / macOS BYO host Ollama / Apple Metal or bundled container fallback
./src/scripts/deploy_local_stack.sh --target /path/to/your-repo --mode byo-host
```

---

## 5. Scoped Customization Precedence

1. **Industry Baseline**: `rubrics/tiers/{lite,standard,comprehensive,full-catalog}.manifest.json` and `rubrics/disciplines/<id>/`
2. **Repo Root Config**: `agentic-scorecard.config.json` (`strictness`, `horizon`, `disciplineWeights`, `components`, `customRubricPaths`)
3. **Subdirectory Overrides**: Local `.repo-score.json` inside any subdirectory for component-level reporting.
```

---

## 3. File 2: `.agents/rules/agentic-scorecard-governance.md`

```markdown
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
```

---

## 4. File 3: `AGENTS.md` Governance Section (`docs/templates/instructions/AGENTS.template.md`)

```markdown
# Drop-In Agent Instructions Template (`AGENTS.md` / `GEMINI.md`)

Copy this section into any repository's root `AGENTS.md` or `GEMINI.md` to govern AI coding agents with **Agentic Scorecard** (`@agent-habits/agentic-scorecard`):

```markdown
## Multi-Dimensional Governance & Scoring Gate (`Agentic Scorecard`)

This repository is governed by **Agentic Scorecard** (`@agent-habits/agentic-scorecard`) under a **Human-Above-the-Loop** workflow:

1. **Pre-Implementation Persona & Scoped Rules**:
   - Check root `agentic-scorecard.config.json` and any local subdirectory `.repo-score.json` before modifying files in a module.
2. **Multi-Dimensional Collateral Impact Check**:
   - Feature work must never degrade orthogonal disciplines (`Security`, `Reliability`, `Engineering Design` SRP file bounds, `Quality` test suites, `UX/Accessibility`, or `FinOps`).
3. **Mandatory Pre-PR Verification Routines**:
   - **PR Diff Gate**: Run `node src/node/bin/agentic-scorecard.mjs --target . --mode pr-diff --check` (or `PYTHONPATH=src/python python -m agentic_scorecard --target . --mode pr-diff --check`) to verify your changes do not cause a score regression.
   - **Ticket Intent Gate**: Run `node src/node/bin/agentic-scorecard.mjs --target . --mode ticket-intent --ticket <TICKET-ID> --check` to verify all brief deliverables and methodology constraints were fulfilled.
```
```

---

## 5. File 4: Starter `agentic-scorecard.config.json`

```json
{
  "extends": "lite",
  "projectName": "lightweight-starter-example",
  "minimumPassScore": 7.5,
  "blockOnRegression": true,
  "activeDisciplines": [
    "engineering-design",
    "quality",
    "user-experience"
  ]
}
```

---

## 6. File 5: Reference Comprehensive `agentic-scorecard.config.json`

```json
{
  "extends": "comprehensive",
  "projectName": "@agent-habits/agentic-scorecard",
  "primaryLanguage": "python",
  "scoringStrictness": "enterprise-strict",
  "planningHorizon": "next-step",
  "minimumPassScore": 6.5,
  "blockOnRegression": true,
  "commitPostureSnapshot": false,
  "postureSnapshotPath": ".scorecard/posture",
  "ownerDocsToFollow": [
    "AGENTS.md",
    "docs/FRAMEWORK_ARCHITECTURE.md",
    "docs/AGENT_HABITS_ALIGNMENT.md",
    "CONTRIBUTING.md"
  ],
  "ownerBestPractices": [
    "Python is the primary language of choice (src/python/agentic_scorecard/*.py and tests/python/), with Node.js/npm maintained as a synchronized polyglot companion.",
    "Enforce zero external runtime dependencies, <= 320 lines for core modules (<= 350 lines repo-wide), clean Markdown lint, and compact 8-directory root structure."
  ],
  "ignoreDirs": [],
  "excludePaths": [".scorecard/**"],
  "versionMigrations": {"renamedCriteria": {}, "deprecatedCriteria": []},
  "rollupWeights": {"repoWide": 0.30, "components": 0.70},
  "components": [
    {"id": "src/python", "path": "src/python", "maturity": "production", "weight": 2.0, "tags": ["core-engine", "python"], "scoreIndependently": true, "allowScoreDip": false, "children": [
      {"id": "src/python/agentic_scorecard", "path": "agentic_scorecard", "maturity": "production", "weight": 2.0, "tags": ["core-engine", "python"], "scoreIndependently": true, "allowScoreDip": false}
    ]},
    {"id": "src/node", "path": "src/node", "maturity": "production", "weight": 1.5, "tags": ["core-engine", "node"], "scoreIndependently": true, "allowScoreDip": false, "children": [
      {"id": "src/node/core", "path": "core", "maturity": "production", "weight": 1.5, "tags": ["core-engine", "node"], "scoreIndependently": true, "allowScoreDip": false},
      {"id": "src/node/presets", "path": "presets", "maturity": "production", "weight": 1.0, "tags": ["core-engine", "rubrics"], "scoreIndependently": true, "allowScoreDip": false},
      {"id": "src/node/probes", "path": "probes", "maturity": "production", "weight": 1.0, "tags": ["core-engine", "probes"], "scoreIndependently": true, "allowScoreDip": false},
      {"id": "src/node/reporters", "path": "reporters", "maturity": "production", "weight": 1.0, "tags": ["core-engine", "reporters"], "scoreIndependently": true, "allowScoreDip": false},
      {"id": "src/node/bin", "path": "bin", "maturity": "production", "weight": 0.8, "tags": ["cli"], "scoreIndependently": true, "allowScoreDip": false}
    ]},
    {"id": "src/portal", "path": "src/portal", "maturity": "production", "weight": 1.5, "tags": ["ui-web", "command-center", "portal"], "scoreIndependently": true, "allowScoreDip": false, "children": [
      {"id": "src/portal/app", "path": "app", "maturity": "production", "weight": 1.5, "tags": ["ui-web", "portal"], "scoreIndependently": true, "allowScoreDip": false}
    ]},
    {"id": "src/scripts", "path": "src/scripts", "maturity": "production", "weight": 0.8, "tags": ["scripts", "automation"], "scoreIndependently": true, "allowScoreDip": false},
    {"id": "docs", "path": "docs", "maturity": "production", "weight": 0.8, "tags": ["docs", "governance"], "scoreIndependently": true, "allowScoreDip": false, "children": [
      {"id": "docs/site", "path": "site", "maturity": "production", "weight": 1.0, "tags": ["ui-web", "docs-site"], "scoreIndependently": true, "allowScoreDip": false},
      {"id": "docs/assets", "path": "assets", "maturity": "production", "weight": 0.5, "tags": ["brand", "assets"], "scoreIndependently": true, "allowScoreDip": false},
      {"id": "docs/templates", "path": "templates", "maturity": "production", "weight": 0.5, "tags": ["templates"], "scoreIndependently": true, "allowScoreDip": false}
    ]},
    {"id": "rubrics", "path": "rubrics", "maturity": "production", "weight": 1.5, "tags": ["rubrics", "docs", "rubric-corpus"], "scoreIndependently": true, "allowScoreDip": false},
    {"id": "examples", "path": "examples", "maturity": "production", "weight": 0.6, "tags": ["examples", "docs"], "scoreIndependently": true, "allowScoreDip": false},
    {"id": "docker", "path": "docker", "maturity": "production", "weight": 0.8, "tags": ["infra-ci", "docker", "runtime"], "scoreIndependently": true, "allowScoreDip": false},
    {"id": "tests", "path": "tests", "maturity": "production", "weight": 1.2, "tags": ["tests"], "scoreIndependently": true, "allowScoreDip": false, "children": [
      {"id": "tests/python", "path": "python", "maturity": "production", "weight": 1.2, "tags": ["tests", "python"], "scoreIndependently": true, "allowScoreDip": false},
      {"id": "tests/node", "path": "node", "maturity": "production", "weight": 1.0, "tags": ["tests", "node"], "scoreIndependently": true, "allowScoreDip": false},
      {"id": "tests/e2e", "path": "e2e", "maturity": "production", "weight": 1.0, "tags": ["tests", "e2e", "python"], "scoreIndependently": true, "allowScoreDip": false}
    ]},
    {"id": ".agents", "path": ".agents", "maturity": "production", "weight": 0.8, "tags": ["agent-kit", "skills", "rules"], "scoreIndependently": true, "allowScoreDip": false},
    {"id": ".github", "path": ".github", "maturity": "production", "weight": 0.8, "tags": ["infra-ci"], "scoreIndependently": true, "allowScoreDip": false}
  ],
  "moduleScopes": [
    {
      "id": "src/python/agentic_scorecard",
      "path": "src/python/agentic_scorecard",
      "ownerRole": "Primary Python Core Engine & Rollup Architect",
      "maxFileLines": 320,
      "requiredDocs": ["docs/FRAMEWORK_ARCHITECTURE.md"],
      "customInstructions": "Primary Python core modules must remain 100% pure Python stdlib, deterministic, type-annotated, and <= 320 lines."
    },
    {
      "id": "src/node/core",
      "path": "src/node/core",
      "ownerRole": "Core Engine & Rollup Architect",
      "maxFileLines": 320,
      "requiredDocs": ["docs/FRAMEWORK_ARCHITECTURE.md"],
      "customInstructions": "Core engine modules must remain 100% pure, deterministic, and <= 320 lines."
    },
    {
      "id": "src/node/presets",
      "path": "src/node/presets",
      "ownerRole": "Taxonomy & Rubric Preset Curator",
      "maxFileLines": 350,
      "requiredDocs": ["docs/DISCIPLINE_AND_DOMAIN_CATALOG.md"],
      "customInstructions": "Preset builders must separate core, reliability/UX, governance, and extended industry catalogs."
    },
    {
      "id": "src/node/probes",
      "path": "src/node/probes",
      "ownerRole": "Deterministic Probe & Safety Engineer",
      "maxFileLines": 350,
      "requiredDocs": ["docs/AGENT_HABITS_ALIGNMENT.md"],
      "customInstructions": "Probes must be strictly read-only on target repositories with zero dynamic eval."
    },
    {
      "id": "src/node/reporters",
      "path": "src/node/reporters",
      "ownerRole": "Governance Visualization & Accessibility Lead",
      "maxFileLines": 350,
      "requiredDocs": ["docs/FRAMEWORK_ARCHITECTURE.md"],
      "customInstructions": "Reporters must output executive Markdown and zero-CDN WCAG-accessible HTML."
    },
    {
      "id": "src/portal",
      "path": "src/portal",
      "ownerRole": "Command Center Portal Lead",
      "maxFileLines": 350,
      "requiredDocs": ["src/portal/README.md", "src/portal/ROADMAP.md", "docs/BRAND_IDENTITY.md"],
      "customInstructions": "Portal assets must remain zero-CDN, dual-theme, <= 350 lines, and pass all Command Center UX checks."
    },
    {
      "id": "docs/site",
      "path": "docs/site",
      "ownerRole": "Static Docs Site & Brand Identity Lead",
      "maxFileLines": 2000,
      "requiredDocs": ["docs/BRAND_IDENTITY.md", "docs/AGENT_HABITS_CROSSLINKS.md"],
      "customInstructions": "Static GitHub Pages site must mirror Agent Habits Standard visual identity, pass all 12 docs-site UX/SEO/a11y/asset checks, and remain generated from <= 350-line reporter modules."
    },
    {
      "id": "tests",
      "path": "tests",
      "ownerRole": "Principal Verification & Structural CI Engineer",
      "maxFileLines": 350,
      "requiredDocs": ["CONTRIBUTING.md"],
      "customInstructions": "Test suites must verify code invariants, E2E flows, and repository structural hygiene."
    }
  ]
}
```
