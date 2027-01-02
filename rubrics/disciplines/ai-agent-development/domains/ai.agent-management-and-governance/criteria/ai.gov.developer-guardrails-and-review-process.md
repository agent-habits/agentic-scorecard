---
id: ai.gov.developer-guardrails-and-review-process
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.0
evidenceSource: internal-repo
probeId: "probe:ai-developer-guardrails-review"
component: developer-guardrails-and-review
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Verifies branch-first PR protection, structured review templates/ownership, human-in-the-loop stop/review checkpoints, and automated pre-merge CI gates.
  comprehensive: "Audits end-to-end developer and AI review guardrails across branch protection rulesets, `CODEOWNERS`/templates, explicit irreversibility/deletion checkpoints, and runnable pre-commit/CI verification commands."
persona:
  role: "Engineering Guardrails & Review Process Architect"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - "Branch Protection & PR Workflows"
    - Human-in-the-Loop Review Checkpoints
    - Pre-Merge Automated Verification Gates
docsToFollow:
  - AGENTS.md
  - CONTRIBUTING.md
  - .github/branch-protection-ruleset.json
  - .github/PULL_REQUEST_TEMPLATE.md
industryStandards:
  - "Protected Branch & Required Status Checks"
  - Human-Above-the-Loop Review Checkpoints
  - "Pre-Commit & Pre-Merge Automated Verification"
slotAnchors:
  msp: Documented PR review expectations and basic CI test checks exist.
  benchmark: Branch-first PR policy, review templates/ownership, and automated pre-merge CI verification are active and documented.
  aaa: "Complete review defense-in-depth: checked-in branch protection ruleset, `CODEOWNERS`/PR & issue templates, explicit human stop-and-review/deferral gates in `AGENTS.md`, and mandatory pre-push + CI checks."
  low: "Direct pushes to `main` with no review templates, no ownership rules, no human escalation checkpoints, and no automated verification before merge."
  high: "`.github/branch-protection-ruleset.json` + `.github/PULL_REQUEST_TEMPLATE.md` + `AGENTS.md` stop-and-review rules + `.github/workflows/ci.yml`."
---

# Developer Guardrails, Pre-Merge Review Process & Human-in-the-Loop Gates

## Summary

Checks for enforceable developer guardrails — branch protection, PR-only `main`, pre-commit/CI checks, review checklists, and safe AI opt-in disclosures.

## What It Means

Good: branch protection rules, PR template checklist covering verification/rollback, and optional CI templates asking explicit human opt-in for costs/LLMs. Bad: direct pushes to `main` with no review checklist.

## Why It Matters

Creates reliable safety rails that catch risky agent or human shortcuts before they land on protected branches.

## Justification

Written advice without lightweight enforcement gets bypassed silently under deadline pressure.

## Perspectives & Trade-offs

- **Canonical origin**: Draws from DORA change-approval research, GitHub branch-protection standards, and human-above-the-loop governance.
- **Pragmatic delivery**: Keep guardrails fast and high-signal (automated tests + PR summary + optional CI opt-in) rather than slow approval committees.
- **When to relax**: Solo hobby repos may keep direct commits lightweight while retaining basic pre-push test checks.

## References & Further Reading

- **[GitHub Protected Branches & Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)** — GitHub Docs (`documentation`, Repository Rulesets)
  - *Why read:* Official reference for declarative PR and status-check enforcement.
  - *Agent research hint:* Check `.github/` rulesets, PR templates, and opt-in workflow disclosures.
- **[Google Engineering Practices — Code Review](https://google.github.io/eng-practices/review/)** — Google (`guide`, Standard of Code Review)
  - *Why read:* Balanced review expectations optimizing code health without perfectionism.
  - *Agent research hint:* Verify review checklists inspect intent, safety, tests, and collateral impact.

## Best Practices

- Enforce branch-first, PR-only `main` protection with required CI checks before merge.
- Include explicit human stop-and-review checkpoints for destructive deletions, schema shifts, and irreversible changes.
- Keep verification commands directly runnable in AI instructions and CI so commands outrank prose documents.

## Considerations

- 100% internal-repo evidence evaluating both human contributor and AI assistant review guardrails.

## Evaluation Methods

- Inspect `.github/branch-protection-ruleset.json`, `CODEOWNERS`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/`, CI workflows, and guardrail clauses in `AGENTS.md`/`CONTRIBUTING.md`.

## Improvement Playbook

- Step 1: Enforce branch-first, PR-only `main` protection with a checked-in ruleset or documented branch policy
- Step 2: Add `CODEOWNERS`, PR/issue templates, and explicit human stop-and-review rules for destructive or irreversible changes
- Step 3: Wire automated lint, test, and build checks into CI and pre-commit hooks referenced directly inside `AGENTS.md`
