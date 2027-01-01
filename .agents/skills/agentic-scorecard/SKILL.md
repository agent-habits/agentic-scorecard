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
