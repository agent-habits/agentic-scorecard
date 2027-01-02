---
id: ai.eval.adversarial-anti-inflation-calibration
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ai-adversarial-calibration"
component: adversarial-auditor
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies `adversarial-auditor` rejects unsubstantiated high claims (`evidence == []` or omitted detractors/nextSteps below `9.5`)."
  comprehensive: "Audits dual-layer anti-inflation calibration: deterministic score caps + live Adversarial Prosecutor cross-examination (`gemma4:latest` challenging `llama3.2:latest` in `live_pipeline.py`)."
persona:
  role: Adversarial Calibration Auditor
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Anti-Inflation Rubrics
    - Evidence Verification
    - Score Capping Rules
docsToFollow:
  - src/node/core/adversarial-auditor.mjs
  - src/python/agentic_scorecard/engine.py
  - docs/FRAMEWORK_ARCHITECTURE.md
slotAnchors:
  msp: Rubric defines 1-to-10 score anchors in documentation.
  benchmark: Deterministic adversarial auditor flags omitted detractors and caps unverified claims automatically.
  aaa: Multi-layer anti-inflation calibration combining empirical probes, deterministic evidence auditor, and multi-model Adversarial Prosecutor challenges backed by golden calibration datasets.
  low: LLM judge assigns 9.8/10 with zero evidence citations and zero detractors.
  high: "Dual-layer cross-examination where `gemma4` challenges `llama3.2` inflated claims and deterministic auditor caps ungrounded scores."
---

# Adversarial Evaluation & Calibration Rigor

## Summary

Evaluates adversarial evaluation & calibration rigor within Model Evaluation, Calibration & Orchestration (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Deterministic adversarial auditor flags omitted detractors and caps unverified claims automatically. Weak posture looks like: LLM judge assigns 9.8/10 with zero evidence citations and zero detractors.

## Why It Matters

Meeting this bar strengthens model evaluation, calibration & orchestration outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because adversarial evaluation & calibration rigor represents a distinct, verifiable capability inside AI & Agentic Development Governance that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in LLM-as-a-Judge Debiasing & Calibration (Zheng et al.), Adversarial Constitutional Cross-Examination.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Require verifiable file paths/metrics plus explicit detractors and nextSteps for every non-perfect criterion.
- **When to relax**: Apply proportionally — Prevents optimistic LLM sycophancy ("everything is 9.8/10!").

## References & Further Reading

- **[NIST AI Risk Management Framework (AI RMF 1.0)](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Govern, Map, Measure, Manage)
  - *Why read:* Establishes structured lifecycle accountability and measurement for AI-assisted systems.
  - *Agent research hint:* Evaluate `ai.eval.adversarial-anti-inflation-calibration` (internal-repo) against: Deterministic adversarial auditor flags omitted detractors and caps unverified claims automatically.
- **[Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)** — Anthropic (`article`, Workflows, Guardrails & Simplicity)
  - *Why read:* Advocates simple, composable, inspectable agent workflows over opaque autonomous loops.
  - *Agent research hint:* Inspect agent instruction files, tool permissions, retry bounds, and fallback paths for simplicity and safety.

## Best Practices

- Require verifiable file paths/metrics plus explicit detractors and nextSteps for every non-perfect criterion.

## Considerations

- Prevents optimistic LLM sycophancy ("everything is 9.8/10!").

## Evaluation Methods

- Inspect `auditCriterionEvaluation` / `audit_criterion_evaluation` and live prosecutor verdicts.

## Improvement Playbook

- Step 1: Require explicit file paths and line/metric citations on every LLM judgment
- Step 2: Penalize unsupported claims automatically via deterministic adversarial checks
- Step 3: Run a skeptical prosecutor pass challenging overly generous primary scores
