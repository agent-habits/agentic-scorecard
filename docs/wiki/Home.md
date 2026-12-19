# `Agentic Scorecard` GitHub Wiki — Home

[![Practices Agent Habits](../../docs/assets/badges/practices-agent-habits.svg)](https://agent-habits.github.io)

Welcome to the official GitHub Wiki for **`Agentic Scorecard` (`@agent-habits/agentic-scorecard`)** — the 4-level hierarchical governance and repository scoring platform (**`Disciplines → Domains → Categories → Criteria`**) enabling **Human-Above-the-Loop** software and agentic development.

Part of the **[Agent Habits (`agent-habits.github.io`)](https://agent-habits.github.io)** organization.

---

## Wiki Navigation & Chapters

1. **[01 — Quickstart & External Project Adoption Guide](01-Quickstart-and-Adoption-Guide.md)**
   * Score any repository in 60 seconds using the Python primary engine, Node CLI, interactive Web Command Center (`--serve-portal`), drop-in `agentic-scorecard.config.json`, BYO-LLM endpoints, or self-provisioned Docker Compose (`bundled-llm` / `byo-host`).
2. **[02 — The 4-Level Hierarchy, 20-Discipline Corpus & 1–10 Calibration](02-Four-Level-Hierarchy-and-Disciplines.md)**
   * Deep dive into `Disciplines -> Domains -> Categories -> Criteria` across all **9 Core / 20 Total Disciplines (94 Criteria)**, progressive tiers (`lite` -> `standard` -> `comprehensive` -> `full-catalog`), and anti-inflation `1–10` calibration.
3. **[03 — Four Scoring Routines, Ticket Intent & Multi-Dimensional Collateral Protection](03-Scoring-Routines-and-PR-Gating.md)**
   * Running `once`, `periodic` (`daily`/`weekly`), `pr-diff`, and `ticket-intent` routines, plus catching cross-discipline collateral damage.
4. **[04 — Internal vs. External Operational Evidence & The `agent-habits` Discipline](04-Operational-Data-and-Agent-Habits.md)**
   * Separating `internal-repo` criteria from `external-operational` criteria, registering API/CI/FinOps/Human operational feeds via `docs/templates/operational/`, and scoring the 4-pillar `agent-habits` discipline.
5. **[05 — Version Schemas, Instruction Fingerprinting & Migration Guide](05-Version-Schemas-and-Migration-Guide.md)**
   * How `versionMetadata` tracks framework schema versions and user instruction hashes over time, audits locked plans (`--audit-plan`), and migrates legacy configs via `--migrate`.
6. **[06 — Polyglot Packaging (`npm`, Python, GitHub Action) & Downloadable Instruction Bundles](06-Packaging-and-Distribution.md)**
   * How to prepare, build, and use `agentic-scorecard` as a local Python package (`pyproject.toml` / `agentic_scorecard`), Node CLI (`package.json`), GitHub Composite Action (`action.yml`), or air-gapped Offline Markdown `.zip` Kit.

---

## Key Reference Guides & Samples

* **[Agent Habits Cross-Link Kit (`docs/AGENT_HABITS_CROSSLINKS.md`)](../AGENT_HABITS_CROSSLINKS.md)** — Ready-to-paste badge embeds, ecosystem cards, and cross-links for `agent-habits` & `agent-habits.github.io`.
* **[Rubric Corpus & Tier Audit (`docs/RUBRIC_CORPUS_AND_TIER_AUDIT.md`)](../RUBRIC_CORPUS_AND_TIER_AUDIT.md)** — Verified audit of all 20 Disciplines and 93 Criteria with per-criterion standards and improvement playbooks.
* **[Docker Compose Local Runtime (`docker/README.md`)](../../docker/README.md)** — Turnkey container stack with Hugging Face GGUF / Ollama auto-pull (`bundled-llm`) or host/remote BYO-LLM endpoints (`byo-host`).
* **[Examples & Sample Outputs (`examples/README.md`)](../../examples/README.md)** — Reference configs (`lightweight-starter`, `game-and-interactive-app`, `full-product-governance`, `custom-rubric-extension`) and reproducible CLI outputs ([`SAMPLE_OUTPUTS.md`](../../examples/SAMPLE_OUTPUTS.md)).
