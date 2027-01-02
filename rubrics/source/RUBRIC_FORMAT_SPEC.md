# Rubric Format Specification (`RUBRIC_FORMAT_SPEC.md`)

> **Canonical Format:** Markdown with compact YAML frontmatter (`.md`) under `rubrics/disciplines/<discipline-id>/`, with backward-compatible `.yaml` support for legacy shards and external user extensions.
> **Validation:** `python -m agentic_scorecard --lint-rubrics --check` & `python -m agentic_scorecard --compile-rubrics`.

---

## 1. Hierarchical Directory Layout

Every Discipline (`L1`), Domain (`L2`), Category (`L3`), and Criterion (`L4`) lives once in its canonical shard path:

```text
rubrics/
  registry.yaml
  calibration.yaml
  tiers/
    lite.manifest.yaml
    standard.manifest.yaml
    comprehensive.manifest.yaml
    full-catalog.manifest.yaml
  disciplines/
    <discipline-id>/
      discipline.md              # (or discipline.yaml)
      domains/
        <domain-id>/
          domain.md              # (or domain.yaml)
          criteria/
            <criterion-id>.md    # (or <criterion-id>.yaml)
```

When both `<name>.md` and `<name>.yaml` exist, both Python and Node loaders prefer **`.md`**.

---

## 2. Markdown + YAML Frontmatter Format (`.md`)

Keep structured machine fields in compact YAML frontmatter between leading `---` delimiters, and write human-friendly explanation, trade-offs, and annotated references in Markdown body sections.

```markdown
---
id: eng.solid.srp.file-cohesion
title: File Cohesion & Single Responsibility Bounds
weight: 1.0
tiers: [lite, standard, comprehensive]
isGatekeeper: true
minRequiredScore: 8.0
evidenceSource: internal-repo
assessmentMode: deterministic-no-llm
requiresLlm: false
probeId: probe:srp-file-bounds
parameters:
  - key: idealFileLines
    label: Ideal max lines per file
    default: 500
    unit: lines
    min: 100
    max: 2500
    step: 50
    rationale: Fits comfortably in one human review and focused AI context window.
---

# File Cohesion & Single Responsibility Bounds

## Summary

One-to-two sentence plain-English definition with zero jargon.

## What It Means

Concrete mental model with relatable good vs. bad examples.

## Why It Matters

Real-world impact on delivery speed, reliability, onboarding, or risk.

## Justification

Why this belongs in a governance rubric and what breaks without it.

## Perspectives & Trade-Offs

- **Canonical Source (Clean Architecture)**: A module should have one, and only one, reason to change.
- **Pragmatic Delivery Team**: Over-fragmenting tiny files hurts navigation; prioritize clear seams over line chasing.
- **When to Relax**: Generated schemas, static lookup tables, and declarative test fixtures may legitimately exceed ideal bounds.

## References & Further Reading

- **[Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)** — Robert C. Martin (`book`, Ch. 7 SRP)
  - *Why read:* Explains why cohesion tracks actors and change reasons rather than line counts alone.
  - *Agent research hint:* Distinguish true multi-actor coupling from harmless declarative data tables.

## 1-10 Enablement Guide

- **1**: Multi-thousand-line monoliths mix unrelated concerns. | *Evidence:* Executable files exceed 1,500 lines. | *How-to:* Extract one cohesive helper module.
- **3**: *(intentionally blank)*
- **5**: All executable files stay under the hard ceiling. | *Evidence:* Line scan reports zero violations. | *How-to:* Refactor the top 2-3 longest modules toward the ideal target.
- **7**: 90%+ of source files stay under the ideal target. | *Evidence:* Scoped line checks pass. | *How-to:* Add complexity and import-cycle checks.
- **10**: Reference-grade modularity with zero import cycles. | *Evidence:* Clean AST lint and trend telemetry. | *How-to:* Share boundary templates across sibling repos.

## Improvement Playbook

- Step 1: Audit oversized files using structural AST line counters.
- Step 2: Extract distinct parsing, transport, and rendering concerns.
- Step 3: Tune org/repo line bounds transparently in Policy config.
```

---

## 3. Supported Markdown Sections

| Heading | Parsed Field | Shape |
| :--- | :--- | :--- |
| `## Summary` | `summary` | Plain-English string |
| `## What It Means` | `whatItMeans` | Prose string |
| `## Why It Matters` | `whyItMatters` | Prose string |
| `## Justification` | `justification` | Prose string |
| `## Perspectives & Trade-Offs` | `perspectives` | `[{ lens, summary }]` |
| `## References & Further Reading` | `references` | `[{ title, author, kind, section, url, whyRead, agentResearchHint }]` |
| `## Best Practices` | `bestPractices` | List of strings |
| `## Considerations` | `considerations` | List of strings |
| `## Evaluation Methods` | `evaluationMethods` | List of strings |
| `## Improvement Playbook` | `improvementPlaybook` | List of strings |
| `## Action Item Templates` | `actionItemTemplates` | List of strings |
| `## Agent Instructions` | `agentInstructions` | Prose string |
| `## 1-10 Enablement Guide` | `rankGuide` | Map `"1"`..`"10"` -> `{ summary, evidence, howTo }` or `""` |

Supported `references[].kind` values: `book`, `paper`, `rfc`, `standard`, `article`, `talk`, `course`, `guide`, `documentation`.

---

## 4. Derived Compatibility Fields (Zero Duplication)

To avoid duplicating prose inside `.md` shards, both Python (`rubric_md.py`) and Node (`rubric-md.mjs`) automatically derive:

- `title` from the first `# <Title>` heading when omitted from frontmatter.
- `sourceDoc` from the relative file path when omitted from frontmatter.
- `industryStandards` from `references[]` when omitted from frontmatter.
- `slotAnchors` (`low`, `msp`, `benchmark`, `high`, `aaa`) from `rankGuide` when omitted from frontmatter.

---

## 5. Plan-Lock, Drift Auditing & Extensions

- Compile / refresh tier manifests: `python -m agentic_scorecard --compile-rubrics`
- Lock a deterministic plan: `python -m agentic_scorecard --lock-plan --profile comprehensive`
- Audit zero drift: `python -m agentic_scorecard --audit-plan rubrics/evaluation-plan.lock.yaml`
- Custom extensions under `examples/custom-rubric-extension/` or `<repo>/.repo-scoring/rubrics/` may use either `.md` (frontmatter) or `.yaml`.
