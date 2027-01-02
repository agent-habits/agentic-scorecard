---
id: habits.cfg.bounded-role-and-explicit-constraints
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: true
minRequiredScore: 8.5
evidenceSource: internal-repo
probeId: "probe:agent-habits-config-and-governance"
component: agent-habits-config
tierEvaluation:
  lite: "Verifies `AGENTS.md`, `agentic-scorecard.config.json`, and `docs/AGENT_HABITS_ALIGNMENT.md` define bounded roles and explicit constraints."
  standard: "Verifies 4-level bounded Chair Personas (Habit 1), explicit permission boundaries (Habit 3), and scoped module rules (`.agents/rules/`)."
  comprehensive: "Audits full Configuration + Governance alignment across `AGENTS.md`, `rules/AGENTS.md`, `agentic-scorecard.config.json`, scoped `.repo-score.json`, and custom user constraint hooks."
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
industryStandards:
  - "Agent Habits 1 & 3 (Explicit Constraints & Bounded Roles)"
  - Least-Privilege Agent Configs
  - Declarative Rule Scoping
slotAnchors:
  msp: Basic agent instructions state what the agent should and should not do.
  benchmark: Explicit permission boundaries, scoped rules, and a completed Agent Habits Self-Evaluation are present.
  aaa: "Full Configuration mastery: 4-level bounded Chair Personas (Habit 1), explicit read-only & non-bypass constraints (Habit 3), scoped rules, and custom user governance hooks."
  low: Unbounded autonomous agent prompt with implicit permissions and no escalation rules.
  high: "`docs/AGENT_HABITS_ALIGNMENT.md` + `.agents/rules/agentic-scorecard-governance.md` + `agentic-scorecard.config.json`."
---

# Habit 1 Bounded Roles & Persona Scope

## Summary

Habit H1 & H3 Anchor: Verifies explicit role scopes, permission boundaries, gatekeeper rules, and policy thresholds are declared cleanly in config.

## What It Means

Good: `AGENTS.md`, `moduleScopes`, and rubric policies state explicitly what each role owns, what files are out-of-bounds, and what checks must pass. Bad: unrestricted write access and implicit norms.

## Why It Matters

Bounded roles and explicit constraints prevent accidental cross-module breakage and make autonomy predictable.

## Justification

Both humans and AI agents behave far more reliably when boundaries are written plainly before execution begins.

## Perspectives & Trade-offs

- **Canonical origin**: Core anchor criterion uniting H1 (Clearly Bounded Role) and H3 (Explicit Constraints) of the Seven Habits.
- **Pragmatic delivery**: Declare concise scope ownership and few high-signal hard constraints; allow org/repo tuning where risk differs.
- **When to relax**: Read-only exploration scripts naturally need fewer constraints than write-enabled autonomous automation.

## References & Further Reading

- **[Seven Habits — H1 & H3](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, Bounded Role & Explicit Constraints)
  - *Why read:* Explains why clear limits unlock safer, faster delegation.
  - *Agent research hint:* Inspect role specs, scoped config limits, and explicit constraint declarations.
- **[NIST SP 800-53: Least Privilege](https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final)** — NIST (`standard`, Access Control (AC-6))
  - *Why read:* Security basis for matching permissions strictly to bounded responsibilities.
  - *Agent research hint:* Check whether policies explicitly document allowed/disallowed actions.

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
