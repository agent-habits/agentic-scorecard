---
id: eng.solid.srp.file-cohesion
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: true
minRequiredScore: 8.0
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
verificationTracks:
  - static
probeId: "probe:srp-file-bounds"
component: core-engine-and-presets
tierEvaluation:
  lite: Fast physical line-count scan confirming zero source files exceed 600 lines and core modules stay concise.
  standard: Physical line-count scan plus scoped module ceiling check (<= 320 core / <= 350 general) across python/, src/, and bin/.
  comprehensive: Full module cohesion audit combining line ceilings, pure-Python AST function cyclomatic complexity, and module import-cycle checks.
persona:
  role: "SRP & File Size Inspector"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Single Responsibility Principle
    - Code Cohesion
    - Cyclomatic Complexity
docsToFollow:
  - AGENTS.md
  - agentic-scorecard.config.json
parameters:
  - key: idealFileLines
    label: Ideal max lines per file
    default: 500
    unit: lines
    min: 100
    max: 2500
    step: 50
    rationale: 300–500 lines fits comfortably in one human review and focused AI context window. Tighter 320–350 bounds suit zero-bloat core engines; 600–800 suits UI/schema-heavy repos.
  - key: hardCeilingLines
    label: Hard file line ceiling
    default: 1000
    unit: lines
    min: 300
    max: 5000
    step: 100
    rationale: Files past ~1,000 lines typically mix responsibilities, increase merge conflicts, and raise edit error rates. Tune per org, group, or repo.
  - key: maxCyclomaticComplexity
    label: Max function cyclomatic complexity
    default: 20
    unit: branches
    min: 5
    max: 60
    step: 1
    rationale: "McCabe/NIST guide: above ~15–20 independent branches, a function gets hard to test reliably."
industryStandards:
  - Robert C. Martin Clean Architecture (SRP)
  - POSIX Single-Concern Module Sizing
  - "PEP 8 & ES Module Modularity"
slotAnchors:
  msp: All executable source files are under 600 lines with clear module boundaries and zero multi-thousand-line monoliths.
  benchmark: "90%+ of source files are under 350 lines with cohesive, single-purpose exports and documented module scopes."
  aaa: "100% of executable source files in python/, src/, and bin/ obey scoped line ceilings (<= 320 core / <= 350 general), zero import cycles, and bounded AST cyclomatic complexity across all functions."
  low: A 1,800-line monolithic engine file mixing UI, storage, probes, and math.
  high: Modular src/python/agentic_scorecard/ and src/node/core/ files cleanly decomposed by responsibility with automated structural lint enforcement.
---

# File Cohesion & Single Responsibility Bounds

## Summary

Keeps executable source files focused on one responsibility and within configurable line and complexity bounds.

## What It Means

Good: separate parsing, storage, and rendering into small cohesive files tuned to your org's target (default 500 ideal / 1,000 hard). Bad: one 1,800-line file mixing UI, HTTP routing, math, and disk I/O.

## Why It Matters

Smaller cohesive files dramatically reduce merge conflicts, speed up code review, and keep AI coding agent edits accurate inside focused context windows.

## Justification

Line count alone is not morality, it is a fast deterministic proxy for mixed responsibilities; making the thresholds tunable per org/repo keeps it helpful rather than dogmatic.

## Perspectives & Trade-offs

- **Canonical origin**: Robert C. Martin's Single Responsibility Principle in Clean Architecture: a module should have one reason to change.
- **Pragmatic delivery**: Default to ~500 ideal / 1,000 hard lines; opt core engines into tighter bounds (320–350) while giving UI/schema modules realistic headroom.
- **When to relax**: Relax or exclude declarative data tables, generated SDK/UI bundles, and legacy migration snapshots where splitting hurts readability.

## References & Further Reading

- **[The Single Responsibility Principle](https://blog.cleancoder.com/uncle-bob/2014/05/08/SingleReponsibilityPrinciple.html)** — Robert C. Martin (`article`, SRP Definition)
  - *Why read:* Explains SRP as actor cohesion rather than arbitrary tiny files.
  - *Agent research hint:* Check both configured ideal/hard bounds and whether functions mix unrelated I/O and domain logic.
- **[A Philosophy of Software Design](https://web.stanford.edu/~ouster/cgi-bin/book.php)** — John Ousterhout (`book`, Ch. 4 Modules Should Be Deep)
  - *Why read:* Counterbalance warning against splitting one coherent concept into shallow fragments.
  - *Agent research hint:* Inspect large files for real distinct responsibilities before recommending splits.

## Best Practices

- Default targets are 500 ideal lines / 1,000 hard ceiling (tunable per org, group, or repo in Policy config).
- Ultra-strict core engines (like this framework's own engine) may opt into tighter bounds such as 320–350 lines.

## Considerations

- Exclude vendored/ignored directories and generated JSON presets from executable line ceilings.
- Line length is a reviewability heuristic, not a rigid law — raise or lower thresholds to match your team and language.

## Evaluation Methods

- Deterministic line count and AST complexity scan across all executable source files.

## Improvement Playbook

- Step 1: Audit files > 320 lines using structural AST line counters
- Step 2: Extract distinct parsing/transport/rendering concerns into focused modules
- Step 3: Enforce strict PR line ceilings via automated lint checks

## 1–10 Enablement Guide

- **1**: Multi-thousand-line monoliths mix UI, persistence, math, and orchestration in one file. | *Evidence:* Executable files exceed 1,500 lines with unrelated concerns tangled together. | *How-to:* Identify the largest file and extract one clean helper module with zero behavior change.
- **2**: Several oversized files exceed 600 lines and resist focused code review or agent edits. | *Evidence:* Line-count scan flags multiple files > 600 lines. | *How-to:* Split parsing, I/O, and formatting concerns into separate single-purpose files.
- **3**: *(intentionally blank)*
- **4**: Most modules stay under your hard ceiling, though core files still juggle multiple responsibilities. | *Evidence:* Zero extreme monoliths, with a handful of files between ideal and hard line targets. | *How-to:* Set org/repo idealFileLines and hardCeilingLines in Policy config to match your codebase style.
- **5**: All executable source files stay under your hard ceiling (default 1,000 lines) with clear boundaries. | *Evidence:* Automated line scan reports zero files exceeding the configured hard ceiling. | *How-to:* Refactor the top 2-3 longest core modules toward your ideal line target incrementally.
- **6**: Most modules stay cohesive and easy to read in one screen without scrolling across concerns. | *Evidence:* Over 80% of executable files stay near or below your configured ideal line target. | *How-to:* Review new modules for hidden second responsibilities before adding features.
- **7**: 90%+ of source files stay under your ideal target (default 500 lines) with cohesive exports and documented scopes. | *Evidence:* Scoped line checks pass alongside module responsibility notes. | *How-to:* Add pure-Python/TS complexity and import-cycle checks to catch growing hotspots early.
- **8**: All executable modules obey your configured ideal target (e.g. 500 default, or 320–350 strict) with zero import cycles. | *Evidence:* Clean AST lint report showing zero size violations and zero circular imports. | *How-to:* Monitor max file size and complexity trends over time in CI telemetry.
- **9**: Module boundaries make targeted changes fast, reviewable, and low-risk for both humans and agents. | *Evidence:* Consistently small, localized PRs and zero recurring complexity hotspots. | *How-to:* Keep new features aligned to existing seams rather than inflating central routers.
- **10**: Reference-grade modularity with 100% scoped line bounds, zero import cycles, and bounded AST complexity. | *Evidence:* Continuous structural lint plus longitudinal maintainability telemetry across releases. | *How-to:* Share scoped boundary templates so sibling repositories adopt clean sizing effortlessly.
