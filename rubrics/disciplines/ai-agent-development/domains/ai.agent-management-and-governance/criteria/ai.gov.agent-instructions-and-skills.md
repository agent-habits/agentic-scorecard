---
id: ai.gov.agent-instructions-and-skills
weight: 1.0
origin: core
tiers:
  - lite
  - standard
  - comprehensive
isGatekeeper: true
minRequiredScore: 8.5
evidenceSource: internal-repo
probeId: "probe:ai-agent-instructions-and-skills"
component: agent-skills-and-rules
tierEvaluation:
  lite: "Verifies a root AI entrypoint (`AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`, or `.cursorrules`) exists with real operating rules."
  standard: "Verifies root AI instructions plus modular skills/rules (`.agents/skills/*/SKILL.md`, `.agents/rules/*.md`), explicit forbidden boundaries, and runnable verification commands."
  comprehensive: "Audits instruction substance (not just file presence): multi-tool root entrypoints, progressive-disclosure skills/rules/personas, explicit guardrails & forbidden actions, embedded verification commands, and session orientation/decision pointers."
persona:
  role: "Agent Skill & Instruction Architect"
  personality: Unsparing, evidence-driven, anti-inflationary, and constructive.
  expertise:
    - AGENTS.md Design
    - SKILL.md Progressive Disclosure
    - Workspace Rules
docsToFollow:
  - AGENTS.md
  - .agents/skills/agentic-scorecard/SKILL.md
  - .agents/rules/agentic-scorecard-governance.md
industryStandards:
  - AGENTS.md Open Specification
  - "Agent Skills Progressive Disclosure (`SKILL.md`)"
  - Scoped Behavioral Guardrails
slotAnchors:
  msp: "Basic `AGENTS.md`, `CLAUDE.md`, or copilot instructions file exists at repository root with minimal guidance."
  benchmark: "Substantive `AGENTS.md` paired with scoped workspace rules/skills, explicit forbidden actions, and runnable verification commands."
  aaa: "Full multi-tool instruction ecosystem: root entrypoints, progressive-disclosure `SKILL.md` skills, scoped rules/personas, forbidden/escalation boundaries, runnable verify commands, and session orientation links."
  low: "Zero agent instructions or empty boilerplate; AI assistants guess conventions and push unreviewed changes to `main`."
  high: "`AGENTS.md` + `.agents/skills/agentic-scorecard/SKILL.md` + `.agents/rules/agentic-scorecard-governance.md` + explicit guardrails & runnable CI commands."
---

# Structured Agent Operating Instructions (`AGENTS.md`), Skills (`SKILL.md`) & Rules

## Summary

Checks for substantive, concise root AI instruction files (`AGENTS.md` / `CLAUDE.md` / `.github/copilot-instructions.md`) paired with scoped modular skills and rules.

## What It Means

Good: concise root entrypoint naming repo commands, branch policy, architecture bounds, and modular task skills loaded only when relevant. Bad: missing files, empty stubs, or a 900-line wall of contradictory prompts.

## Why It Matters

Prevents coding agents from guessing test commands, violating branch rules, or rewriting unrelated architecture.

## Justification

Without discoverable repo-native instructions, every new agent session restarts from zero and repeats the same mistakes.

## Perspectives & Trade-offs

- **Canonical origin**: Aligned with the emerging `AGENTS.md` convention and modular agent-skill design.
- **Pragmatic delivery**: Put universal invariants in root `AGENTS.md` (<150 lines) and push specialized playbooks into on-demand skill files.
- **When to relax**: Repos that forbid AI-assisted contributions should state that clearly in `CONTRIBUTING.md` instead of authoring skills.

## References & Further Reading

- **[AGENTS.md Specification](https://agents.md/)** — AGENTS.md Community (`standard`, Root Instructions)
  - *Why read:* Open cross-tool convention for concise repository guidance for coding agents.
  - *Agent research hint:* Verify existence, substance, modularity, and accuracy of commands/paths.
- **[Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)** — Anthropic (`article`, Clear Interfaces & Tool Context)
  - *Why read:* Recommends crisp, minimal, grounded guidance over giant ambiguous prompts.
  - *Agent research hint:* Check instruction size, scoped rules/skills, and absence of stale commands.

## Best Practices

- Ship root `AGENTS.md` (or `CLAUDE.md`/copilot instructions), auto-discovered `.agents/skills/*/SKILL.md`, `.agents/rules/*.md`, and explicit persona guides.
- Include concrete substance inside instructions: forbidden actions/boundaries, atomic commit loop, runnable verify commands (commands outrank documents), and session start/stop orientation links.

## Considerations

- 100% internal-repo evidence; inspects instruction content substance rather than crediting empty boilerplate files.

## Evaluation Methods

- Inspect root entrypoints (`AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`, `.cursorrules`), modular `.agents/`/`.claude/`/`.cursor/` files, and content signals (boundaries, verify commands, session orientation).

## Improvement Playbook

- Step 1: Keep concise build/test/constraint invariants, forbidden actions, and runnable verify commands in root `AGENTS.md`
- Step 2: Put deep procedural workflows in progressive-disclosure `.agents/skills/*/SKILL.md` and scoped `.agents/rules/*.md` files
- Step 3: Add session start/stop orientation links (`docs/`, ADRs, status) and package portable bundles for multi-agent adoption
