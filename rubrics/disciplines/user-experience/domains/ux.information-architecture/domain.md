---
id: ux.information-architecture
weight: 0.85
origin: core
tiers:
  - comprehensive
persona:
  role: Technical Information Architect
  personality: Demands signal-first hierarchy—executive summary first, granular criteria and SHA evidence expandable on demand.
  expertise:
    - Progressive Disclosure
    - Executive Scannability
    - Evidence Attribution Formatting
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - src/node/reporters/markdown-reporter.mjs
categories:
  - id: ux.ia.disclosure-and-clarity
    title: "Multi-Level Progressive Disclosure & Evidence Layering"
    weight: 1.0
    tiers:
      - comprehensive
    origin: core
    persona:
      role: Information Hierarchy Critic
      personality: Checks that expanding from 24 to 75 criteria preserves crystal-clear executive scannability.
      expertise:
        - Layered Reporting
        - Collapsible Drilldowns
        - Executive Tables
    docsToFollow:
      - src/node/reporters/markdown-reporter.mjs
      - src/node/reporters/html-dashboard-reporter.mjs
    bestPractices:
      - "Group criteria cleanly by `Discipline -> Domain -> Category` and summarize active detractors at the top."
    considerations:
      - Reports must stay readable for busy engineering governors within 30 seconds.
    evaluationMethods:
      - Audit progressive disclosure structures in reporters
    criteriaIds:
      - ux.ia.progressive-disclosure-and-evidence-clarity
      - ux.ia.empty-error-and-loading-states
---

# Progressive Disclosure & Evidence Scannability

## Summary

Evaluates progressive disclosure, evidence clarity, and clean empty, loading, and error states across every screen and report.

## What It Means

Show the plain-English headline first, tuck raw technical evidence one click deeper, and always explain clearly when a list is empty or still loading.

## Why It Matters

Reduces cognitive overload and builds operator trust by never leaving users staring at blank screens or unexplained errors.

## Justification

Dumping every field at once causes decision fatigue; hiding context forces users to dig through source code.

## Perspectives & Trade-offs

- **Canonical origin**: Rooted in Information Architecture principles (Rosenfeld, Morville, Arango) and NN/g visibility heuristics.
- **Pragmatic delivery**: Group views by human tasks (Posture, Operations, Governance, Settings) with obvious breadcrumbs and back-links.
- **When to relax**: Tiny single-view reports need clear section order rather than multi-page navigation hierarchies.

## References & Further Reading

- **[NN/g: Progressive Disclosure](https://www.nngroup.com/articles/progressive-disclosure/)** — Jakob Nielsen (`article`, Managing Complexity)
  - *Why read:* Classic explanation of keeping common tasks simple while preserving deep power.
  - *Agent research hint:* Check default view density, expandable evidence details, and loading/empty copy.
- **[NN/g: Visibility of System Status](https://www.nngroup.com/articles/visibility-system-status/)** — Jakob Nielsen (`article`, Feedback & States)
  - *Why read:* Shows why long-running actions need clear live progress feedback.
  - *Agent research hint:* Inspect async scan/copilot flows for honest progress, empty, and error states.

## Best Practices

- Present L1 executive summary before L4 criterion drilldowns, pairing every report with detractors and next steps.

## Considerations

- Prevents wall-of-text fatigue as comprehensive rubrics scale to 60–75 criteria.

## Evaluation Methods

- Inspect Markdown and HTML reporter hierarchy layering
