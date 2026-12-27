# Docker Compose Self-Provisioned Runtime

Run `Agentic Scorecard` locally as a self-contained container stack that mounts your target repository **read-only** (`:ro`) and serves:

- **Command Center Portal:** `http://127.0.0.1:8765/`
- **Scoring API Health:** `http://127.0.0.1:8780/v1/health`
- **SQLite Persistence:** `scoring_db_data` volume (with optional `postgres-db` Compose profile)
- **Optional Bundled Ollama:** `llm-runtime` (`profiles: ["bundled-llm"]`) pulling Ollama or Hugging Face GGUF models (`hf.co/<org>/<repo>:Q4_K_M`) into persistent `llm_model_cache`

## Copy-Paste Commands (Windows, macOS, Linux)

Run from the root of `agentic-scorecard`. No `PYTHONPATH=`, `.sh`, or `.ps1` wrapper required:

```text
# 1. Start Portal + API (uses host Ollama if running, or static checks with zero LLM setup)
python scorecard.py docker --target . --mode byo-host

# 2. Start Portal + API + bundled Ollama LLM container (auto-detects NVIDIA GPU vs CPU)
python scorecard.py docker --target . --mode bundled-llm

# 3. Check container status or stop everything
python scorecard.py docker --action status
python scorecard.py docker --action down

# 4. Preview the resolved Docker Compose command and env without starting anything
python scorecard.py docker --target . --mode byo-host --dry-run --json
```

Target a different repository by passing its path to `--target`:

```text
python scorecard.py docker --target /path/to/your-repo --mode byo-host
```

Or invoke Docker Compose directly (no Python needed on the host):

```text
docker compose -f docker/docker-compose.yml up -d --build
docker compose -f docker/docker-compose.yml down
```

## Optional Shell Wrappers

- **Windows PowerShell:** `.\src\scripts\deploy_local_stack.ps1 -Target . -Mode bundled-llm` (stop with `-Action down`)
- **Linux / macOS:** `./src/scripts/deploy_local_stack.sh --target . --mode bundled-llm`

## Custom Models & Bring-Your-Own Endpoints

Pass a Hugging Face GGUF tag in `bundled-llm` mode:

```text
python scorecard.py docker --target . --mode bundled-llm --primary-model hf.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF:Q4_K_M
```

Connect to host Ollama (`host.docker.internal:11434`, recommended on Apple Silicon Metal), **LM Studio** (`http://host.docker.internal:1234/v1/chat/completions`), vLLM, Anthropic, or Gemini using environment variables (or `.env`):

| Environment Variable | Default | Purpose |
| :--- | :--- | :--- |
| `TARGET_REPO_PATH` | `..` | Target repository mounted read-only (`/workspace/target:ro`) |
| `REPO_SCORE_LLM_PROVIDER` | `ollama-local` | `ollama-local`, `openai-compatible`, `anthropic`, or `gemini` |
| `REPO_SCORE_LLM_BASE_URL` | `http://host.docker.internal:11434/api/chat` | Model chat/completions URL (`llm-runtime:11434` in `bundled-llm`) |
| `REPO_SCORE_PRIMARY_MODEL` | `qwen2.5-coder:7b` | Primary Discipline Chair model or Hugging Face `hf.co/...` tag |
| `REPO_SCORE_ADVERSARIAL_MODEL` | `gemma4:latest` | Independent Adversarial Prosecutor model |
| `PORTAL_PORT` / `API_PORT` | `8765` / `8780` | Web Command Center UI & REST/JSON ingestion API ports |
