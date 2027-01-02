---
id: eng.schemas.zero-cdn-offline-purity
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.0
evidenceSource: internal-repo
probeId: "probe:zero-cdn-offline-purity"
component: static-web-runtime
tierEvaluation:
  lite: Omitted in lite tier.
  standard: "Scans HTML and CSS files for external runtime CDN `<script>`, `<link>`, or `@import` URLs."
  comprehensive: Verifies zero third-party runtime font/script/stylesheet CDN dependencies, local asset vendoring, and strict offline execution guarantees.
persona:
  role: "Offline-First & Static Asset Security Auditor"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - Offline-First Web Architecture
    - Subresource Integrity (SRI)
    - Zero-CDN Asset Bundling
docsToFollow:
  - rubrics/schema/rubric-pack.schema.json
  - AGENTS.md
slotAnchors:
  msp: Core application runs locally with only minimal documented external links or optional fonts.
  benchmark: "Zero external runtime `<script>` or stylesheet CDN links; optional assets degrade gracefully offline."
  aaa: "100% self-contained offline runtime across HTML/CSS/JS with automated CI zero-CDN enforcement and CSP `default-src 'self'`."
  low: "App breaks offline due to unpinned `cdn.jsdelivr.net`, `unpkg.com`, or Google Fonts blocking render."
  high: Zero external runtime CDN URLs verified by static scanner across every HTML and CSS asset.
---

# Zero-CDN Static Asset & Offline Runtime Purity

## Summary

Evaluates zero-cdn static asset & offline runtime purity within Formal Schemas & Dependency Hygiene (internal-repo) to ensure teams move reliably beyond baseline gaps.

## What It Means

Strong posture looks like: Zero external runtime `<script>` or stylesheet CDN links; optional assets degrade gracefully offline. Weak posture looks like: App breaks offline due to unpinned `cdn.jsdelivr.net`, `unpkg.com`, or Google Fonts blocking render.

## Why It Matters

Meeting this bar strengthens formal schemas & dependency hygiene outcomes by reducing silent defects, ambiguity, and downstream rework.

## Justification

Tracked separately because zero-cdn static asset & offline runtime purity represents a distinct, verifiable capability inside Engineering Design & Architecture that cannot be inferred reliably from unrelated metrics.

## Perspectives & Trade-offs

- **Canonical origin**: Anchored in OWASP Content Security Policy (CSP) Self-Hosted Assets, Offline-First Progressive Web App Standards.
- **Pragmatic delivery**: Focus first on the practical 80/20 step: Vendor all runtime scripts, stylesheets, icons, and fonts locally inside the repository.
- **When to relax**: Apply proportionally — Non-runtime `<a href>`, canonical, and Open Graph metadata links are excluded from runtime purity violations.

## References & Further Reading

- **[The Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)** — Robert C. Martin (`article`, Dependency Rule & Component Boundaries)
  - *Why read:* Concise visual mental model for isolating pure domain logic from frameworks, UI, and storage.
  - *Agent research hint:* Evaluate `eng.schemas.zero-cdn-offline-purity` (internal-repo) against: Zero external runtime `<script>` or stylesheet CDN links; optional assets degrade gracefully offline.
- **[Domain-Driven Design Reference](https://www.domainlanguage.com/ddd/reference/)** — Eric Evans (`guide`, Bounded Contexts & Ubiquitous Language)
  - *Why read:* Clarifies how naming, module boundaries, and contracts prevent model drift across teams.
  - *Agent research hint:* Inspect whether domain terminology matches consistently across code symbols, schemas, and docs.

## Best Practices

- Vendor all runtime scripts, stylesheets, icons, and fonts locally inside the repository.
- Ban external CDN `<script>` and `@import` URLs from offline-capable tools and static sites.

## Considerations

- Non-runtime `<a href>`, canonical, and Open Graph metadata links are excluded from runtime purity violations.

## Evaluation Methods

- Automated static HTML/CSS external runtime URL scan (`scan_static_external_cdn_links`).

## Improvement Playbook

- Step 1: Run `scan_static_external_cdn_links` against all HTML and CSS assets to list runtime external URLs
- Step 2: Vendor required fonts/scripts locally or switch to native system font stacks
- Step 3: Enforce zero external CDN runtime links in PR CI
