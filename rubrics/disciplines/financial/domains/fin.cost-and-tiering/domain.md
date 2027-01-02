---
id: fin.cost-and-tiering
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Token & CI FinOps Lead"
  personality: Eliminates wasteful compute and unnecessary LLM token burn.
  expertise:
    - Tiered Governance Profiles
    - Deterministic Pre-Filtering
    - Token Budget Batching
docsToFollow:
  - docs/LIGHTWEIGHT_VS_COMPREHENSIVE.md
  - src/python/agentic_scorecard/orchestrator.py
categories:
  - id: fin.econ.lightweight-and-fast
    title: "Tiered Profiles, LLM Token Budgets & Fast Feedback"
    weight: 1.0
    tiers:
      - lite
      - standard
      - comprehensive
    origin: core
    persona:
      role: "Efficiency & Token Budget Auditor"
      personality: Measures token spend, execution speed, and sliding-scale proportionality.
      expertise:
        - Lightweight Governance
        - Context Window Economics
    docsToFollow:
      - docs/LIGHTWEIGHT_VS_COMPREHENSIVE.md
      - src/python/agentic_scorecard/orchestrator.py
    bestPractices:
      - "Support 5-gear sliding scale (`Gear 1 $0` up to `Gear 5 multi-model`) with explicit max-character and max-file caps."
    considerations:
      - Adapted from reference repositories Track B E1/E4 efficiency standards.
    evaluationMethods:
      - Inspect rubrics/presets/, sliding-scale engine, and batch orchestrator
    criteriaIds:
      - fin.econ.lightweight-profile-availability
      - fin.econ.llm-token-budget-and-batching
      - fin.econ.ci-compute-and-fast-feedback
---

# Tiered Profile Economics & Token Budgeting

## Summary

Checks whether governance provides fast zero-LLM tiers, bounded token batching, and lean CI feedback loops to prevent runaway costs.

## What It Means

Teams can run a free instant `lite` check locally, save tokens via batching/caching, and reserve heavy LLM audits for major reviews.

## Why It Matters

Keeps AI-assisted scoring affordable on local laptops and predictable across dozens of CI repositories.

## Justification

Treating every PR as a maximal LLM job wastes tokens and encourages engineers to disable checks.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in FinOps Foundation unit-economics and DORA fast-feedback engineering.
- **Pragmatic delivery**: Run deterministic static analyzers first and gate expensive LLM calls behind explicit flags or nightly schedules.
- **When to relax**: One-time deep audits may intentionally disable batch caps when exhaustive coverage is worth the cost.

## References & Further Reading

- **[FinOps Framework](https://www.finops.org/framework/)** — FinOps Foundation (`guide`, Optimize Cloud & AI Usage)
  - *Why read:* Promotes matching spend deliberately to business value and tiering.
  - *Agent research hint:* Verify lite/static-only modes, caching, and configurable batch caps exist.
- **[OpenAI / LLM Token Optimization Concepts](https://cloud.google.com/architecture/framework/cost-optimization)** — Google Cloud AI (`guide`, Caching & Cost Control)
  - *Why read:* Covers right-sizing compute and minimizing redundant processing.
  - *Agent research hint:* Check CI triggers and LLM batching/caching defaults for waste.

## Best Practices

- Maintain lite, standard, and comprehensive presets compiled cleanly without duplication.
- Budget LLM batches strictly.

## Considerations

- Deterministic probes should do 80%+ of the heavy lifting at $0 token cost.

## Evaluation Methods

- Verify preset tiers, 5-gear sliding scale, and token-budgeted batch orchestration
