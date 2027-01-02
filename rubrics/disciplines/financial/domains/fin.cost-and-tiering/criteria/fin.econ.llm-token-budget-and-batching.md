---
id: fin.econ.llm-token-budget-and-batching
weight: 0.95
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:fin-llm-batching"
component: llm-orchestrator
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies `plan_llm_context_batches` enforces `max_batch_chars`, `max_files_per_batch`, and local Ollama ($0 API spend) support."
  comprehensive: "Audits multi-provider batch orchestration (`ollama-local`, `openai-compatible`, `anthropic`, `gemini`), fallback static gating before LLM spend, and live token/latency recording."
persona:
  role: LLM Token Economics Engineer
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Context Window Budgeting
    - File Batching
    - Zero-Cost Local Ollama Support
docsToFollow:
  - src/python/agentic_scorecard/orchestrator.py
  - docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md
  - .env.example
industryStandards:
  - FinOps LLM Token Governance
  - Adaptive Context Chunking
  - Local-First Inference Economics
slotAnchors:
  msp: Basic environment config lets users choose an LLM model name.
  benchmark: Deterministic file/directory batch planner with explicit char and file limits plus local Ollama execution.
  aaa: Hard per-run token/dollar circuit breakers, deterministic chunked batching across local/remote providers, and per-batch cost telemetry.
  low: Stuffing 500KB of raw repository text into a cloud API call on every save with zero limits.
  high: "`plan_llm_context_batches(max_batch_chars=12000, max_files_per_batch=6)` pairing static pre-filtering with local Ollama execution."
---

# LLM Context Token Budgeting, Batching & Local Endpoint Economics

## Summary

Checks whether live LLM scoring chunks inputs thoughtfully, caps context/batch sizes, caches unchanged chunks, and reports token/cost telemetry.

## What It Means

Good: configurable `maxBatches`, content-addressed chunk caching, context-token display, and explicit model selection. Bad: dumping an entire monorepo blindly into every prompt.

## Why It Matters

Prevents runaway API bills, local VRAM exhaustion, and silent context truncation.

## Justification

Unbounded prompts fail unpredictably on larger repositories while wasting tokens on unchanged files.

## Perspectives & Trade-offs

- **Canonical origin**: Informed by LLM context-engineering research and FinOps cost-visibility principles.
- **Pragmatic delivery**: Cache unchanged chunks, chunk files with small overlaps, and surface live context/token estimates before dispatch.
- **When to relax**: Small repos fitting comfortably inside one context window still benefit from caching and explicit timeout caps.

## References & Further Reading

- **[Effective Context Engineering for AI Agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)** — Anthropic (`article`, High-Signal Context Budgets)
  - *Why read:* Explains why curated, budgeted context improves both accuracy and cost.
  - *Agent research hint:* Inspect chunking, caching, maxBatches config, and token telemetry.
- **[FinOps for AI](https://www.finops.org/wg/finops-for-ai/)** — FinOps Foundation (`guide`, Token Unit Economics)
  - *Why read:* Establishes practical visibility and guardrails for AI workload spend.
  - *Agent research hint:* Check whether batch limits and caching prevent redundant LLM calls.

## Best Practices

- Never dump an entire repository blindly into an LLM prompt; group files deterministically under strict char/file budgets and support free local Ollama endpoints.

## Considerations

- Prevents runaway token bills and context overflow crashes on real repositories.

## Evaluation Methods

- Inspect `orchestrator.py`, `llm.py`, and batch unit tests.

## Improvement Playbook

- Step 1: Pre-filter and deduplicate candidate files deterministically before prompt assembly
- Step 2: Enforce `max_batch_chars` and chunk large modules cleanly without blind truncation
- Step 3: Support free local Ollama/llama.cpp runtimes alongside optional remote APIs
