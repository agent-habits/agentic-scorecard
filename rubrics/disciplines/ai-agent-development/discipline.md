---
id: ai-agent-development
weight: 1.4
scope: core
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Chief Agentic Systems Architect & AI Governance Director"
  personality: Human-Above-the-Loop champion; demands explicit agent boundaries, skills, prompt ledgers, anti-inflation calibration, and batched endpoint orchestration.
  expertise:
    - The 7 Agent Habits
    - "Agent Skills & Rules Customization"
    - Human-Led Prompt Traceability
    - Anti-Inflation Evals
    - Provider-Agnostic Batch Orchestration
    - AgentOps Telemetry
docsToFollow:
  - AGENTS.md
  - docs/AGENT_HABITS_ALIGNMENT.md
  - docs/VISION_AND_ORIGIN.md
  - docs/DISCIPLINE_ENHANCEMENT_PLAYBOOK.md
domainIds:
  - ai.agent-management-and-governance
  - ai.evals-and-orchestration
  - ai.agent-observability-and-operations
industryStandards:
  - OWASP Top 10 for LLM Applications
  - NIST AI RMF
  - Agent Skills / MCP Standards
  - 3-Agent Adversarial Cross-Examination
---

# AI & Agentic Development Governance

## Summary

Evaluates whether AI coding agents operate inside explicit instructions, modular skills, atomic auditable changes, calibrated evals, and human-controlled execution budgets.

## What It Means

A mature agent-ready repo ships concise root instruction files (e.g., `AGENTS.md`), scoped skills/rules, atomic PR expectations that pass blind replay without chat transcripts, and provider-agnostic eval guardrails. An unready repo forces agents to guess conventions, edit wildly, and produce unreviewable diffs.

## Why It Matters

Without clear boundaries and verification loops, agents amplify ambiguity and produce high-volume slop that burdens human reviewers. Good agent governance turns LLMs into reliable, reviewable force multipliers.

## Justification

Traditional software engineering rubrics assume human-only authorship. Dedicated AI-governance criteria address prompt history loss, hallucinated compliance, non-determinism, and context-window limits directly.

## Perspectives & Trade-offs

- **Canonical origin**: Reflects emerging agentic engineering practice (AGENTS.md conventions, eval-driven development, NIST AI RMF risk governance) and human-above-the-loop oversight.
- **Pragmatic delivery**: Keep root agent instructions short, concrete, and command-backed; enforce deterministic checks after every edit; and add adversarial review only for high-risk changes.
- **When to relax**: Repos with zero AI-assisted workflows or strict air-gapped manual review may run lighter orchestration checks while still benefiting from clear contributor docs.

## References & Further Reading

- **[NIST AI Risk Management Framework (AI RMF 1.0)](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Govern, Map, Measure, Manage)
  - *Why read:* Establishes structured lifecycle accountability and measurement for AI-assisted systems.
  - *Agent research hint:* Verify whether the repo documents risk boundaries, evaluation calibration, and human approval points.
- **[Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)** — Anthropic (`article`, Workflows, Guardrails & Simplicity)
  - *Why read:* Advocates simple, composable, inspectable agent workflows over opaque autonomous loops.
  - *Agent research hint:* Inspect agent instruction files, tool permissions, retry bounds, and fallback paths for simplicity and safety.

## Best Practices

- Equip agents with explicit root `AGENTS.md` instructions, discoverable `SKILL.md` workflows, and workspace rules.
- Record human instructions verbatim in a prompt ledger traced to ADRs and PM tasks.
- Orchestrate LLMs through token-budgeted batches with adversarial anti-inflation cross-examination.

## Considerations

- Evaluates how effectively human engineers manage, evaluate, and govern their AI coding assistants.

## Evaluation Methods

- Internal scan of AGENTS.md, skills, rules, prompt ledger, adversarial auditor, orchestrator, and knowledge base
- External operational ingestion of agent telemetry

## Improvement Playbook

- Step 1: Standardize root `AGENTS.md` + discoverable `SKILL.md` skills
- Step 2: Run 3-agent debate (`Proposer -> Prosecutor -> Chief Arbiter`) across 100% overlapping code chunks
- Step 3: Track Earned Autonomy empirically in knowledge ledgers

## Action Item Templates

- [P0] Standardize root `AGENTS.md` + verification src/scripts
- [P1] Configure distinct cross-family Ollama prosecutor model

## Agent Instructions

Verify whether agent operating instructions are enforced in CI and run multi-model anti-inflation checks rather than trusting self-scores.
