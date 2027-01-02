---
id: prod.lifecycle-traceability
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
persona:
  role: "Engineering Program & Traceability Director"
  personality: Methodical, ensuring every decision, plan, and task is immortalized and cross-linked before execution.
  expertise:
    - Architecture Decision Records (ADRs)
    - Record-First Resilience
    - Agile Backlog Management
docsToFollow:
  - src/portal/ROADMAP.md
  - docs/FRAMEWORK_ARCHITECTURE.md
categories:
  - id: prod.trace.adrs-and-backlog
    title: "ADRs, Backlog & Record-First Execution Plans"
    weight: 1.0
    tiers:
      - standard
      - comprehensive
    origin: core
    persona:
      role: Traceability Auditor
      personality: "Verifies unbroken Prompt -> ADR -> Initiative -> Epic -> Story -> Task -> Plan lineage."
      expertise:
        - ADR Authoring
        - Requirement Traceability
        - Stored Execution Plans
    docsToFollow:
      - src/portal/ROADMAP.md
      - docs/FRAMEWORK_ARCHITECTURE.md
      - docs/FRAMEWORK_ARCHITECTURE.md
    bestPractices:
      - Commit governance records and stored plans to Git before editing implementation code.
    considerations:
      - Link backlog items directly to ADRs and prompts.
    evaluationMethods:
      - "Verify docs/adr/*.md, docs/FRAMEWORK_ARCHITECTURE.md*.md, docs/FRAMEWORK_ARCHITECTURE.md, and src/portal/ROADMAP.md"
    criteriaIds:
      - prod.trace.adr-and-backlog-completeness
      - prod.trace.record-first-plan-persistence
      - prod.trace.release-notes-and-changelog-hygiene
      - prod.trace.adr-guides-and-dev-playbook
      - prod.gov.criterion-justification-and-multi-perspective
---

# ADR, Prompt Ledger & Backlog Traceability

## Summary

Verifies that architectural choices, development plans, work items, and release notes are recorded cleanly next to the codebase.

## What It Means

When someone asks 'why was it built this way?', an ADR, PR summary, or changelog gives the exact reasoning in seconds.

## Why It Matters

Preserves institutional memory across team changes, long branches, and multi-session AI agent handoffs.

## Justification

Tribal knowledge evaporates rapidly; without written decisions, teams repeatedly reverse good choices or break invariants.

## Perspectives & Trade-offs

- **Canonical origin**: Built on Michael Nygard's ADR pattern, Keep a Changelog, and Semantic Versioning.
- **Pragmatic delivery**: Record compact ADRs for structural decisions, update release notes on every shipped change, and keep indexes concise.
- **When to relax**: Trivial typo fixes or formatting commits only need a crisp commit message rather than an ADR.

## References & Further Reading

- **[Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)** — Michael Nygard (`article`, Context / Decision / Consequences)
  - *Why read:* Lightweight blueprint for maintainable engineering decision records.
  - *Agent research hint:* Look for dated ADRs, contributor guides, and trace links between changes and rationale.
- **[Keep a Changelog](https://keepachangelog.com/en/1.1.0/)** — Olivier Lacan (`standard`, Human-Readable Releases)
  - *Why read:* Makes version changes understandable for humans instead of raw commit dumps.
  - *Agent research hint:* Check CHANGELOG hygiene and alignment with Semantic Versioning.

## Best Practices

- Maintain numbered ADRs in docs/adr/, stored plans in docs/FRAMEWORK_ARCHITECTURE.md, and tracked BL-XX items in src/portal/ROADMAP.md.

## Considerations

- Guarantees zero lost context if an LLM session restarts mid-task.

## Evaluation Methods

- Scan docs/adr/, docs/FRAMEWORK_ARCHITECTURE.md, docs/FRAMEWORK_ARCHITECTURE.md, and src/portal/ROADMAP.md
