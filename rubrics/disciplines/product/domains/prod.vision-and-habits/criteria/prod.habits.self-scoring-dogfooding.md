---
id: prod.habits.self-scoring-dogfooding
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: true
minRequiredScore: 8.0
evidenceSource: internal-repo
probeId: "probe:self-dogfooding"
component: self-scoring-dogfooding
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies self-score registers/reports are generated and enforced by automated unit tests (`self-scoring-gate.test.mjs`)."
  comprehensive: "Verifies automated self-scoring across Python and Node suites at honest non-inflated MVP gates (`>= 7.50`), HTML dashboards, and live Ollama evaluation reports."
persona:
  role: "Meta-Governance & Dogfooding Auditor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Self-Referential Verification
    - Anti-Inflation CI Quality Gates
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - docs/RUBRIC_CORPUS_AND_TIER_AUDIT.md
industryStandards:
  - Eating Your Own Dogfood (Continuous Self-Evaluation)
  - "Goodhart's Law Anti-Inflation Calibration"
  - Calibrated Maturity Benchmarking
slotAnchors:
  msp: Repository can be scored manually using its CLI.
  benchmark: Self-score report is committed and gated in automated unit tests and PR CI.
  aaa: Automated self-scoring generates registers, JSON reports, plan locks, history ledgers, HTML dashboards, and live LLM reports without score inflation.
  low: A scoring framework that has never been run on its own codebase, or inflates itself to 10/10 unconditionally.
  high: "`tests/unit/self-scoring-gate.test.mjs` and Python CI enforcing honest `[7.50, 9.00)` MVP calibration."
---

# Continuous Automated Quality & CI Verification Gate

## Summary

Verifies the repository continuously scores itself against its own rubric and enforces non-regression gates in CI.

## What It Means

Good: every PR runs `score:self` and Python self-scoring gates, displaying honest scores and fixing its own detractors. Bad: preaching standards externally while skipping self-checks.

## Why It Matters

Catches noisy false positives, broken UX, and unfair thresholds immediately by experiencing them first-hand.

## Justification

Governance tools that do not eat their own cooking quickly lose practical empathy and credibility.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in engineering dogfooding culture and closed-loop feedback systems.
- **Pragmatic delivery**: Keep self-scoring fast and deterministic in CI; allow transparent tracked gaps rather than faking 10/10 scores.
- **When to relax**: Brand-new external repos should start in `observe-only` mode before enabling blocking self-gates.

## References & Further Reading

- **[Seven Habits — Embedded & Visible](https://agent-habits.github.io/habits/)** — Agent Habits (`guide`, H2 & H7)
  - *Why read:* Links self-dogfooding directly to workflow embedding and accountability.
  - *Agent research hint:* Verify CI runs self-scoring and that stored score artifacts stay current.
- **[Google SRE — Dogfooding & Canarying](https://sre.google/sre-book/testing-reliability/)** — Google SRE (`book`, Testing in Real Workflows)
  - *Why read:* Shows why internal usage exposes real usability and reliability bugs early.
  - *Agent research hint:* Check self-score thresholds and absence of hardcoded score exemptions.

## Best Practices

- Grade the repository against its own comprehensive rubric and enforce honest calibrated CI gates (>= 7.50 MVP, >= 9.00 S-Tier).

## Considerations

- Ensures the framework eats its own cooking honestly without score inflation.

## Evaluation Methods

- Check RUBRIC_CORPUS_AND_TIER_AUDIT.md, .repo-scoring/reports/self-score.report.json, and self-scoring gate tests.

## Improvement Playbook

- Step 1: Run the framework against its own repository on every PR
- Step 2: Pin calibrated strictness bounds in tests to detect score inflation
- Step 3: Require concrete evidence improvements before bumping minimum thresholds
