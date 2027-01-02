---
id: prod.trace.adr-guides-and-dev-playbook
weight: 1.0
origin: core
tiers:
  - standard
  - comprehensive
isGatekeeper: false
minRequiredScore: 5.5
evidenceSource: internal-repo
assessmentMode: static-plus-llm
requiresLlm: false
verificationTracks:
  - static
  - adversarial
probeId: "probe:adr-guides-playbook"
component: core-engine-and-presets
tierEvaluation:
  lite: Check for basic contributor/agent instructions and a place to record decisions.
  standard: Verify numbered ADRs, PR/change templates, and clear workflow guides in the repo.
  comprehensive: Confirm unbroken decision-to-code traceability and up-to-date living guides.
persona:
  role: "Knowledge & Decision Traceability Guide"
  personality: Supportive, practical, treating documentation as shared memory rather than red tape.
  expertise:
    - Architecture Decision Records (ADRs)
    - "Developer & Agent Instruction Sets"
    - Lightweight Project Tracking
docsToFollow:
  - AGENTS.md
  - CONTRIBUTING.md
  - docs/FRAMEWORK_ARCHITECTURE.md
industryStandards:
  - Michael Nygard Architecture Decision Records (ADRs)
  - MADR (Markdown Architectural Decision Records)
  - Docs-as-Code Engineering Playbooks
slotAnchors:
  low: Tribal knowledge lives only in chat threads; no guides explain how to work or record decisions.
  msp: Basic README and a contributor or agent guide exist with occasional decision notes.
  benchmark: Numbered ADRs, clear dev/agent playbooks, and PR templates capture intent and trade-offs.
  high: Living guides link decisions, plans, and changes so new humans or agents onboard effortlessly.
  aaa: Reference-grade institutional memory with verified decision lineage and effortless blind-replay clarity.
---

# ADR Recording, Dev Guides & Decision Traceability

## Summary

Checks for Architecture Decision Records (ADRs), practical development guides, change-recording discipline, and project-management traceability.

## What It Means

Good: compact dated ADRs explaining context/decision/consequences alongside a clear developer guide explaining branching, testing, and recording work. Bad: major architecture shifts buried only in old chat threads.

## Why It Matters

Preserves the 'why' behind non-obvious choices across team turnover, long branches, and multi-session AI agent work.

## Justification

Without written decision records, future contributors and agents unwittingly undo intentional safeguards.

## Perspectives & Trade-offs

- **Canonical origin**: Built on Michael Nygard's ADR format and docs-next-to-code engineering governance.
- **Pragmatic delivery**: Write one short ADR (<1 page) for meaningful architectural shifts and keep developer guides concise and command-backed.
- **When to relax**: Minor patches and dependency bumps belong in PR descriptions and changelogs, not formal ADRs.

## References & Further Reading

- **[Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)** — Michael Nygard (`article`, ADR Template)
  - *Why read:* Standard minimal format for durable architecture records.
  - *Agent research hint:* Look for ADR directories, branch/PR workflow guides, and decision links.
- **[ADR GitHub Organization](https://adr.github.io/)** — Joel Parker Henderson (`guide`, Examples & Best Practices)
  - *Why read:* Practical catalog of lightweight ADR styles suited to different team sizes.
  - *Agent research hint:* Verify guides tell both humans and agents how to record changes and decisions.

## Best Practices

- Record why meaningful architectural decisions were made in short numbered ADRs.
- Keep AGENTS.md, CONTRIBUTING.md, and PR templates crisp, actionable, and current.

## Considerations

- Favor short, searchable markdown decisions over heavyweight bureaucracy.

## Evaluation Methods

- Scan for ADR directories, AGENTS.md/CONTRIBUTING.md guides, PR templates, and roadmap/changelog docs.

## Improvement Playbook

- Step 1: Add concise AGENTS.md and CONTRIBUTING.md guides covering setup, testing, and workflow
- Step 2: Record significant choices as short numbered ADRs with context and trade-offs
- Step 3: Link PRs, roadmap items, and changelogs back to decisions for effortless traceability

## 1–10 Enablement Guide

- **1**: No instructions or decision records exist; contributors guess conventions from source files. | *Evidence:* Missing AGENTS.md, CONTRIBUTING.md, and ADR folder. | *How-to:* Add a 1-page CONTRIBUTING.md or AGENTS.md explaining how to run tests and submit changes.
- **2**: Minimal README notes exist, but decisions and project workflow live outside the repo. | *Evidence:* README only; no ADR folder or PR template. | *How-to:* Create docs/adr/ with a short template for recording context, decision, and consequences.
- **3**: Ad-hoc markdown notes explain a few choices, though structure and naming vary. | *Evidence:* Unnumbered design notes scattered across docs. | *How-to:* Number decisions chronologically and link them from your architecture doc.
- **4**: Clear contributor instructions exist alongside at least one recorded architecture decision. | *Evidence:* CONTRIBUTING.md or AGENTS.md plus initial ADRs. | *How-to:* Add a lightweight PR template asking for intent, verification steps, and rollback notes.
- **5**: Functional baseline with dev/agent guides, PR template, and numbered ADRs for major choices. | *Evidence:* Consistent AGENTS.md, CONTRIBUTING.md, PR template, and ADR directory. | *How-to:* Review guides periodically when CLI flags or workflows change.
- **6**: Decisions record alternatives considered and link directly to related issues or PRs. | *Evidence:* ADRs include context, options, trade-offs, and cross-links. | *How-to:* Ask reviewers to verify major design PRs include a brief ADR update.
- **7**: Numbered ADRs, clear dev/agent playbooks, and PR templates capture intent and trade-offs. | *Evidence:* Structured ADR index, synced docs, and verified change templates. | *How-to:* Audit whether a fresh contributor can reconstruct recent decisions without chat history.
- **8**: Living guides connect decisions, roadmap items, and releases with minimal drift. | *Evidence:* Cross-linked ADRs, changelog, roadmap, and automated doc-link checks. | *How-to:* Use automated checks to flag broken doc links and stale references.
- **9**: Institutional memory stays concise and immediately actionable for both human teams and AI agents. | *Evidence:* High onboarding clarity measured via blind-replay reviews. | *How-to:* Prune superseded ADRs clearly and keep active guides focused on current practice.
- **10**: Reference-grade institutional memory with verified decision lineage and effortless blind-replay clarity. | *Evidence:* Complete searchable lineage from rationale through release with live contributor feedback. | *How-to:* Publish ADR templates and guides as reusable patterns for sibling repositories.
