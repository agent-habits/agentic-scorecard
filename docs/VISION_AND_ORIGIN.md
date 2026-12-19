# Origin Vision & Philosophy — `Agentic Scorecard` Framework

> **Status:** Authoritative Founding Vision
> **Organization:** [Agent Habits (`agent-habits`)](https://agent-habits.github.io)
> **Repository:** `agent-habits/agentic-scorecard`
> **Author:** Inbar Rose (<https://inbarrose.com>)

---

## 1. Core Thesis: From "Human-in-the-Loop" to "Human-Above-the-Loop"

### 1.1 The Compilation Analogy for Agentic Development

In early computing, programmers inspected assembly output by hand. As compilers matured and gained formal verification, type systems, and deterministic optimization passes, humans stopped reviewing compiled machine code and focused on higher-level architecture and product behavior.

In high-velocity agentic software development, AI coding agents generate commits, refactors, tests, and documentation at a pace where **human line-by-line PR review becomes the primary bottleneck and failure point**.

* Humans cannot sustainably review thousands of lines of agent-generated code every hour without rubber-stamping or burning out.
* Instead, humans author **Governance, Policies, Architecture Contracts, and Scoring Rubrics**, and review the **Product** and its **Rolled-Up Telemetry Over Time**.

### 1.2 The Governance Shift

| Dimension | Human-in-the-Loop (Legacy) | Human-Above-the-Loop (`agentic-scorecard`) |
| :--- | :--- | :--- |
| **Human Role** | Line-by-line code reviewer & bottleneck | Policy architect, rubric designer & product governor |
| **PR Gate** | Manual human approval on every diff | Automated multi-chair rubric evaluation & score delta gate |
| **Quality Signal** | Subjective "LGTM" comments | Calibrated `1.0–10.0` scores across Disciplines → Domains → Categories → Criteria |
| **Trend Visibility** | None (ephemeral PR comments) | Longitudinal score ledger, trend tracking, degradation blocking |
| **Agent Guidance** | Vague prompt instructions | Structured persona chairs, explicit 1–10 slot anchors, detractors, and next-step directives |

---

## 2. Alignment with the Seven Habits of Effective Agentic Systems

As part of the **`agent-habits`** ecosystem, **`agentic-scorecard`** operationalizes all seven canonical habits:

1. **[Habit 1: Clearly Bounded Role](https://agent-habits.github.io/habits/habit-1/)** — Every evaluation node assigns a narrowly bounded Expert Chair Persona with explicit scope, expertise, and anti-goals.
2. **[Habit 2: Embedded in Workflows](https://agent-habits.github.io/habits/habit-2/)** — Scoring runs natively inside Git hooks, CI/CD pipelines, PR gates, and CLI commands, producing structured JSON scorecards and reports.
3. **[Habit 3: Explicit Constraints](https://agent-habits.github.io/habits/habit-3/)** — Gatekeeper criteria, hard score ceilings, anti-inflation caps, and automatic deduction penalties enforce non-negotiable architectural invariants.
4. **[Habit 4: Defers Irreversibility](https://agent-habits.github.io/habits/habit-4/)** — When a PR degrades a protected discipline or violates a gatekeeper criterion, the framework blocks automatic merge and escalates to the human governor.
5. **[Habit 5: Optimizes for System Outcomes](https://agent-habits.github.io/habits/habit-5/)** — Prevents local agent "cleverness" that harms global maintainability, UX cohesion, or operational budgets by rolling all criteria up into a balanced system score.
6. **[Habit 6: Progress Through Structure](https://agent-habits.github.io/habits/habit-6/)** — Replaces freeform LLM "vibe checks" with strict 1–10 behavioral rubrics, commented YAML manifests, and deterministic rollup formulas.
7. **[Habit 7: Visible Accountability](https://agent-habits.github.io/habits/habit-7/)** — Every score requires linked evidence, explicit **Detractors**, and actionable **Next Steps**.

---

## 3. Architectural Design Principles

* **4-Level Hierarchy (`Disciplines → Domains → Categories → Criteria`):** Every atomic criterion carries 1–10 behavioral slot anchors (`1 = Broken/Hostile`, `5 = MSP Baseline`, `7 = High-Quality Benchmark`, `10 = Reference Standard`).
* **Anti-Inflation Adversarial Review:** Every high score requires concrete file-path or metric evidence; ungrounded praise is capped deterministically.
* **Dual-Track Evidence Separation:** Separates verifiable **`internal-repo`** checks from **`external-operational`** telemetry so static scans never pretend to verify runtime behavior.
* **Zero-Dependency Portability:** Runs directly with Python `>= 3.9` stdlib or Node.js `>= 18` stdlib—zero external runtime dependencies.
* **Modular Commented YAML Corpus:** All `20` disciplines, `68` domains, and `149` criteria live as small, human-readable YAML files with extension manifest hooks and automated schema/link linting.
