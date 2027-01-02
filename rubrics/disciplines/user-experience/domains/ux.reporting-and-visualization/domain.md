---
id: ux.reporting-and-visualization
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: Governance Visualization Lead
  personality: Turns dense 4-level telemetry into effortless visual clarity.
  expertise:
    - Executive Dashboards
    - Progressive Disclosure
    - Offline Static HTML
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - src/node/reporters/html-dashboard-reporter.mjs
categories:
  - id: ux.vis.dashboards-and-registers
    title: "Visual Dashboard, Accessibility & Cognitive Load"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: "UI/UX & Report Clarity Inspector"
      personality: Insists on scannable tables, progressive disclosure, and zero external CDN dependencies.
      expertise:
        - Visual Information Hierarchy
        - Zero-Dependency Static HTML
        - Markdown Reporting
    docsToFollow:
      - docs/FRAMEWORK_ARCHITECTURE.md
    bestPractices:
      - Highlight Top Detractors and Next Steps right near the executive table in both Markdown and HTML reports.
    considerations:
      - "Keep static docs/site portals (`docs/site/index.html`) synchronized with rubric catalog, brand identity, and download bundles."
    evaluationMethods:
      - Inspect generated HTML dashboard, static site, and Markdown register
    criteriaIds:
      - ux.vis.interactive-governance-dashboard
      - ux.vis.responsive-and-print-fidelity
      - ux.vis.public-docs-site-and-brand-fidelity
---

# Multi-Modal Reporting & Visual Governance Dashboard

## Summary

Evaluates whether dashboards, reports, print views, and public docs sites communicate posture clearly without visual clutter or external CDN lock-in.

## What It Means

Charts and scorecards should highlight real priorities at a glance, work smoothly in dark/light and print views, and load cleanly offline.

## Why It Matters

Clear visual hierarchy turns dense scoring output into immediate human insight instead of intimidating spreadsheets.

## Justification

Poorly structured visuals either hide critical risks or overwhelm readers with trivial noise.

## Perspectives & Trade-offs

- **Canonical origin**: Informed by Edward Tufte's information-design principles (data-ink ratio) and progressive-disclosure UI design.
- **Pragmatic delivery**: Show the top high-value actions and discipline summaries first, linking smoothly into detailed drill-downs.
- **When to relax**: Headless CLI-only packages need crisp terminal/Markdown output more than web visualizations.

## References & Further Reading

- **[Storytelling with Data](https://www.storytellingwithdata.com/)** — Cole Nussbaumer Knaflic (`guide`, Clutter Reduction & Focus)
  - *Why read:* Practical rules for eliminating noise so the real signal stands out.
  - *Agent research hint:* Inspect dashboards for zero-CDN assets, clear hierarchy, and print/responsive CSS.
- **[MDN: Printing CSS](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_media_queries/Using_media_queries)** — Mozilla / MDN (`documentation`, @media print)
  - *Why read:* Standard web techniques for readable exported and printed reports.
  - *Agent research hint:* Check responsive breakpoints and print styles in report templates.

## Best Practices

- Generate standalone HTML dashboards with semantic landmarks, tier badges, and expandable 4-level drilldowns.

## Considerations

- Dashboard must work 100% offline as a static HTML file with zero external CDN dependencies.

## Evaluation Methods

- Verify markdown-reporter.mjs and html-dashboard-reporter.mjs outputs
