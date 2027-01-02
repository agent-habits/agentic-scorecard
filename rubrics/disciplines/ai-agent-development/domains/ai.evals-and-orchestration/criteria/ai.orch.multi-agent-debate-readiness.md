---
id: ai.orch.multi-agent-debate-readiness
weight: 0.85
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ai-multi-agent-debate"
component: multi-agent-debate
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Checks whether an automated 3-agent debate loop (Proposer Chair -> Adversarial Prosecutor -> Chief Arbiter synthesizing disputed criteria) is implemented beyond 2-pass batch review."
persona:
  role: Multi-Agent Debate Designer
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Structured Agent Debate
    - Chief Arbiter Synthesis
    - Dispute Transcripts
docsToFollow:
  - src/portal/ROADMAP.md
  - src/python/agentic_scorecard/live_pipeline.py
  - src/node/core/adversarial-auditor.mjs
slotAnchors:
  msp: "Single-turn adversarial prompt export (`--adversarial-prompt`)."
  benchmark: "2-model Proposer + Adversarial Prosecutor review running per batch (`live_pipeline.py`)."
  aaa: "Complete automated 3-agent debate runner (Proposer -> Prosecutor -> Chief Arbiter) emitting auditable resolution transcripts."
  low: Single LLM prompt acting as both author and sole unchallenged judge.
  high: "Dedicated `debate.py` orchestrating 3 distinct roles with Chief Arbiter tie-breaking on disputed criteria."
---

# Multi-Agent Automated Debate Orchestrator

## Summary

Evaluates multi-agent automated debate orchestrator within Model Evaluation, Calibration & Orchestration (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: 2-model Proposer + Adversarial Prosecutor review running per batch (`live_pipeline.py`). Weak posture looks like: Single LLM prompt acting as both author and sole unchallenged judge.

## Why It Matters

Meeting this bar strengthens model evaluation, calibration & orchestration outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because multi-agent automated debate orchestrator represents a distinct, verifiable capability inside AI & Agentic Development Governance that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Multi-Agent Debate & Society of Mind Evaluation, Adversarial Role Separation.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Separate Proposer, Adversarial Prosecutor, and Chief Arbiter roles with persistent debate transcripts on challenged scores.
- **When to relax**: Apply proportionally — ` remains only partially realized until the dedicated Chief Arbiter synthesis stage is implemented; score strictly without inflation.

## References & Further Reading

- **[NIST AI Risk Management Framework (AI RMF 1.0)](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Govern, Map, Measure, Manage)
  - *Why read:* Establishes structured lifecycle accountability and measurement for AI-assisted systems.
  - *Agent research hint:* Evaluate `ai.orch.multi-agent-debate-readiness` (internal-repo) against: 2-model Proposer + Adversarial Prosecutor review running per batch (`live_pipeline.py`).
- **[Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)** — Anthropic (`article`, Workflows, Guardrails & Simplicity)
  - *Why read:* Advocates simple, composable, inspectable agent workflows over opaque autonomous loops.
  - *Agent research hint:* Inspect agent instruction files, tool permissions, retry bounds, and fallback paths for simplicity and safety.

## Best Practices

- Separate Proposer, Adversarial Prosecutor, and Chief Arbiter roles with persistent debate transcripts on challenged scores.

## Considerations

- ` remains only partially realized until the dedicated Chief Arbiter synthesis stage is implemented; score strictly without inflation.

## Evaluation Methods

- Inspect debate orchestrator implementation vs. backlog status.

## Improvement Playbook

- Step 1: Configure distinct proposer, adversarial prosecutor, and chief arbiter personas
- Step 2: Trigger multi-round debate selectively on disputed or low-confidence criteria
- Step 3: Persist full debate transcripts linked from the evidence ledger
