---
id: habits.gov.visible-accountability-and-provenance
weight: 1.0
origin: core
tiers:
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:habit7-accountability"
component: provenance-and-ledger
tierEvaluation:
  lite: Omitted in lite tier.
  standard: Omitted in standard tier.
  comprehensive: "Audits complete evidence attribution across `assessment-provenance.ledger.json` (SHA-256 per file), `evaluation-plan.lock.json`, `VISION_AND_ORIGIN.md`, and `KNOWLEDGE_AND_PROPOSALS_REGISTER.md`."
persona:
  role: Habit 7 Accountability Steward
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - "Habit 7: Visible Accountability"
    - File-Hash Provenance
    - Audit Trails
docsToFollow:
  - docs/AGENT_HABITS_ALIGNMENT.md
  - docs/EVALUATION_PLAN_LOCK.md
  - rubrics/evaluation-plan.lock.yaml
slotAnchors:
  msp: Basic test logs and commit messages record recent work.
  benchmark: Structured provenance ledger records exact assessed files, SHA-256 hashes, and line counts per criterion.
  aaa: "End-to-end cryptographically linked accountability from human prompt -> plan lock -> SHA-verified file provenance -> live LLM transcript -> signed attestation."
  low: Unattributed numeric summary with no log of which files, tests, or prompts produced it.
  high: "`assessment-provenance.ledger.json` + `evaluation-plan.lock.json` + `LIVE_OLLAMA_SCORING_REPORT.md`."
---

# Habit 7 Visible Accountability & Cryptographic Provenance

## Summary

Evaluates habit 7 visible accountability & cryptographic provenance within Habit 7: Visible Accountability (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Structured provenance ledger records exact assessed files, SHA-256 hashes, and line counts per criterion. Weak posture looks like: Unattributed numeric summary with no log of which files, tests, or prompts produced it.

## Why It Matters

Meeting this bar strengthens habit 7: visible accountability outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because habit 7 visible accountability & cryptographic provenance represents a distinct, verifiable capability inside Agentic Systems Habits & Governance (`agent-habits.github.io`) that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in Agent Habit 7 (Visible Accountability), Cryptographic Audit Provenance (`SHA-256`).
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Make every score, inspected file hash, plan lock, and proposal publicly auditable in repo artifacts.
- **When to relax**: Apply proportionally — Directly counters opaque "black-box score" critiques.

## References & Further Reading

- **[The Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H1 through H7 Overview)
  - *Why read:* Canonical definition and rationale for all seven behavioral habits evaluated across this discipline.
  - *Agent research hint:* Evaluate `habits.gov.visible-accountability-and-provenance` (internal-repo) against: Structured provenance ledger records exact assessed files, SHA-256 hashes, and line counts per criterion.
- **[Human-in-the-Loop & Operational Safety — Google SRE](https://sre.google/sre-book/automation-at-google/)** — Google SRE (`guide`, Automation & Toil Reduction)
  - *Why read:* Explains why safe automation preserves operator visibility, overrides, and gradual autonomy.
  - *Agent research hint:* Check both static configuration signals and operational evidence tracks separately without conflating them.

## Best Practices

- Make every score, inspected file hash, plan lock, and proposal publicly auditable in repo artifacts.

## Considerations

- Directly counters opaque "black-box score" critiques.

## Evaluation Methods

- Verify `assessment-provenance.ledger.json`, `evaluation-plan.lock.json`, and `VISION_AND_ORIGIN.md`.

## Improvement Playbook

- Step 1: Hash all evaluated inputs and lock evaluation plans before scoring starts
- Step 2: Link every composite grade to verbatim file citations and timings
- Step 3: Publish accessible human dashboards exposing detractors cleanly alongside wins
