# Example 1: Lightweight Starter (`lite` Profile)

For small utilities, scripts, or budget-sensitive projects, use the `lite` profile (`rubrics/presets/lite.rubric.json`). It evaluates **3 Core Disciplines** (`Engineering Design`, `Quality`, `UX/DX`) in under `200ms` with **$0 LLM token cost**.

## Quickstart Command

```bash
node src/node/bin/agentic-scorecard.mjs --target /path/to/your-project --profile lite --no-write
```

See [`repo-score.config.json`](repo-score.config.json) for a drop-in configuration file.
