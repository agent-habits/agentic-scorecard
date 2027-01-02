---
id: ai.gov.blind-replay-and-atomic-change-clarity
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.0
evidenceSource: internal-repo
probeId: "probe:ai-blind-replay-atomic-change"
component: change-review-and-git-hygiene
tierEvaluation:
  lite: Verifies PR/review templates and recent Git history communicate change intent, blast radius, and rollback path without prompt history.
  standard: Audits atomic scoping (one intent per commit/PR), conventional commit clarity, PR template blind-replay fields, and codified scoping rules.
  comprehensive: Full blind-replay audit combining Git commit atomicity metrics (median non-generated files/commit, clear subjects), PR template fields (Intent, Blast Radius, Rollback), codified rules, and reproducible CI/ADR audit trails.
persona:
  role: "Change Auditability & Blind-Replay Reviewer"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Blind-Replay PR Auditing
    - Atomic Commit Scoping
    - Rollback Path Clarity
docsToFollow:
  - AGENTS.md
  - .github/PULL_REQUEST_TEMPLATE.md
  - CONTRIBUTING.md
parameters:
  - key: maxMedianCommitFiles
    label: Atomic commit max median files
    default: 12
    unit: files
    min: 3
    max: 50
    step: 1
    rationale: Commits past ~12 non-generated files usually bundle multiple intents, forcing reviewers into prompt history.
  - key: minClearCommitPct
    label: Min clear/conventional commit ratio
    default: 60
    unit: "%"
    min: 20
    max: 100
    step: 5
    rationale: "60% baseline tolerates occasional quick fixes while keeping most history self-explanatory."
  - key: gitHistorySampleSize
    label: Recent commits sampled
    default: 20
    unit: commits
    min: 5
    max: 100
    step: 5
    rationale: Sampling 20 non-merge commits reflects current habits without slowing down scans.
industryStandards:
  - Conventional Commits 1.0 Specification
  - Atomic Single-Intent Change Discipline
  - "Blind-Replay Reviewability & Rollback Readiness"
slotAnchors:
  msp: Basic PR description or commit messages describe what changed in plain language.
  benchmark: Structured PR template captures intent, blast radius, and rollback path; recent commits are mostly conventional/descriptive and scoped to small file counts.
  aaa: "Full blind-replay readiness: atomic one-intent commits, PR template with explicit Intent/Blast Radius/Rollback/Verification fields, codified atomic rules in `AGENTS.md`, and CI-backed audit trail."
  low: "Large bundled mega-commits (`wip`, `updates`, 30+ mixed files) with no PR template or rollback guidance; reviewers must open chat transcripts to understand what shipped."
  high: "Atomic conventional commits (`<= 12` median non-generated files) + `.github/PULL_REQUEST_TEMPLATE.md` blind-replay sections + codified rules in `AGENTS.md` and `CONTRIBUTING.md`."
---

# Blind-Replay Change Clarity, Atomic Scoping & Rollback Path

## Summary

Evaluates whether a non-author reviewer can reconstruct a change's intent, blast radius, and rollback path from the PR/commit record alone without reading chat transcripts.

## What It Means

Good: small single-intent PRs with concise summary, linked decision/issue, test output, and clear rollback note. Bad: massive mixed 2,000-line agent bundle titled 'misc updates' understandable only inside private prompt history.

## Why It Matters

Turns AI-generated code from high-volume noise into genuinely auditable, reversible engineering work.

## Justification

Prompt history is ephemeral and hidden from future maintainers; blind-replay clarity ensures the git record stays self-sufficient.

## Perspectives & Trade-offs

- **Canonical origin**: Synthesized from community operator-test practice (blind replay review), atomic commit discipline, and Google's Small CL guidance.
- **Pragmatic delivery**: One logical intent per commit/PR; state what changed, why, how verified, and how to revert in plain language.
- **When to relax**: Initial greenfield scaffolding commits or automated lockfile refreshes naturally span more files while remaining single-intent.

## References & Further Reading

- **[Google Engineering Practices — Small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html)** — Google (`guide`, Why Small Focused Changes Matter)
  - *Why read:* Canonical case for atomic, self-contained, single-purpose changes.
  - *Agent research hint:* Inspect PR templates, commit hygiene, and git history for focused intent and rollback notes.
- **[How to Write a Git Commit Message](https://cbea.ms/git-commit/)** — Chris Beams (`guide`, The Seven Rules)
  - *Why read:* Simple rules ensuring commits explain why, not just what files moved.
  - *Agent research hint:* Check commit/PR records for intent, blast radius, and verification evidence.

## Best Practices

- Pass the blind-replay operator test: a non-author can state intent, blast radius/changed behavior, and rollback path from the repo record alone without opening prompt history.
- Keep every commit and PR atomic (one intent per change) so diffs stay auditable rather than bundling unrelated edits.

## Considerations

- 100% internal-repo evidence combining PR templates, codified rules, and deterministic Git history statistics.
- Inspired by the community blind-replay review test: if reconstructing a change takes longer than writing it by hand, the harness is producing volume, not visibility.

## Evaluation Methods

- Inspect `.github/PULL_REQUEST_TEMPLATE.md`, `AGENTS.md`, `CONTRIBUTING.md`, and recent non-merge commits via `git log --numstat`.

## Improvement Playbook

- Step 1: Add Intent, Blast Radius / Changed Behavior, and Rollback Path sections to `.github/PULL_REQUEST_TEMPLATE.md`
- Step 2: Codify one-intent atomic commits and branch-first PR workflow inside `AGENTS.md` and `CONTRIBUTING.md`
- Step 3: Keep non-generated files per commit compact with clear conventional subjects linking to reproducible verification output
