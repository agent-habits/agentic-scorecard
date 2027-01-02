---
id: ai.gov.human-above-the-loop-policy-coauthoring
weight: 1.0
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.5
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
verificationTracks:
  - static
probeId: "probe:gov-ergo-human-policy-coauthoring"
origin: core
tierEvaluation:
  standard: Verify AI policy assistance routes proposals through strict allowlists and requires explicit human approval.
  comprehensive: Confirm structured before/after diff cards, read-only impact previews, and graceful offline/disabled behavior.
persona:
  role: Human-Above-the-Loop AI Governance Reviewer
  personality: Insists AI accelerates policy drafting while humans always retain final authority over mutations.
  expertise:
    - Human-Above-the-Loop Safety
    - Structured Diff Proposals
    - Approval Gates (Habit 4)
docsToFollow:
  - AGENTS.md
  - docs/AGENT_HABITS_ALIGNMENT.md
parameters: []
---

# Human-Above-the-Loop AI Policy Co-Authoring

## Summary

Checks whether AI assistants helping tune governance policies output validated, reviewable diff cards with impact previews and strictly require explicit human approval before applying any change.

## What It Means

Good: a user asks Copilot to propose a safer onboarding preset; Copilot emits a structured **Policy Diff Card** showing exact *Before → After* values, reasoning, and simulated impact — and waits for **Approve & apply**. Bad: an LLM silently mutates org policy or executes unvalidated keys behind the scenes.

## Why It Matters

Policy changes alter how dozens of repositories are evaluated. Keeping AI strictly in a co-author role captures drafting speed without sacrificing human accountability or risking silent mass misconfiguration.

## Justification

AI assistants with write access to governance controls create outsized blast radius if they can bypass allowlists or approval gates.

## Perspectives & Trade-offs

- **Canonical origin**: Direct operationalization of Habit 4 (*Defers Irreversibility*) and NIST AI RMF human-oversight controls.
- **Pragmatic delivery**: Validate every proposal key strictly against an allowlist, attach read-only simulator impact metrics, and disable gracefully when no LLM provider is connected.
- **When to relax**: Read-only Q&A explaining existing policy needs zero approval cards as long as mutation tools remain strictly gated.

## References & Further Reading

- **[Seven Habits — Defer Irreversibility (H4)](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H4 Human Oversight)
  - *Why read:* Explains keeping AI helpful while preserving explicit human approval over consequential changes.
  - *Agent research hint:* Verify mutation endpoints fail closed (`PermissionError`) when `approved` is not strictly `true`.
- **[NIST AI RMF 1.0 — Govern & Manage](https://www.nist.gov/itl/ai-risk-management-framework)** — NIST (`standard`, Human-in-the-Loop Controls)
  - *Why read:* Framework for bounded AI autonomy, auditability, and safe fallback behavior.
  - *Agent research hint:* Inspect allowlists, diff cards, simulator previews, and offline fallback UX.

## Best Practices

- Reject unknown keys and out-of-range thresholds before surfacing any AI policy proposal.
- Attach read-only impact previews (*Before → After* + simulated deltas) to every proposal card and enforce explicit approval on execution.

## Considerations

- Governance must remain 100% usable in deterministic offline mode when no LLM endpoint is reachable.

## Evaluation Methods

- Deterministic inspection of policy-diff validator, approval-gate enforcement, diff-card UI component, and offline fallback handling.

## Improvement Playbook

- Step 1: Add a strict validator/allowlist module for AI-proposed policy changes.
- Step 2: Enrich proposals with structured before/after diff rows and non-mutating simulator previews.
- Step 3: Route every proposal through an explicit human approval card and verify `approved=False` raises `PermissionError`.

## 1–10 Enablement Guide

- **1**: AI can mutate policy directly or has no validation/approval boundary. | *Evidence:* Unchecked mutation paths or missing approval checks. | *How-to:* Block direct mutations and require explicit approval flags.
- **4**: Basic action allowlist exists, but AI proposals lack structured diffs or policy co-authoring support. | *Evidence:* Generic approvals without before/after diff cards. | *How-to:* Add `propose_policy_diff` validation and structured diff rendering.
- **6**: Validated policy diff proposals require human approval, though impact previews are missing. | *Evidence:* Allowlist + approval gate present. | *How-to:* Attach simulated score/finding deltas from `/api/v1/policy/simulate`.
- **8**: Full Policy Diff Cards show reasoning, *Before → After* table, read-only impact preview, and strict human approval gate. | *Evidence:* Verified validator, diff cards, simulator preview, and offline fallback. | *How-to:* Add negative unit tests proving bypass attempts fail closed.
- **10**: Reference-grade human-above-the-loop co-authoring with pre-seeded scope shortcuts, diff cards, SIEM audit trail, and full E2E coverage. | *Evidence:* Passing unit + Playwright tests verifying approval gating and graceful offline mode. | *How-to:* Keep every new policy field added to the strict co-author allowlist.
