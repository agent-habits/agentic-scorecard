---
id: habits.h3.explicit-permission-boundaries
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.0
evidenceSource: internal-repo
probeId: "probe:agent-habits-config-and-governance"
component: agent-habits-config
tierEvaluation:
  lite: Anchored under bounded-role check in lite tier.
  standard: Verifies explicit forbidden actions, read-only mounts, and scoped limits in .agents/rules/ and config.
  comprehensive: Audits strict enforcement of permission boundaries, zero bypass paths, and read-only repo probes.
persona:
  role: "Habits 1 & 3 Configuration & Governance Assessor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Bounded Role Personas
    - Permission Boundaries
    - Governance Configuration
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - AGENTS.md
  - agentic-scorecard.config.json
slotAnchors:
  msp: Basic agent instructions state what the agent should and should not do.
  benchmark: Explicit permission boundaries, scoped rules, and a completed Agent Habits Self-Evaluation are present.
  aaa: "Full Configuration mastery: 4-level bounded Chair Personas (Habit 1), explicit read-only & non-bypass constraints (Habit 3), scoped rules, and custom user governance hooks."
  low: Unbounded autonomous agent prompt with implicit permissions and no escalation rules.
  high: "`docs/AGENT_HABITS_ALIGNMENT.md` + `.agents/rules/agentic-scorecard-governance.md` + `agentic-scorecard.config.json`."
operationalNote: Static rules define declared constraints; runtime tool sandboxing must still be verified operationally.
---

# Habit 3 Explicit Constraints & Permission Boundaries

## Summary

Evaluates habit 3 explicit constraints & permission boundaries within Habit 3: Explicit Constraints (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Explicit permission boundaries, scoped rules, and a completed Agent Habits Self-Evaluation are present. Weak posture looks like: Unbounded autonomous agent prompt with implicit permissions and no escalation rules.

## Why It Matters

Meeting this bar strengthens habit 3: explicit constraints outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because habit 3 explicit constraints & permission boundaries represents a distinct, verifiable capability inside Agentic Systems Habits & Governance (`agent-habits.github.io`) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Agent Habits 1 & 3 (Explicit Constraints & Bounded Roles), Least-Privilege Agent Configs.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Declare bounded roles, explicit constraints, deferral rules, and completed Agent Habits Self-Evaluation.
- **When to relax**: Apply proportionally — Evaluates Configuration + Governance evidence inside the repository.

## References & Further Reading

- **[The Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H1 through H7 Overview)
  - *Why read:* Canonical definition and rationale for all seven behavioral habits evaluated across this discipline.
  - *Agent research hint:* Evaluate `habits.h3.explicit-permission-boundaries` (internal-repo) against: Explicit permission boundaries, scoped rules, and a completed Agent Habits Self-Evaluation are present.
- **[Human-in-the-Loop & Operational Safety — Google SRE](https://sre.google/sre-book/automation-at-google/)** — Google SRE (`guide`, Automation & Toil Reduction)
  - *Why read:* Explains why safe automation preserves operator visibility, overrides, and gradual autonomy.
  - *Agent research hint:* Check both static configuration signals and operational evidence tracks separately without conflating them.

## Best Practices

- Declare bounded roles, explicit constraints, deferral rules, and completed Agent Habits Self-Evaluation.

## Considerations

- Evaluates Configuration + Governance evidence inside the repository.

## Evaluation Methods

- Check `docs/AGENT_HABITS_ALIGNMENT.md`, `AGENTS.md`, `.agents/rules/`, and `agentic-scorecard.config.json`.

## Improvement Playbook

- Step 1: Declare explicit repository scope, forbidden mutations, and escalation triggers in rules
- Step 2: Complete a structured Agent Habits self-evaluation checked into docs
- Step 3: Keep role boundaries synchronized between human agreements and agent config files
