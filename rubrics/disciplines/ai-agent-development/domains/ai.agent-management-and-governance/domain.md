---
id: ai.agent-management-and-governance
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Agent Customization & Governance Lead"
  personality: Rigorous inspector of agent operating instructions, skill modularity, and prompt-to-PR lineage.
  expertise:
    - SKILL.md Architecture
    - AGENTS.md Contracts
    - Prompt Ledgers
    - Earned Autonomy
docsToFollow:
  - AGENTS.md
  - .agents/skills/agentic-scorecard/SKILL.md
  - docs/VISION_AND_ORIGIN.md
categories:
  - id: ai.gov.instructions-skills-and-traceability
    title: "In-Repo Agent Instructions, Skills & Prompt Traceability"
    weight: 1.0
    tiers:
      - lite
      - standard
      - comprehensive
    origin: core
    persona:
      role: In-Repo Agent Governance Auditor
      personality: Verifies that any agent entering the repo inherits clear boundaries, skills, and human-led workflows.
      expertise:
        - Agent Onboarding
        - Progressive Disclosure Skills
        - Human-Led Process
    docsToFollow:
      - AGENTS.md
      - docs/VISION_AND_ORIGIN.md
    bestPractices:
      - "Provide root `AGENTS.md`, `.agents/skills/*/SKILL.md`, `.agents/rules/*.md`, and `docs/VISION_AND_ORIGIN.md`."
    considerations:
      - "Internal repository evidence track (`internal-repo`)."
    evaluationMethods:
      - Internal repository probe checks across skills, rules, and prompt ledger
    criteriaIds:
      - ai.gov.agent-instructions-and-skills
      - ai.gov.blind-replay-and-atomic-change-clarity
      - ai.gov.developer-guardrails-and-review-process
      - ai.gov.human-led-prompt-traceability
      - ai.gov.knowledge-base-and-earned-autonomy
      - ai.gov.human-above-the-loop-policy-coauthoring
---

# Agent Instructions, Skills & Human-Led Traceability

## Summary

Evaluates whether AI coding agents work inside clear root instructions, scoped skills, atomic change rules, and human-led prompt traceability.

## What It Means

A fresh agent entering the repo immediately reads `AGENTS.md`, respects branch/test rules, and submits changes explainable without chat history.

## Why It Matters

Prevents agents from inventing incompatible conventions or flooding reviewers with opaque multi-concern diffs.

## Justification

Unbounded agent edits scale defect volume far faster than human reviewers can catch manually.

## Perspectives & Trade-offs

- **Canonical origin**: Draws from emerging `AGENTS.md` / skills standards, NIST AI RMF governance, and blind-replay PR review discipline.
- **Pragmatic delivery**: Keep root instructions short and enforceable, decompose domain playbooks into skills, and link decisions to human intent.
- **When to relax**: Human-only repos with zero AI coding usage can keep instruction files minimal while retaining clear CONTRIBUTING docs.

## References & Further Reading

- **[AGENTS.md Specification](https://agents.md/)** — AGENTS.md Community (`standard`, Repository Agent Guidance)
  - *Why read:* Standardizes concise, discoverable operating instructions for coding agents.
  - *Agent research hint:* Inspect root instruction files, modular skills, and blind-replay PR clarity.
- **[NIST AI RMF: Govern](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Accountability & Oversight)
  - *Why read:* Establishes human accountability over AI-assisted engineering workflows.
  - *Agent research hint:* Check whether prompt intent, rules, and review gates trace back to humans.

## Best Practices

- Maintain structured `AGENTS.md`, progressive-disclosure `SKILL.md` files, and verbatim human prompt ledgers.

## Considerations

- Criteria in this domain are 100% verifiable from internal repository artifacts (`internal-repo`).

## Evaluation Methods

- Deterministic internal-repo file, ledger, and skill checks
