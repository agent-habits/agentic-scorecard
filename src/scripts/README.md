# `src/scripts/` — Automation & Runtime Helper Scripts

Python scripts are the primary cross-platform entry points (Windows PowerShell/CMD, macOS, Linux). Shell (`.sh`) and PowerShell (`.ps1`) scripts are optional thin wrappers.

## Script Index

| Script | Platform | Purpose | Copy-Paste Example (from repo root) |
| :--- | :--- | :--- | :--- |
| `deploy_local_stack.py` | All (primary) | Bootstraps Docker Compose (`scoring-service`, `scoring-db`, optional `llm-runtime`) | `python src/scripts/deploy_local_stack.py --target . --mode byo-host` |
| `deploy_local_stack.ps1` | Windows | Thin PowerShell wrapper calling `deploy_local_stack.py` | `./src/scripts/deploy_local_stack.ps1 -Target . -Mode byo-host` |
| `deploy_local_stack.sh` | macOS/Linux | Thin bash wrapper calling `deploy_local_stack.py` | `./src/scripts/deploy_local_stack.sh --target . --mode byo-host` |
| `docker_service_entrypoint.py` | Container | Runs both Scoring HTTP API (`:8780`) and Command Center Portal (`:8765`) inside Docker | Invoked by `docker/Dockerfile.scoring-service` |
| `audit_rubric_corpus.py` | All | Runs YAML rubric corpus lint & self-score report | `python src/scripts/audit_rubric_corpus.py --help` |
| `benchmark_service_arch.py` | All | Benchmarks local/service scoring throughput and latency | `python src/scripts/benchmark_service_arch.py --help` |
| `push_repo_delta.py` | All | Helper to push target repository files into the Scoring Service HTTP API | `python src/scripts/push_repo_delta.py --help` |
| `ui_clickthrough_audit.mjs` | All (Node) | Zero-dependency headless Chrome/Edge CDP interactive click-through UX auditor | Invoked by `python scorecard.py --audit-ui-e2e` |
| `run-local.ps1` | Windows | Thin PowerShell helper for local runs | `./src/scripts/run-local.ps1` |
| `run-local.sh` | macOS/Linux | Thin bash helper for local runs | `./src/scripts/run-local.sh` |

## Recommended Entry Point

Prefer `python scorecard.py ...` from the repository root (run `python scorecard.py modes` for the full command table and `python scorecard.py docker --help` for Docker options).
