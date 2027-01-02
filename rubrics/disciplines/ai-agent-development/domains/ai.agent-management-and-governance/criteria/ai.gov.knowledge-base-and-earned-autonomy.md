---
id: ai.gov.knowledge-base-and-earned-autonomy
weight: 0.9
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ai-knowledge-autonomy"
component: knowledge-and-autonomy
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Verifies structured Knowledge & Proposal Triage Ledger (`knowledge.py`, `docs/KNOWLEDGE_AND_PROPOSALS_REGISTER.md`) computing Earned Agent Autonomy tier strictly from verified repo health without inflation."
persona:
  role: "Earned Autonomy & Knowledge Architect"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Earned Autonomy (Agent Habits)
    - Persistent Agentic Memory
    - Empirical Trust Calibration
docsToFollow:
  - src/python/agentic_scorecard/knowledge.py
  - docs/AGENT_HABITS_ALIGNMENT.md
  - docs/FRAMEWORK_ARCHITECTURE.md
slotAnchors:
  msp: Human reviews all agent changes manually via PRs.
  benchmark: Earned Autonomy level is computed deterministically from verified test, lint, and governance scores.
  aaa: Full structured Knowledge Base + Earned Autonomy state machine driving CI permissions dynamically with audit trails.
  low: Granting blind auto-merge autonomy regardless of repo health or broken tests.
  high: "`compute_earned_autonomy_profile` calibrating `LEVEL_3_GUIDED_BUILDER` vs `LEVEL_4_TRUSTED_STEWARD` from verified scores."
---

# Persistent Knowledge Base & Earned Autonomy Calibration

## Summary

Evaluates persistent knowledge base & earned autonomy calibration within Agent Instructions, Skills & Human-Led Traceability (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Earned Autonomy level is computed deterministically from verified test, lint, and governance scores. Weak posture looks like: Granting blind auto-merge autonomy regardless of repo health or broken tests.

## Why It Matters

Meeting this bar strengthens agent instructions, skills & human-led traceability outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because persistent knowledge base & earned autonomy calibration represents a distinct, verifiable capability inside AI & Agentic Development Governance that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Agent Habits Earned Autonomy Model, Evidence-Gated Privilege Escalation.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Ground agent autonomy levels strictly in empirical composite score, AST lint pass, and collaborative compliance.
- **When to relax**: Apply proportionally — Lower calibrated scores must cleanly downgrade Earned Autonomy rather than granting unearned trust.

## References & Further Reading

- **[NIST AI Risk Management Framework (AI RMF 1.0)](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Govern, Map, Measure, Manage)
  - *Why read:* Establishes structured lifecycle accountability and measurement for AI-assisted systems.
  - *Agent research hint:* Evaluate `ai.gov.knowledge-base-and-earned-autonomy` (internal-repo) against: Earned Autonomy level is computed deterministically from verified test, lint, and governance scores.
- **[Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)** — Anthropic (`article`, Workflows, Guardrails & Simplicity)
  - *Why read:* Advocates simple, composable, inspectable agent workflows over opaque autonomous loops.
  - *Agent research hint:* Inspect agent instruction files, tool permissions, retry bounds, and fallback paths for simplicity and safety.

## Best Practices

- Ground agent autonomy levels strictly in empirical composite score, AST lint pass, and collaborative compliance.

## Considerations

- Lower calibrated scores must cleanly downgrade Earned Autonomy rather than granting unearned trust.

## Evaluation Methods

- Inspect `knowledge.py` and `test_12_knowledge_ledger_and_earned_autonomy`.

## Improvement Playbook

- Step 1: Anchor autonomy grants to verified composite scores and lint gate pass history
- Step 2: Automatically downgrade permissions when regressions or gate failures occur
- Step 3: Persist architectural learnings inside versioned repo knowledge bases
