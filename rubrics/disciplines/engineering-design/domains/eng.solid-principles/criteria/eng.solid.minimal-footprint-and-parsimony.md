---
id: eng.solid.minimal-footprint-and-parsimony
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.5
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
verificationTracks:
  - static
  - adversarial
probeId: "probe:minimal-footprint-parsimony"
component: core-engine-and-presets
tierEvaluation:
  lite: Quick scan of file size distribution, dependency count, and recent commit footprint.
  standard: Median PR/commit churn plus dead-code and file-sprawl check across core modules.
  comprehensive: Longitudinal footprint ratio combining diff churn, module reuse, and zero-bloat purity.
persona:
  role: "Code Parsimony & Simplicity Guide"
  personality: Constructive, pragmatic, championing less-is-more solutions over unnecessary abstraction.
  expertise:
    - Minimal Viable Diffs
    - Dependency Restraint
    - "Refactoring & Code Deletion"
docsToFollow:
  - AGENTS.md
  - agentic-scorecard.config.json
parameters:
  - key: targetMedianFileLines
    label: Target median file length
    default: 180
    unit: lines
    min: 60
    max: 600
    step: 10
    rationale: A median under ~180 lines suggests most modules are concise helpers rather than god-files.
  - key: maxRuntimeDependencies
    label: Preferred max runtime dependencies
    default: 8
    unit: pkgs
    min: 0
    max: 100
    step: 1
    rationale: Each dependency adds upgrade/supply-chain cost. Set 0 for stdlib-only tools or higher for web apps.
  - key: maxMedianCommitFiles
    label: Target median files per commit
    default: 8
    unit: files
    min: 2
    max: 50
    step: 1
    rationale: Small-CL research shows reviews stay sharpest under ~8–10 files per change.
  - key: maxMedianCommitLoc
    label: Target median changed lines per commit
    default: 450
    unit: lines
    min: 50
    max: 2500
    step: 50
    rationale: Defect detection drops past ~400–500 changed lines per commit.
industryStandards:
  - "KISS & YAGNI Software Engineering Principles"
  - Google Engineering Practices (Small CLs)
  - Zero-Bloat Modular Architecture
slotAnchors:
  low: Frequent sprawling commits editing dozens of files with duplicated helpers and growing dependencies.
  msp: Core modules avoid blatant duplication and most changes touch a bounded set of files.
  benchmark: Small atomic commits, lean dependency footprint, and regular cleanup of unused files.
  high: Consistent less-is-more culture where features simplify surrounding code and stay zero-bloat.
  aaa: Reference-grade parsimony verified longitudinally with lean diffs, tiny runtime footprint, and zero dead code.
---

# Minimal Footprint, Parsimony & Atomic Change Sets

## Summary

Favors the smallest clean change set, minimal files, and zero unnecessary abstractions to solve the actual problem.

## What It Means

Good: a bug fix touches 15 lines in the owning module and reuses existing helpers. Bad: a small feature adds three wrapper classes, two unused flags, and a brand-new dependency.

## Why It Matters

Less code means fewer bugs, faster reviews, cheaper maintenance, and lower cognitive load for both humans and coding agents.

## Justification

AI agents excel at writing extra boilerplate; without parsimony pressure, repositories bloat rapidly with low-value indirection.

## Perspectives & Trade-offs

- **Canonical origin**: Rooted in Gall's Law, Unix minimalism, and YAGNI (You Aren't Gonna Need It) from Extreme Programming.
- **Pragmatic delivery**: Reuse proven repository helpers first and delete obsolete code in the same change set when replacing behavior.
- **When to relax**: Do not sacrifice input validation, error clarity, or required boundary tests just to chase a smaller diff.

## References & Further Reading

- **[You Aren't Gonna Need It (YAGNI)](https://martinfowler.com/bliki/Yagni.html)** — Martin Fowler (`article`, Presumptive Features)
  - *Why read:* Explains the carrying cost of speculative abstractions built before they are needed.
  - *Agent research hint:* Compare diff scope, helper reuse, and dead code/wrapper proliferation.
- **[The Art of Unix Programming — Rule of Parsimony](http://www.catb.org/~esr/writings/taoup/html/ch01s06.html)** — Eric S. Raymond (`book`, Ch. 1 Basics of the Unix Philosophy)
  - *Why read:* Classic rationale for keeping programs and changes small and clear.
  - *Agent research hint:* Flag unnecessary dependencies, duplicate helpers, and bloated scaffolding.

## Best Practices

- Prefer deleting obsolete code and reusing existing helpers over introducing new layers.
- Keep changes small, cohesive, and focused on a single intent.

## Considerations

- Small footprint is about clarity and low cognitive load, never cryptic golfed code.

## Evaluation Methods

- Inspect recent git commit diff sizes, source file median length, and runtime dependency count.

## Improvement Playbook

- Step 1: Inspect recent commit churn and identify oversized multi-concern changes
- Step 2: Delete unused code/dependencies and reuse existing helpers before adding files
- Step 3: Keep changes atomic and track footprint budgets as a helpful review signal

## 1–10 Enablement Guide

- **1**: Sprawling unmaintainable churn with redundant files, wrappers, and heavy unused dependencies. | *Evidence:* Large monolithic diffs and growing unused runtime packages. | *How-to:* Start by removing dead files and keeping the next change scoped to one task.
- **2**: Large multi-concern commits are common; helpers are copied across folders instead of reused. | *Evidence:* High median files/LOC per commit in git history. | *How-to:* Split your next PR into two focused commits and reuse one shared helper.
- **3**: Authors recognize bloated areas and occasionally trim unused code manually. | *Evidence:* Occasional cleanup commits alongside oversized feature PRs. | *How-to:* Add a short PR checklist asking whether any new file or dependency can be avoided.
- **4**: New modules are usually compact, though legacy churn and duplicate utilities remain. | *Evidence:* Median source file stays concise while older folders still carry bloat. | *How-to:* Track runtime dependencies and remove one redundant abstraction per sprint.
- **5**: Functional parsimony baseline; zero bloat regressions and most changes stay single-purpose. | *Evidence:* Clean dependency manifest and bounded median change size. | *How-to:* Adopt atomic commit guidelines in AGENTS.md or CONTRIBUTING.md.
- **6**: Consistent atomic diffs and deliberate reuse across core modules; reviewers question unnecessary complexity. | *Evidence:* PR reviews routinely simplify proposed diffs before merge. | *How-to:* Ask an adversarial reviewer whether a simpler design achieves the same outcome.
- **7**: Small atomic commits, lean dependency footprint, and regular cleanup of unused files. | *Evidence:* Automated diff/size checks plus adversarial review confirming minimal blast radius. | *How-to:* Measure commit churn trends alongside bundle and source footprint metrics.
- **8**: Less-is-more culture where features simplify surrounding code and maintain minimal runtime dependencies. | *Evidence:* Sustained low median PR size, fast reviews, and zero-bloat budgets in CI. | *How-to:* Review change-size telemetry monthly and prune dormant flags or helpers.
- **9**: Architecture makes simple, minimal solutions the path of least resistance for humans and agents. | *Evidence:* High delivery velocity paired with shrinking or flat codebase complexity. | *How-to:* Document canonical minimal patterns and share reusable examples.
- **10**: Reference-grade parsimony verified longitudinally with lean diffs, tiny runtime footprint, and zero dead code. | *Evidence:* Longitudinal telemetry proving minimal footprint across releases and contributors. | *How-to:* Publish footprint budgets as part of release notes to help adopters stay lean.
