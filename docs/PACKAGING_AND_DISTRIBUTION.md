# Polyglot Packaging, Distribution & Instruction Bundle Guide — `Agentic Scorecard`

> **Status:** Authoritative Multi-Ecosystem Packaging & Adoption Reference (`v1.0.0`)
> **Registry Availability:** Public npm (`npx @agent-habits/agentic-scorecard`) and PyPI (`pip install agentic-scorecard`) registry packages are **Coming Soon** (not yet published). Run today from a repository clone, `pip install -e .`, `node src/node/bin/agentic-scorecard.mjs`, GitHub Actions (`uses: ./`), or the Offline Markdown `.zip` Kit.

---

## 1. Overview: Every Way to Consume or Import `Agentic Scorecard`

| # | Distribution Channel | Primary Manifest / Entrypoint | Current Status & How Adopters Run It |
|:---: |:--- |:--- |:--- |
| **1** | **Standalone Python CLI** (`>= 3.9`) | [`pyproject.toml`](../pyproject.toml) & [`src/python/agentic_scorecard/`](../src/python/agentic_scorecard/__init__.py) | **Available now:** `PYTHONPATH=src/python python -m agentic_scorecard --target .` or `pip install -e .` (PyPI: **Coming Soon**) |
| **2** | **Companion Node.js CLI** (`>= 18`) | [`package.json`](../package.json) & [`src/node/bin/agentic-scorecard.mjs`](../src/node/bin/agentic-scorecard.mjs) | **Available now:** `node src/node/bin/agentic-scorecard.mjs --target .` (npm: **Coming Soon**) |
| **3** | **Air-Gapped Offline Markdown `.zip`** | `python -m agentic_scorecard --export-zip` (`.repo-scoring/exports/`) | **Available now:** Generated on demand with tier, discipline, `.agents/`, templates, and docs toggles |
| **4** | **Downloadable Site & CI Bundles** | [`docs/site/downloads/`](site/downloads/) & [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) | **Available now:** Single-file Markdown/JSON bundles and bootstrapper scripts |
| **5** | **GitHub Composite Action** | [`action.yml`](../action.yml) | **Available now (local `./`) / Planned Marketplace tag:** automated PR governance gate |
| **6** | **Self-Provisioned Docker Compose** | [`docker/docker-compose.yml`](../docker/docker-compose.yml) | **Available now (`docker compose`):** Bundled `llm-runtime` Ollama or BYO-LLM + `:ro` target mount |
| **7** | **AI Coding Agent Plugin Kit** | [`.agents/skills/agentic-scorecard/SKILL.md`](../.agents/skills/agentic-scorecard/SKILL.md) | **Available now:** Discovered automatically by Antigravity, Codex, Claude Code, Cursor & Copilot |

---

## 2. Node.js Package Structure & Planned `npm` Channel (`@agent-habits/agentic-scorecard`)

[`package.json`](../package.json) is configured as a zero-dependency ES Module (`"type": "module"`) exposing:

* **CLI Binary (`bin`)**: Maps `agentic-scorecard` to `./src/node/bin/agentic-scorecard.mjs`.
* **Subpath Exports (`exports`)**: `"."` (`./src/node/index.mjs`), `"./presets/*"` (`./rubrics/presets/*`), and `"./schemas/*"` (`./rubrics/schema/*`).

```bash
# Run locally from a clone today
node src/node/bin/agentic-scorecard.mjs --target . --mode once --profile standard
node src/node/bin/agentic-scorecard.mjs --export-bundle /path/to/target-repo

# Verify tarball packaging locally (maintainer pre-flight before npm publish)
npm pack --dry-run
```

---

## 3. Python Package Structure & Planned `PyPI` Channel (`agentic-scorecard`)

* **[`pyproject.toml`](../pyproject.toml)**: Standard PEP 621 manifest with zero external third-party runtime dependencies (`requires-python = ">=3.9"`), mapping `src/python/agentic_scorecard` and console script `agentic-scorecard = "agentic_scorecard.cli:main"`.

```bash
# Editable local install (works offline with zero dependencies)
pip install -e .
agentic-scorecard --target . --profile standard
```

```python
import agentic_scorecard

loop_audit = agentic_scorecard.audit_collaborative_loop(".")
rubric = agentic_scorecard.load_rubric_preset("comprehensive")
agentic_scorecard.export_instruction_bundle("./my-target-repo")
```

---

## 4. Cloning, Offline `.zip` Bundles & GitHub CI Artifacts

```bash
# Option A: Clone and export instruction kit into any target project
git clone https://github.com/agent-habits/agentic-scorecard.git
PYTHONPATH=agentic-scorecard/src/python python -m agentic_scorecard --install-plugin /path/to/your-project

# Option B: Generate a custom on-demand Offline ZIP archive into .repo-scoring/exports/
PYTHONPATH=agentic-scorecard/src/python python -m agentic_scorecard --export-zip --zip-tier standard --zip-disciplines agent-habits,security
```

Whenever `npm run score:self` or CI runs, text/JSON bundles are generated in [`docs/site/downloads/`](site/downloads/), the on-demand offline archive is built in `.repo-scoring/exports/`, and uploaded by [`.github/workflows/ci.yml`](../.github/workflows/ci.yml):

* **`agentic-scorecard-instruction-set-bundle`**: `AGENTIC_SCORECARD_INSTRUCTIONS_BUNDLE.md`, `agentic-scorecard-instructions-bundle.json`, `.repo-scoring/exports/agentic-scorecard-offline-kit.zip`, `.agents/`, and `docs/templates/`.
* **`agentic-scorecard-governance-site-and-reports`**: Static site (`docs/site/`), canonical assets (`docs/assets/`), and runtime `.repo-scoring/reports/` telemetry.
