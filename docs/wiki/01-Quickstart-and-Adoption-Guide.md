# 01 — Quickstart & External Project Adoption Guide

`Agentic Scorecard` is built to run inside any repository in under 60 seconds with **zero external PyPI or npm runtime dependencies**.

> **Registry Availability:** PyPI (`pip install agentic-scorecard`) and npm (`npx @agent-habits/agentic-scorecard`) registry packages are **Coming Soon**. Today, run directly from a repository clone, `pip install -e .`, or the Offline Markdown `.zip` Kit.

---

## 1. Five Ways to Bring `Agentic Scorecard` Into Your Project

### Method A: Web Command Center & Scan Manager (`--serve-portal`)

Launch the interactive local portal to register workspaces, switch dark/light themes, check Ollama connectivity, inspect rubrics/diffs, and trigger static or live LLM scans from your browser (works identically on Windows PowerShell, macOS, and Linux):

```text
python scorecard.py --serve-portal . --port 8765
```

### Method B: Direct Python or Node CLI Scan

```text
# 1. Python primary engine ($0 static scan or live BYO-LLM scan)
python scorecard.py --target /path/to/your-repo --profile standard --static-only
python scorecard.py --target /path/to/your-repo --profile comprehensive --llm-live

# 2. Companion Node.js CLI
node src/node/bin/agentic-scorecard.mjs --target . --profile lite --no-write
node src/node/bin/agentic-scorecard.mjs --target . --profile comprehensive
```

### Method C: Self-Provisioned Docker Compose (`bundled-llm` or `byo-host`)

Deploy `scoring-service` (mounts target repo `:ro`), SQLite WAL `scoring-db`, and optional containerized Hugging Face GGUF / Ollama runtime (`llm-runtime`):

```text
# Portal + API using host Ollama or static checks (zero LLM container)
python scorecard.py docker --target /path/to/your-repo --mode byo-host

# Portal + API + bundled Ollama LLM container
python scorecard.py docker --target /path/to/your-repo --mode bundled-llm

# Stop containers
python scorecard.py docker --action down
```

Optional shell wrappers are also available (`.\src\scripts\deploy_local_stack.ps1` on PowerShell, `./src/scripts/deploy_local_stack.sh` on bash). See [`docker/README.md`](../../docker/README.md) and [`.env.example`](../../.env.example) for LM Studio, OpenAI-compatible, Anthropic, and Gemini BYO presets.

### Method D: Drop-In Root `agentic-scorecard.config.json` & Subdirectory `.repo-score.json`

Add an `agentic-scorecard.config.json` at your repo root to tune strictness, horizon, custom extensions, and module scopes:

```json
{
  "schemaVersion": "1.2.0",
  "customConfigVersion": "1.0.0",
  "extends": "standard",
  "projectName": "my-production-app",
  "minimumPassScore": 7.5,
  "ownerDocsToFollow": ["AGENTS.md", "docs/ARCHITECTURE.md"],
  "moduleScopes": [
    {
      "id": "src/node/core",
      "path": "src/node/core",
      "ownerRole": "Core Domain Architect",
      "maxFileLines": 320,
      "customInstructions": "Core domain logic must remain pure and <= 320 lines."
    }
  ]
}
```

### Method E: Drop-In Agent Plugin & Optional GitHub Actions CI Check

Install `.agents/skills/agentic-scorecard/SKILL.md`, `.agents/rules/`, and `.env.example` into any repo in one command:

```text
python scorecard.py --install-plugin /path/to/your-repo
```

> **Optional — Requires Human Controller Opt-In:** Do not add `.github/workflows/agentic-scorecard.yml` automatically. PR workflows consume GitHub Actions minutes (potential cost on private repos/org quotas), and hosted runners have **no LLM out of the box** — default CI runs deterministic static checks (`--static-only` / `--no-llm`) at `$0` LLM cost, while live AI scoring requires separate human-configured secrets or self-hosted runners.

If your human controller opts into automated CI checks (add `--check` only when they also want blocking PR builds):

```yaml
- name: Run Agentic Scorecard (Optional Static Check)
  run: python scorecard.py --target . --profile standard --static-only
```

### Method F: Machine-Readable Reports (JSON, YAML & Pure Scores CSV)

Emit structured outputs directly for coding agents, CI jobs, spreadsheets, or BI pipelines (see [`docs/MACHINE_READABLE_REPORT_FORMATS.md`](../MACHINE_READABLE_REPORT_FORMATS.md)):

```bash
python scorecard.py --target . --profile standard --format json -o report.json
python scorecard.py --target . --profile standard --format yaml -o report.yaml
python scorecard.py --target . --profile standard --format scores-csv -o scores.csv
python scorecard.py --target . --export-agent-report agent-brief.yaml
```
