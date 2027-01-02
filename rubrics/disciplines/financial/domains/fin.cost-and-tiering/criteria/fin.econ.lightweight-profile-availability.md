---
id: fin.econ.lightweight-profile-availability
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:tiered-profiles"
component: tiered-presets
tierEvaluation:
  lite: "Verifies compiled `lite.rubric.json` runs at $0 token cost with fast deterministic anchor criteria."
  standard: "Verifies `lite`, `standard`, and `comprehensive` presets plus `docs/LIGHTWEIGHT_VS_COMPREHENSIVE.md` graduation guidance."
  comprehensive: Audits 5-gear sliding-scale transitions, single-source Markdown compilation into tier subsets, and CI token-cost budget controls.
persona:
  role: Tiered Governance Economist
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Cost-Proportional Governance
    - Preset Architecture
    - Sliding Scale Depth
docsToFollow:
  - docs/LIGHTWEIGHT_VS_COMPREHENSIVE.md
  - docs/FRAMEWORK_ARCHITECTURE.md
industryStandards:
  - FinOps Unit Economics
  - Tiered Quality-Gate Cost Engineering
  - Zero-Cost Local Baseline Execution
slotAnchors:
  msp: Single default rubric configuration exists.
  benchmark: Multiple configurations (lite, standard, full) are compiled cleanly from shared sources.
  aaa: "Schema-validated single-source presets (`lite`, `standard`, `comprehensive`, `full-catalog`), 5-gear sliding scale, and automated CI cost-budget enforcement."
  low: Monolithic expensive evaluation that costs $5 of LLM tokens on every trivial commit.
  high: "`rubrics/presets/lite.rubric.json` running 9 core anchor criteria at $0 cost and < 200ms latency."
---

# Tiered Lightweight (`lite`), Balanced (`standard`) & Enterprise (`comprehensive`) Profiles

## Summary

Requires a fast, zero-LLM, low-token `lite` scoring tier so anyone can run instant governance checks locally or in CI without API keys.

## What It Means

Good: `--profile lite --static-only` executes in under a couple of seconds with zero network calls or token spend. Bad: refusing to run without a paid frontier LLM endpoint.

## Why It Matters

Removes cost and latency barriers so developers run checks constantly instead of skipping them.

## Justification

Fast free feedback loops are what make governance stick across solo developers, OSS projects, and large teams.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in FinOps unit-economics and DORA fast-feedback engineering.
- **Pragmatic delivery**: Keep `lite` focused on the highest-signal deterministic anchors across all 10 maturity ranks.
- **When to relax**: Deep qualitative reviews legitimately use `standard`/`comprehensive` + live LLM passes when requested.

## References & Further Reading

- **[FinOps Framework — Optimization](https://www.finops.org/framework/)** — FinOps Foundation (`guide`, Right-Sizing Workloads)
  - *Why read:* Advocates matching compute spend to the actual depth needed.
  - *Agent research hint:* Confirm `lite` tier runs offline with zero LLM dependencies and clear timing.
- **[DORA: Fast Feedback](https://dora.dev/capabilities/continuous-integration/)** — DORA (`guide`, Continuous Integration)
  - *Why read:* Faster check loops directly improve developer flow and stability.
  - *Agent research hint:* Benchmark static-only lite execution speed and determinism.

## Best Practices

- Ship single-source compiled `lite`, `standard`, and `comprehensive` presets with clear graduation guidance.

## Considerations

- Lite profile must run with $0 token cost and < 500ms latency.

## Evaluation Methods

- Verify presets in `rubrics/presets/` and `docs/LIGHTWEIGHT_VS_COMPREHENSIVE.md`.

## Improvement Playbook

- Step 1: Anchor `lite` tier to fast deterministic static probes requiring zero token spend
- Step 2: Provide progressive `standard` and `comprehensive` expansion packs
- Step 3: Validate strict cost/latency graduation across all tiers in regression tests
