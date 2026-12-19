# Configuration Dials, Orchestration Levers & Opinionated Defaults Guide

> **Audience:** Human Governors, SREs & AI Coding Agents
> **Architecture:** Orthogonal Scope/Depth, Scoped Overrides, Batch Orchestration & SRE Telemetry (`docs/FRAMEWORK_ARCHITECTURE.md`)

`agentic-scorecard` is **opinionated by default**—it works out of the box with zero configuration—while exposing clear, documented **dials, levers, and toggles** for teams and agents who want fine-grained control over scope, depth, batching, weights, and model providers.

---

## 1. Evaluation Scope & Depth Dials (Orthogonal Axes)

| Dial / Flag | Default (Opinionated) | Options | Effect |
|:--- |:---: |:--- |:--- |
| `--profile` (Depth) | `comprehensive` | `lite` \| `standard` \| `comprehensive` | Scales from `9` anchor criteria (`< 80 ms`) → `14` category criteria → `24` exhaustive criteria. |
| `--disciplines` (Scope) | All 9 Core | Comma-separated IDs (e.g., `engineering-design,quality`) | Evaluates only selected Disciplines; can combine with `--all-disciplines` (`14` disciplines). |
| `--domains` (Scope) | All in Discipline | Comma-separated Domain IDs | Surgical evaluation of specific Domains (e.g., `eng.solid`). |
| `--evidence-track` | `internal` | `internal` \| `external` \| `combined` | Separates fast local repo checks (`internal-repo`) from external API/telemetry (`external-operational`). |
| `--mode` (Routine) | `once` | `once` \| `periodic` \| `pr-diff` \| `ticket-intent` | Switches between point-in-time snapshot, trend tracking, PR regression blocking, and ticket brief verification. |

---

## 2. Governance Gate & Prioritization Levers (`repo-score.config.json`)

| Config Key | Default | What It Controls |
|:--- |:---: |:--- |
| `scoringStrictness` / `--strictness` | `enterprise-strict` | Calibration curve: `enterprise-strict` (quadratic Gartner AAA scale — 8.5–10 reserved for AAA enterprise maturity), `balanced` (`p=1.35`), or `lenient` (`1:1` raw). |
| `planningHorizon` / `--horizon` | `next-step` | Target horizon & backlog focus: `conservative` (`5` items, lowest-first), `next-step` (`8` items, balanced-leverage + quick wins, realistic single sprint), `quarterly` (`15` items), `aaa-north-star` (`40` items). |
| `minimumPassScore` | `6.5` (`enterprise-strict`) | Minimum composite `1.00–10.00` score required for `--check` to exit `0`. |
| `blockOnRegression` | `true` | Blocks PRs when any Discipline drops below baseline in `pr-diff` mode. |
| `disciplineWeights` | `1.0x–1.5x` | Overrides macro Discipline rollup weights (e.g., boost `reliability` or `security` to `2.0x`). |
| `moduleScopes` / `.repo-score.json` | Root defaults | Sets per-directory `maxFileLines` (e.g., `320` in `src/python/agentic_scorecard` & `src/node/core`), `requiredDocs`, and custom agent instructions. |
| `--sdlc` | `evolution` | Weights Next-Step priorities by SDLC phase (`inception`, `development`, `hardening`, `production`, `evolution`). |

---

## 3. Model Provider & Context Batching Orchestration Dials (`orchestrator.py` & `.env`)

Ollama is only one example of a local or remote model server. Configure **any** local or remote provider via `.env` (git-ignored) or `llm-endpoints.template.json`:

| Dial / Env Var | Default | Options & Purpose |
|:--- |:---: |:--- |
| `REPO_SCORE_LLM_PROVIDER` | `ollama-local` | `ollama-local` \| `openai-compatible` (OpenAI, vLLM, LM Studio, Groq, OpenRouter, Together, Azure) \| `anthropic` \| `gemini` \| `custom-http` |
| `REPO_SCORE_LLM_BASE_URL` | `http://127.0.0.1:11434/api/chat` | Any local or remote HTTPS endpoint URL. |
| `REPO_SCORE_LLM_MODEL` | `llama3.2:latest` | Model identifier (e.g. `qwen3-coder:30b`, `gpt-4.1`, `claude-3-7-sonnet-latest`, `gemini-2.5-pro`). |
| `REPO_SCORE_LLM_TEMPERATURE` | `0.0` | Keep at `0.0` for repeatable, deterministic rubric scoring. |
| `batchStrategy` | `by-directory` | `by-directory` \| `by-discipline` \| `by-criterion` — controls how files and src/scripts are grouped into model context batches. |
| `maxBatchChars` | `12000` | Character/token budget per batch (`~3,000` tokens) so local 8k models and remote 128k models never overflow. |
| `maxFilesPerBatch` | `6` | Maximum files/scripts fed into a single model batch call. |
| `maxExcerptLinesPerFile` | `90` | Leading lines extracted per file per batch to preserve focus and minimize token waste. |
| `adversarialCrossCheck` | `true` | Routes scores `< 9.5` or `10.0` claims through a secondary Prosecutor model (`REPO_SCORE_ADVERSARIAL_MODEL`). |

---

## 4. SRE Observability & Verification Commands

```bash
# 1. Inspect SRE phase timings, ms/file throughput, and directory coverage:
python -m agentic_scorecard --sre-report

# 2. Run pure-Python structure, file-size, JSON & AST lint gate:
python -m agentic_scorecard --lint-structure --check

# 3. Run zero-LLM static scoring across any tier:
python -m agentic_scorecard --target . --profile lite --static-only

# 4. Run live local or remote model evaluation using your git-ignored .env:
python -m agentic_scorecard --target . --llm-live

# 5. Export focused single-iteration sprint backlog (or full quarterly roadmap):
python -m agentic_scorecard --target . --export-backlog docs/IMPORTED_BACKLOG.md --horizon next-step
```

* **Why `next-step` uses `balanced-leverage` over pure `lowest-first`:** Pure lowest-only sprints risk skipping failing high-weight gatekeepers and high-ROI mid-band quick wins (`5.0–7.4`). `next-step` blends weakest high-leverage criteria with easy wins in an achievable `<= 8`-item sprint; pass `--horizon conservative` for strict `lowest-first` (`<= 5` items).
