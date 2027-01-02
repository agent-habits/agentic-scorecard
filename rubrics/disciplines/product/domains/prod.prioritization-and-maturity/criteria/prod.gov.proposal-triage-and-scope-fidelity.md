---
id: prod.gov.proposal-triage-and-scope-fidelity
weight: 0.9
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:proposal-triage"
component: knowledge-and-proposals
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Verifies structured Knowledge & Proposal Triage Ledger (`src/python/agentic_scorecard/knowledge.py`, `docs/KNOWLEDGE_AND_PROPOSALS_REGISTER.md`, `reports/proposals-ledger.json`) separating aligned fixes from human-review decisions."
persona:
  role: "Knowledge & Proposal Triage Judge"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - "Proposal Triage (`AUTO_ACCEPTED_INLINE` vs `SURFACED_FOR_HUMAN_REVIEW`)"
    - Anti-Scope-Creep
docsToFollow:
  - src/python/agentic_scorecard/knowledge.py
  - docs/AGENT_HABITS_ALIGNMENT.md
slotAnchors:
  msp: AI suggestions are noted briefly in PR descriptions.
  benchmark: Persistent JSON/Markdown proposal ledger tracks open improvement items across runs.
  aaa: "Structured Knowledge Base triaging every static/LLM finding into `AUTO_ACCEPTED_INLINE` vs `SURFACED_FOR_HUMAN_REVIEW` tied to Earned Autonomy."
  low: LLMs silently rewrite product scope without logging or escalating proposals to the human governor.
  high: "`docs/KNOWLEDGE_AND_PROPOSALS_REGISTER.md` + `reports/proposals-ledger.json` verified in Python unittest suite."
---

# Knowledge Preservation & Proposal Triage Fidelity

## Summary

Evaluates knowledge preservation & proposal triage fidelity within SDLC Risk Ranking & Proposal Governance (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Persistent JSON/Markdown proposal ledger tracks open improvement items across runs. Weak posture looks like: LLMs silently rewrite product scope without logging or escalating proposals to the human governor.

## Why It Matters

Meeting this bar strengthens sdlc risk ranking & proposal governance outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because knowledge preservation & proposal triage fidelity represents a distinct, verifiable capability inside Product Vision, Agent Habits & Lifecycle Governance that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Organizational Knowledge Management (KM), Human-in-the-Loop Proposal Triage.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Record every AI/linter improvement suggestion persistently instead of letting valuable findings evaporate after a session.
- **When to relax**: Apply proportionally — Only auto-accept proposals clearly inline with documented human directives; escalate ambiguous choices.

## References & Further Reading

- **[Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)** — Michael Nygard (`article`, ADR Format & Lifecycle)
  - *Why read:* Original lightweight pattern for capturing context, decision, and consequences next to code.
  - *Agent research hint:* Evaluate `prod.gov.proposal-triage-and-scope-fidelity` (internal-repo) against: Persistent JSON/Markdown proposal ledger tracks open improvement items across runs.
- **[Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, Human-Above-the-Loop Governance)
  - *Why read:* Core ecosystem framework connecting bounded roles, explicit constraints, and visible accountability.
  - *Agent research hint:* Verify whether product goals, policies, and prioritization rules align with human-led intent.

## Best Practices

- Record every AI/linter improvement suggestion persistently instead of letting valuable findings evaporate after a session.

## Considerations

- Only auto-accept proposals clearly inline with documented human directives; escalate ambiguous choices.

## Evaluation Methods

- Inspect `knowledge.py`, `proposals-ledger.json`, and `test_12_knowledge_ledger_and_earned_autonomy`.

## Improvement Playbook

- Step 1: Capture every LLM or static audit suggestion into a structured proposals ledger
- Step 2: Triage low-risk aligned fixes automatically vs escalating architectural changes
- Step 3: Track accepted/rejected proposal resolution transparently in repo history
