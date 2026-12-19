# Docker Compose Self-Provisioned Runtime

Run `Agentic Scorecard` locally as a self-contained three-part container stack mounting your target repository **read-only** (`:ro`):

* **`llm-runtime`** (`profiles: ["bundled-llm"]`): Pulls Ollama or Hugging Face GGUF models (`hf.co/<org>/<repo>:Q4_K_M`) into persistent `llm_model_cache` with optional NVIDIA GPU reservation (`docker-compose.gpu.yml`).
* **`scoring-service`**: Mounts the target repository read-only at `/workspace/target:ro` and serves the **Command Center Portal** (`http://127.0.0.1:8765/`) + **Scoring API** (`http://127.0.0.1:8780/v1/health`).
* **`scoring-db`**: Persists longitudinal SQLite WAL runs in `scoring_db_data` (with an optional `postgres-db` Compose profile).

---

## Mode A: Bundled Container LLM (`bundled-llm`)

Ideal when the host does not have Ollama installed or needs repeatable Hugging Face GGUF models pulled automatically:

```powershell
# Windows PowerShell (auto-detects NVIDIA GPU vs CPU container profile)
.\src\scripts\deploy_local_stack.ps1 -Target /path/to/your-repo -Mode bundled-llm
```

```bash
# Linux / macOS with explicit Hugging Face GGUF pull
python src/scripts/deploy_local_stack.py --target /path/to/your-repo --mode bundled-llm \
  --primary-model hf.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF:Q4_K_M
```

---

## Mode B: Bring-Your-Own Host / Remote LLM (`byo-host`)

Connect the containerized Command Center to Ollama on host (`host.docker.internal:11434`, recommended on Apple Silicon Metal), **LM Studio** (`http://host.docker.internal:1234/v1/chat/completions`), vLLM, OpenAI-compatible, Anthropic, or Gemini endpoints configured in `.env`:

```bash
# Linux / macOS using host Ollama / LM Studio
./src/scripts/deploy_local_stack.sh --target /path/to/your-repo --mode byo-host

# Direct docker compose override pointing at host LM Studio
REPO_SCORE_LLM_PROVIDER=openai-compatible \
REPO_SCORE_LLM_BASE_URL=http://host.docker.internal:1234/v1/chat/completions \
REPO_SCORE_PRIMARY_MODEL=qwen2.5-coder-7b-instruct \
TARGET_REPO_PATH=/path/to/your-repo \
docker compose -f docker/docker-compose.yml up -d scoring-service
```

Preview the exact generated Compose command & resolved env without invoking Docker:

```bash
python src/scripts/deploy_local_stack.py --target /path/to/your-repo --dry-run --json
```

| Environment Variable | Default | Purpose |
|:--- |:--- |:--- |
| `TARGET_REPO_PATH` | `..` | Target repository mounted read-only (`/workspace/target:ro`) |
| `REPO_SCORE_LLM_PROVIDER` | `ollama-local` | `ollama-local`, `openai-compatible`, `anthropic`, or `gemini` |
| `REPO_SCORE_LLM_BASE_URL` | `http://host.docker.internal:11434/api/chat` | Model chat/completions URL (`llm-runtime:11434` in `bundled-llm`) |
| `REPO_SCORE_PRIMARY_MODEL` | `qwen2.5-coder:7b` | Primary Discipline Chair model or Hugging Face `hf.co/...` tag |
| `REPO_SCORE_ADVERSARIAL_MODEL` | `gemma4:latest` | Independent Adversarial Prosecutor model |
| `PORTAL_PORT` / `API_PORT` | `8765` / `8780` | Web Command Center UI & REST/JSON ingestion API ports |
