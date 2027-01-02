---
id: prod.trace.adr-and-backlog-completeness
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:adr-and-backlog"
component: governance-traceability
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Counts indexed architecture decision docs and verifies tracked roadmap items in `src/portal/ROADMAP.md`."
  comprehensive: "Audits unbroken traceability across `docs/VISION_AND_ORIGIN.md`, `docs/FRAMEWORK_ARCHITECTURE.md`, `src/portal/ROADMAP.md`, and structural CI verification."
persona:
  role: "ADR & Backlog Custodian"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Architectural Decision Records
    - Backlog Hygiene
    - PM Hierarchies
docsToFollow:
  - src/portal/ROADMAP.md
  - docs/FRAMEWORK_ARCHITECTURE.md
slotAnchors:
  msp: Basic TODO list exists in README or docs.
  benchmark: Dedicated roadmap and architecture decision docs explain core design choices.
  aaa: Indexed architecture decisions cross-linked to roadmap milestones and issue tracker sync.
  low: Undocumented architectural shifts with zero decision history.
  high: "`docs/FRAMEWORK_ARCHITECTURE.md` + `src/portal/ROADMAP.md` + `CONTRIBUTING.md` verified automatically by `structural-discipline.test.mjs`."
---

# ADR Architecture Log & Backlog Traceability

## Summary

Evaluates adr architecture log & backlog traceability within ADR, Prompt Ledger & Backlog Traceability (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Dedicated roadmap and architecture decision docs explain core design choices. Weak posture looks like: Undocumented architectural shifts with zero decision history.

## Why It Matters

Meeting this bar strengthens adr, prompt ledger & backlog traceability outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because adr architecture log & backlog traceability represents a distinct, verifiable capability inside Product Vision, Agent Habits & Lifecycle Governance that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Michael Nygard Architecture Decision Records (ADRs), Agile Epic/Story/Task Traceability.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Maintain indexed ADRs with Context/Decision/Consequences paired with PM traceability tables.
- **When to relax**: Apply proportionally — Track both completed foundation items and future roadmap items.

## References & Further Reading

- **[Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)** — Michael Nygard (`article`, ADR Format & Lifecycle)
  - *Why read:* Original lightweight pattern for capturing context, decision, and consequences next to code.
  - *Agent research hint:* Evaluate `prod.trace.adr-and-backlog-completeness` (internal-repo) against: Dedicated roadmap and architecture decision docs explain core design choices.
- **[Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, Human-Above-the-Loop Governance)
  - *Why read:* Core ecosystem framework connecting bounded roles, explicit constraints, and visible accountability.
  - *Agent research hint:* Verify whether product goals, policies, and prioritization rules align with human-led intent.

## Best Practices

- Maintain indexed ADRs with Context/Decision/Consequences paired with PM traceability tables.

## Considerations

- Track both completed foundation items and future roadmap items.

## Evaluation Methods

- Count and validate ADR files and PM hierarchy tokens in CI tests.

## Improvement Playbook

- Step 1: Assign sequential ADR numbers with Context/Decision/Consequences sections
- Step 2: Link every backlog item and PR cleanly to owning initiative shards
- Step 3: Keep roadmaps and decision logs concise and verified in CI
