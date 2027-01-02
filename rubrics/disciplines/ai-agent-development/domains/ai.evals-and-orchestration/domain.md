---
id: ai.evals-and-orchestration
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: "Principal AI Evals & Model Orchestration Architect"
  personality: Treats LLM evaluation as rigorous engineering—demanding batched context, calibration anchors, and adversarial cross-examination.
  expertise:
    - Anti-Inflation Judge Calibration
    - Adversarial Prosecutor Prompts
    - Provider-Agnostic Batch Orchestration
    - Multi-Agent Debate
docsToFollow:
  - src/python/agentic_scorecard/orchestrator.py
  - src/python/agentic_scorecard/live_pipeline.py
  - src/node/core/adversarial-auditor.mjs
categories:
  - id: ai.eval.calibration-and-orchestration
    title: "Judge Calibration, Batched Inference & Multi-Agent Debate"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: "AI Evaluation & Orchestration Judge"
      personality: Scrutinizes judge grounding, token-budgeted batching, and multi-agent debate execution.
      expertise:
        - Judge Calibration
        - Batched Live Inference
        - Multi-Agent Debate
    docsToFollow:
      - src/python/agentic_scorecard/live_pipeline.py
      - src/node/core/adversarial-auditor.mjs
    bestPractices:
      - Enforce detractor + nextStep requirements on all < 9.5 scores and execute Primary + Adversarial passes via batched context.
    considerations:
      - Keep provider transports decoupled so Ollama, OpenAI, Anthropic, and Gemini work uniformly.
    evaluationMethods:
      - Test adversarial auditor caps, provider envelopes, and live Ollama pipeline outputs
    criteriaIds:
      - ai.eval.adversarial-anti-inflation-calibration
      - ai.orch.provider-agnostic-batched-execution
      - ai.orch.multi-agent-debate-readiness
      - ai.cs.alignment-and-redteam-eval-harness
---

# Model Evaluation, Calibration & Orchestration

## Summary

Checks provider-agnostic LLM orchestration, batched execution, multi-agent adversarial review readiness, and anti-inflation calibration.

## What It Means

AI judges are anchored to concrete rubrics, challenged by counter-evidence, and work across Ollama, OpenAI-compatible, or hosted APIs.

## Why It Matters

Prevents single-model sycophancy, inflated 9/10 rubber-stamping, and vendor lock-in.

## Justification

Unchecked LLM graders reliably flatter authors unless calibrated with explicit rubrics and adversarial counter-checks.

## Perspectives & Trade-offs

- **Canonical origin**: Informed by LLM-as-a-Judge research, Anthropic eval guidance, and multi-perspective debate calibration.
- **Pragmatic delivery**: Start with deterministic static grounding, add one adversarial prompt check, and expand to multi-agent debate on high-risk repos.
- **When to relax**: Deterministic `--static-only` runs bypass LLM orchestration entirely while keeping rubric calibration intact.

## References & Further Reading

- **[Demystifying Evals for AI Agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)** — Anthropic (`article`, Graders & Calibration)
  - *Why read:* Practical guide to mixing deterministic checks with calibrated model-based graders.
  - *Agent research hint:* Check adversarial audit logic, rubric grounding, and provider abstraction.
- **[Judging LLM-as-a-Judge](https://arxiv.org/abs/2306.05685)** — Zheng et al. (`paper`, Position & Self-Enhancement Bias)
  - *Why read:* Documents systematic biases that require anchored rubrics and cross-examination.
  - *Agent research hint:* Verify scoring guards against inflation, missing evidence, and provider lock-in.

## Best Practices

- Pair every Primary Chair score with an Adversarial Prosecutor review and verifiable evidence citations.
- Orchestrate both local (Ollama) and remote providers behind uniform envelopes.

## Considerations

- Single-turn vibes-based prompting inflates scores; adversarial cross-examination exposes gaps.

## Evaluation Methods

- Verify adversarial auditor, orchestrator batching, live pipeline, and debate readiness
