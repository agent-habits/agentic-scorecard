---
id: financial
weight: 1.0
scope: core
origin: core
tiers:
  - lite
  - standard
  - comprehensive
persona:
  role: "Chief FinOps & Resource Efficiency Architect"
  personality: Frugal, high-leverage, maximizing governance signal per dollar, token, and millisecond.
  expertise:
    - Agent Token Economics
    - CI Compute Optimization
    - Lightweight Profiling
    - Zero-Cost Local Execution
    - Storage Hygiene
docsToFollow:
  - docs/LIGHTWEIGHT_VS_COMPREHENSIVE.md
  - docs/FRAMEWORK_ARCHITECTURE.md
  - docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md
domainIds:
  - fin.cost-and-tiering
  - fin.bundle-and-storage-efficiency
  - fin.roi-and-maintenance-cost
industryStandards:
  - FinOps Foundation Framework
  - Token-Budgeted Batching
  - "Caching & Deduplication Discipline"
---

# Financial, Token & Computational Efficiency

## Summary

Evaluates compute, LLM token, CI minute, bundle-size, and maintenance efficiency so governance delivers high signal per dollar and per minute.

## What It Means

Financially disciplined repos offer fast zero-LLM local checks, cache and batch expensive AI calls, avoid unnecessary third-party dependencies, and keep build artifacts lean. Wasteful repos run slow expensive LLM loops for deterministic checks, bloat bundles, and trigger redundant CI runs.

## Why It Matters

Unbounded token usage, heavy CI minutes, and dependency sprawl compound silently as repositories scale. Efficient defaults keep tools accessible for solo developers on local hardware while saving meaningful cloud budgets for larger organizations.

## Justification

Governance that costs too much in tokens, time, or maintenance gets turned off. Tracking cost-to-signal efficiency ensures the framework stays sustainable in daily engineering workflows.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in FinOps Foundation principles (visibility, optimization, unit economics) and lean software engineering principles minimizing waste and total cost of ownership.
- **Pragmatic delivery**: Push every deterministic check to zero-cost static code first; reserve LLM budget strictly for nuanced judgment, trade-offs, and ambiguous narrative review.
- **When to relax**: During one-off migration audits or deep incident investigations, spending extra compute or token budget for thoroughness is often cheaper than missing a critical defect.

## References & Further Reading

- **[FinOps Framework Principles](https://www.finops.org/framework/principles/)** — FinOps Foundation (`guide`, Core Principles)
  - *Why read:* Establishes shared accountability and unit-cost thinking across engineering and operations.
  - *Agent research hint:* Verify whether tiered profiles, caching, and static-only modes minimize unnecessary token or CI spend.
- **[Twelve-Factor App — Dependencies & Build](https://12factor.net/dependencies)** — Adam Wiggins (`guide`, II. Dependencies & V. Build, Release, Run)
  - *Why read:* Explains explicit, minimal dependency boundaries that keep maintenance and CI costs predictable.
  - *Agent research hint:* Check dependency manifests and bundle sizes for bloat, unused packages, or redundant tooling.

## Best Practices

- Provide a $0 token-cost lightweight profile.
- Execute deterministic probes before invoking expensive LLM calls.
- Keep artifact sizes compact and budget LLM context batches explicitly.

## Considerations

- Small or budget-constrained projects must be able to run governance at near-zero cost without token waste.

## Evaluation Methods

- Profile cost & speed verification
- Artifact footprint audit
- LLM batch token-budget inspection

## Improvement Playbook

- Step 1: Run `$0` deterministic static probes + chunk cache before invoking LLMs
- Step 2: Exclude generated UI/vendor/lockfiles cleanly via `agentic-scorecard.config.json`
- Step 3: Cache LLM batches by content SHA-256 in SQLite

## Action Item Templates

- [P1] Configure `excludePaths` & `numCtx` budgets in `agentic-scorecard.config.json`
- [P2] Reuse SHA-256 cached chunks across incremental runs

## Agent Instructions

Flag token/compute waste, duplicate files, or missing excludes and quantify the savings concrete config changes bring.
