---
id: habits.h5.outcome-config-and-planning
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:habits.h5.outcome-config-and-planning"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Verifies presence of outcome/handoff planning docs and PR/governance templates.
  comprehensive: Scores graduated repo readiness across planning docs, handoff templates, telemetry/governance configs, and CI-backed verification.
persona:
  role: Agent Habits Outcome-Readiness Assessor
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Agent Habits Habit 5
    - "System-Outcome Readiness & Configuration"
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - CONTRIBUTING.md
slotAnchors:
  msp: Repository includes at least one planning doc, contributor guide, or agent instruction framing expected outcomes.
  benchmark: PR/issue handoff templates and governance configs explicitly capture quality targets and operational checks.
  aaa: Full repo readiness combining outcome-oriented configs, handoff templates, and automated CI health verification (paired with live ops feeds for 9+).
  low: No outcome goals, handoff templates, governance configs, or CI health checks exist in the repository.
  high: "`AGENTS.md` + `.github/PULL_REQUEST_TEMPLATE.md` + `agentic-scorecard.config.json` + automated CI health & test gates."
---

# Habit 5 Outcome-Oriented Configs, SLOs & Handoff Planning

## Summary

Evaluates habit 5 outcome-oriented configs, slos & handoff planning within Habit 5: Optimizes for System Outcomes (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: PR/issue handoff templates and governance configs explicitly capture quality targets and operational checks. Weak posture looks like: No outcome goals, handoff templates, governance configs, or CI health checks exist in the repository.

## Why It Matters

Meeting this bar strengthens habit 5: optimizes for system outcomes outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because habit 5 outcome-oriented configs, slos & handoff planning represents a distinct, verifiable capability inside Agentic Systems Habits & Governance (`agent-habits.github.io`) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Agent Habits Habit 5 (Optimizes for System Outcomes), SLO & Handoff-Driven Engineering.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Encode outcome targets, handoff checklists, and governance configs directly in the repository before connecting live runtime telemetry.
- **When to relax**: Apply proportionally — Measures configuration and planning readiness (considered -> templated -> CI-backed). Live outcome proof remains tracked separately under external-operational telemetry.

## References & Further Reading

- **[The Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H1 through H7 Overview)
  - *Why read:* Canonical definition and rationale for all seven behavioral habits evaluated across this discipline.
  - *Agent research hint:* Evaluate `habits.h5.outcome-config-and-planning` (internal-repo) against: PR/issue handoff templates and governance configs explicitly capture quality targets and operational checks.
- **[Human-in-the-Loop & Operational Safety — Google SRE](https://sre.google/sre-book/automation-at-google/)** — Google SRE (`guide`, Automation & Toil Reduction)
  - *Why read:* Explains why safe automation preserves operator visibility, overrides, and gradual autonomy.
  - *Agent research hint:* Check both static configuration signals and operational evidence tracks separately without conflating them.

## Best Practices

- Encode outcome targets, handoff checklists, and governance configs directly in the repository before connecting live runtime telemetry.

## Considerations

- Measures configuration and planning readiness (considered -> templated -> CI-backed). Live outcome proof remains tracked separately under external-operational telemetry.

## Evaluation Methods

- Deterministic inspection of outcome/handoff docs, PR/issue templates, governance configs, and system-health CI workflows.

## Improvement Playbook

- Step 1: Add outcome and handoff guidelines in `AGENTS.md`, `CONTRIBUTING.md`, or `docs/`
- Step 2: Add `.github/PULL_REQUEST_TEMPLATE.md` capturing verification, risk, and handoff notes
- Step 3: Add `agentic-scorecard.config.json` (or SLO/telemetry templates) and wire automated test/health checks in CI
