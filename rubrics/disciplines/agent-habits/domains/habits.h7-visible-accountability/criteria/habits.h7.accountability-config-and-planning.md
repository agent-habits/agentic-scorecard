---
id: habits.h7.accountability-config-and-planning
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:habits.h7.accountability-config-and-planning"
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies ownership boundaries (`CODEOWNERS`, `SECURITY.md`, `CONTRIBUTING.md`) and decision traceability."
  comprehensive: Scores graduated readiness across ownership files, ADRs/changelogs, audit/provenance/SIEM hooks, and CI accountability trails.
persona:
  role: Agent Habits Accountability-Readiness Assessor
  personality: Evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Agent Habits Habit 7
    - "Ownership & Audit-Trail Configuration"
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - SECURITY.md
slotAnchors:
  msp: "Repository defines at least basic ownership or change-tracking documentation (`SECURITY.md`, `CONTRIBUTING.md`, or `CHANGELOG.md`)."
  benchmark: Explicit ownership rules paired with decision records/changelogs and CI workflow audit trails.
  aaa: Full accountability configuration combining ownership, ADRs/changelog, structured audit/provenance/SIEM config, and verifiable CI checks (paired with live ops feeds for 9+).
  low: No ownership files, changelogs, decision records, audit hooks, or CI trails exist to attribute changes.
  high: "`CODEOWNERS` + `SECURITY.md` + `CHANGELOG.md` / `docs/adr/` + structured audit/provenance ledger + CI verification checks."
---

# Habit 7 Ownership, Audit Trail & Accountability Configuration

## Summary

Evaluates habit 7 ownership, audit trail & accountability configuration within Habit 7: Visible Accountability (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Explicit ownership rules paired with decision records/changelogs and CI workflow audit trails. Weak posture looks like: No ownership files, changelogs, decision records, audit hooks, or CI trails exist to attribute changes.

## Why It Matters

Meeting this bar strengthens habit 7: visible accountability outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because habit 7 ownership, audit trail & accountability configuration represents a distinct, verifiable capability inside Agentic Systems Habits & Governance (`agent-habits.github.io`) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Agent Habits Habit 7 (Visible Accountability), Auditability & Ownership-by-Design.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Declare explicit ownership, change traceability, and audit/provenance configuration in the repository so accountability is built in from day one.
- **When to relax**: Apply proportionally — Measures configuration and planning readiness (owned -> traceable -> audit-configured -> CI-backed). Live production decision traces remain tracked separately under external-operational telemetry.

## References & Further Reading

- **[The Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H1 through H7 Overview)
  - *Why read:* Canonical definition and rationale for all seven behavioral habits evaluated across this discipline.
  - *Agent research hint:* Evaluate `habits.h7.accountability-config-and-planning` (internal-repo) against: Explicit ownership rules paired with decision records/changelogs and CI workflow audit trails.
- **[Human-in-the-Loop & Operational Safety — Google SRE](https://sre.google/sre-book/automation-at-google/)** — Google SRE (`guide`, Automation & Toil Reduction)
  - *Why read:* Explains why safe automation preserves operator visibility, overrides, and gradual autonomy.
  - *Agent research hint:* Check both static configuration signals and operational evidence tracks separately without conflating them.

## Best Practices

- Declare explicit ownership, change traceability, and audit/provenance configuration in the repository so accountability is built in from day one.

## Considerations

- Measures configuration and planning readiness (owned -> traceable -> audit-configured -> CI-backed). Live production decision traces remain tracked separately under external-operational telemetry.

## Evaluation Methods

- Deterministic inspection of ownership files, decision/changelog traceability docs, audit/provenance configs, and CI workflow trails.

## Improvement Playbook

- Step 1: Add `.github/CODEOWNERS`, `SECURITY.md`, or `CONTRIBUTING.md` establishing explicit ownership
- Step 2: Maintain `CHANGELOG.md` and decision records (`docs/adr/` or `AGENTS.md` governance notes)
- Step 3: Configure provenance, structured audit logging, or operational templates and verify changes through CI
