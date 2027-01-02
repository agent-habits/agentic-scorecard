---
id: prod.gov.criterion-justification-and-multi-perspective
weight: 1.0
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 6.5
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
verificationTracks:
  - static
probeId: "probe:gov-ergo-criterion-justification"
origin: core
tierEvaluation:
  standard: Check that rubric/policy definitions explain what each check means, why it matters, and cite primary references.
  comprehensive: Verify multi-perspective trade-offs (including when to relax), annotated research hints, and automated readability linting.
persona:
  role: Governance Epistemology & Rationale Reviewer
  personality: Skeptical of dogmatic checklists; insists every rule justify itself honestly with trade-offs and real sources.
  expertise:
    - Governance Rationale
    - Multi-Perspective Trade-Offs
    - Source Attribution
docsToFollow:
  - AGENTS.md
  - docs/FRAMEWORK_ARCHITECTURE.md
parameters: []
---

# Criterion Justification & Multi-Perspective Context

## Summary

Verifies that every governance discipline, domain, and criterion clearly explains what it means, why it matters, why it belongs, competing viewpoints (including when to relax it), and annotated real references.

## What It Means

Good: clicking any rule reveals plain-English meaning, real-world impact, canonical book/standard origins, pragmatic 80/20 delivery guidance, honest *when-to-relax* exceptions, and links with research hints for deep reviews. Bad: bare rule names and unexplained magic thresholds demanding blind obedience.

## Why It Matters

Teams adopt standards willingly when they understand the reasoning and trade-offs, and push back rightly against unexplained dogma. Annotated references also give comprehensive LLM/agent audits real grounding instead of generic filler.

## Justification

A scoring framework that cannot justify its own criteria loses credibility quickly and invites metric gaming rather than sound engineering judgment.

## Perspectives & Trade-offs

- **Canonical origin**: Grounded in Michael Nygard's ADR philosophy (record context and consequences) and OpenSSF Scorecard transparency norms.
- **Pragmatic delivery**: Enforce concise narrative coverage via automated readability linting (`>= 8.5/10`) across disciplines, domains, and criteria.
- **When to relax**: Private draft custom rules may start with a concise summary while iterating, maturing full perspectives before team-wide rollout.

## References & Further Reading

- **[Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)** — Michael Nygard (`article`, Context / Decision / Consequences)
  - *Why read:* Explains why capturing trade-offs alongside decisions preserves credibility and context.
  - *Agent research hint:* Check whether rubric/policy entries explain rationale and honest trade-offs rather than bare rules.
- **[OpenSSF Scorecard — Checks Documentation](https://scorecard.dev/)** — OpenSSF (`guide`, Transparent Check Rationale)
  - *Why read:* Real-world model explaining risk, rationale, and remediation clearly for every check.
  - *Agent research hint:* Verify annotated reference links and automated readability completeness auditing.

## Best Practices

- Include *When to relax* alongside canonical origins so every criterion teaches balanced judgment instead of rigid dogma.
- Annotate every reference with *Why read* (for humans) and *Agent research hint* (for deep automated analysis).

## Considerations

- Never fabricate URLs or pad references with unrelated standards.

## Evaluation Methods

- Automated human-readability audit across `rubrics/disciplines/**/*.md`, checking narrative fields, perspectives, and annotated references.

## Improvement Playbook

- Step 1: Extend rubric schema with `summary`, `whatItMeans`, `whyItMatters`, `justification`, `perspectives`, and annotated `references`.
- Step 2: Enrich core disciplines, domains, and flagship criteria first, then converge the entire corpus.
- Step 3: Gate corpus readability (`>= 8.5/10`) automatically inside the rubric linter.

## 1–10 Enablement Guide

- **1**: Rules list bare titles or IDs with no rationale, trade-offs, or cited sources. | *Evidence:* Zero narrative or reference fields found. | *How-to:* Add a 1-sentence summary and primary source link to each rule.
- **4**: Short summaries exist, but lack justification, counter-views, or annotated references. | *Evidence:* Partial narrative fields without perspectives/whyRead. | *How-to:* Add *When to relax* trade-offs and human-facing reference notes.
- **6**: Core rules carry full narratives and real references, with remaining entries still catching up. | *Evidence:* Wave 1 enrichment complete; linter tracks missing fields. | *How-to:* Converge remaining entries and enable readability floor checks.
- **8**: Corpus-wide readability exceeds `8.5/10` with multi-perspective trade-offs and annotated references enforced in linting. | *Evidence:* Automated readability lint gate passes cleanly. | *How-to:* Surface narratives prominently inside Reading Rooms and detail views.
- **10**: 100% of built-in disciplines, domains, and criteria carry complete, verified narratives, trade-offs, and research hints. | *Evidence:* `readabilityScore: 10.0/10.0` with `0` violations and dedicated Reading Rooms. | *How-to:* Audit references periodically for link rot and new canonical editions.
