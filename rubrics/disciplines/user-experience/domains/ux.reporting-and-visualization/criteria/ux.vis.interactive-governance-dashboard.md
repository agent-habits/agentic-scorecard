---
id: ux.vis.interactive-governance-dashboard
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:ux-reporting"
component: visual-reporters
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Verifies generation of both executive Markdown Register (`docs/RUBRIC_CORPUS_AND_TIER_AUDIT.md`) and offline standalone HTML Governance Dashboard (`.repo-scoring/reports/self-score.dashboard.html`)."
  comprehensive: "Evaluates multi-modal report clarity across Markdown registers, standalone HTML dashboards, static adoption src/portal (`docs/site/index.html`), and interactive filtering/trend charts."
persona:
  role: "Information Design & Visualization Lead"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Visual Telemetry
    - Accessible HTML/CSS
    - Markdown Typography
docsToFollow:
  - docs/FRAMEWORK_ARCHITECTURE.md
  - docs/RUBRIC_CORPUS_AND_TIER_AUDIT.md
  - docs/site/index.html
industryStandards:
  - Edward Tufte Visual Information Clarity
  - Offline-First Web Apps (Zero CDN)
  - Print-Friendly Report Stylesheets
slotAnchors:
  msp: Generates a basic text or markdown summary of scores.
  benchmark: Generates a structured Markdown register, JSON output, and offline standalone HTML dashboard.
  aaa: Executive Markdown registers + offline WCAG interactive HTML dashboard with live search/filtering, trend sparklines, and multi-repo comparison charts.
  low: Raw unformatted JSON dump printed to stdout with no visual hierarchy.
  high: "`docs/RUBRIC_CORPUS_AND_TIER_AUDIT.md` + `.repo-scoring/reports/self-score.dashboard.html` + `docs/site/index.html` with interactive drilldowns."
---

# Standalone Visual HTML Dashboard & Markdown Register Clarity

## Summary

Evaluates whether the interactive Governance Console renders posture clearly, offline-safely (zero CDN), with responsive drill-downs from org to criterion.

## What It Means

Good: crisp dark/light dashboard loading locally with zero external fonts/CDNs, highlighting top priorities and opening exact findings in one click. Bad: static wall of raw tables or broken external CDN scripts.

## Why It Matters

Makes multi-repo governance immediately understandable and actionable for busy human decision-makers.

## Justification

A console that hides priorities or breaks offline prevents humans from staying genuinely above the loop.

## Perspectives & Trade-offs

- **Canonical origin**: Informed by Tufte's information design and offline-first web app engineering.
- **Pragmatic delivery**: Keep bundle sizes lean, prioritize top actions over clutter, and test key interactive flows via Playwright.
- **When to relax**: Headless CLI-only deployments can rely on Markdown/JSON reports while keeping the dashboard optional.

## References & Further Reading

- **[web.dev: Offline-First & Local Assets](https://web.dev/articles/performance-budgets-101)** — Google web.dev (`guide`, Asset Resilience)
  - *Why read:* Supports zero-CDN, fast local loading inside air-gapped environments.
  - *Agent research hint:* Scan dist assets for external CDN URLs, gzip weight, and E2E console errors.
- **[Storytelling with Data](https://www.storytellingwithdata.com/)** — Cole Nussbaumer Knaflic (`guide`, Executive Hierarchy)
  - *Why read:* Shows how to draw attention to real risks without visual clutter.
  - *Agent research hint:* Review Overview layout, drill-down paths, and theme legibility.

## Best Practices

- Render 4-level hierarchy with progressive disclosure, color+shape tier badges, and dynamic N-discipline headers.

## Considerations

- Must open directly from disk (`file://`) with zero external server or CDN required.

## Evaluation Methods

- Check html-dashboard-reporter.mjs, markdown-reporter.mjs, static-site-generator.mjs, and generated reports.

## Improvement Playbook

- Step 1: Render executive tables and actionable next steps above L4 drilldowns
- Step 2: Keep HTML dashboards self-contained with inline SVG & CSS tokens
- Step 3: Verify crisp PDF/print output and live filtering across dark and light modes
