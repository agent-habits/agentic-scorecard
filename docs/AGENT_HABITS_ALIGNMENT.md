# Agent Habits Alignment & Self-Evaluation — `Agentic Scorecard`

[![Practices Agent Habits](../docs/assets/badges/practices-agent-habits.svg)](https://agent-habits.github.io)

> **Organization:** [Agent Habits (`agent-habits`)](https://agent-habits.github.io)
> **Repository:** `agent-habits/agentic-scorecard`
> **Reference:** [The Seven Habits of Effective Agentic Systems](https://agent-habits.github.io/habits/) & [Governance Philosophy](https://agent-habits.github.io/governance/)

---

## 1. How `agentic-scorecard` Operationalizes the Seven Habits

`agentic-scorecard` is designed as a core governance engine within the `agent-habits` ecosystem. It translates the philosophical tenets of the Seven Habits into executable repository structures, rubrics, and CI gates.

### Habit 1: Clearly Bounded Role

* **Reference:** <https://agent-habits.github.io/habits/habit-1/>
* **Implementation in `agentic-scorecard`:**
  * Every level of the 4-tier hierarchy (`Discipline → Domain → Category → Criterion`) assigns a strictly bounded **Expert Chair Persona** (`persona.role`, `persona.expertise`, `persona.outOfScope`).
  * When an agent evaluates or improves a codebase against a Criterion, it operates strictly within that chair's domain rather than acting as an unbounded generalist.

### Habit 2: Embedded in Workflows

* **Reference:** <https://agent-habits.github.io/habits/habit-2/>
* **Implementation in `agentic-scorecard`:**
  * Scoring is embedded directly inside developer and agent workflows via CLI (`npm run score`, `npx repo-score`), Git pre-push validation (`npm run validate:drift`), and GitHub Actions CI gates (`.github/workflows/ci.yml`).
  * It translates unstructured repository state into structured JSON scorecards (`reports/*.report.json`), longitudinal trend ledgers (`reports/*.history.json`), and human-readable Markdown registers (`docs/SCORING_REGISTER.md`).

### Habit 3: Explicit Constraints

* **Reference:** <https://agent-habits.github.io/habits/habit-3/>
* **Implementation in `agentic-scorecard`:**
  * Every Criterion defines explicit **Gatekeepers** (`isGatekeeper: true`, `minRequiredScore`), **Hard Ceilings** (`maxCeiling`), and **Anti-Patterns** (`antiPatterns`).
  * Automatic deduction penalties enforce hard boundaries (e.g., failing tests, missing ADRs, monolithic files exceeding line limits, or unverified score inflation).

### Habit 4: Defers Irreversibility

* **Reference:** <https://agent-habits.github.io/habits/habit-4/>
* **Implementation in `agentic-scorecard`:**
  * `agentic-scorecard` enables **Human-Above-the-Loop** governance: routine, high-scoring PRs that satisfy all gatekeepers and show non-negative score deltas can proceed without human line-by-line review, while PRs that trigger a **Score Regression** or **Gatekeeper Violation** automatically block and defer to the human governor with a diagnostic diff.

### Habit 5: Optimizes for System Outcomes

* **Reference:** <https://agent-habits.github.io/habits/habit-5/>
* **Implementation in `agentic-scorecard`:**
  * Prevents local optimization traps (e.g., an agent writing clever, terse code that destroys readability, accessibility, or bundle budgets) by evaluating repositories across balanced macro **Disciplines** (`Engineering Design`, `Quality`, `Reliability`, `UX/DX`, `Product`, `Financial`, `Customer Success`).

### Habit 6: Progress Through Structure

* **Reference:** <https://agent-habits.github.io/habits/habit-6/>
* **Implementation in `agentic-scorecard`:**
  * Replaces subjective agent self-congratulation ("100/100 AAA perfection!") with a deterministic 4-level schema, calibrated `1–10` behavioral slot rubrics (`5 = Minimum Shippable Product`, `10 = Reference Benchmark`), and empirical probes.

### Habit 7: Visible Accountability

* **Reference:** <https://agent-habits.github.io/habits/habit-7/>
* **Implementation in `agentic-scorecard`:**
  * Every graded Criterion must record inspectable **`evidence`** (file paths, test metrics, line citations), explicit **`detractors`** (*what is bringing the score down*), and actionable **`nextSteps`** (*how to raise the score*).

---

## 2. Official Agent Habits Self-Evaluation

Completed in accordance with the [Agent Habits Self-Evaluation Template](https://github.com/agent-habits/agent-habits.github.io/blob/main/tools/self-assessment.md):

* **Project name:** `Agentic Scorecard` (`agentic-scorecard`)
* **Domain:** Agentic Coding Governance, Repository Quality Scoring & Human-Above-the-Loop Telemetry
* **Link to repository:** <https://github.com/agent-habits/agentic-scorecard>
* **Primary use of agents:** Evaluating repository quality across `Disciplines → Domains → Categories → Criteria`, diagnosing score detractors, proposing/executing atomic next-step improvements, and gating PRs against quality regressions.

| Habit | Self-Evaluation Reflection |
|:--- |:--- |
| **1. Clearly Bounded Role** | Evaluator agents are scoped to specific Hierarchy Chairs with explicit `expertise`, `docsToFollow`, and `considerations`. The scoring engine itself is strictly read-only with respect to target source code, emitting only structured reports and exit codes. |
| **2. Embedded in Workflows** | Invoked via standard npm src/scripts (`npm run score:self`, `npm test`, `npm run validate:drift`) and GitHub Actions CI workflows on every branch push and pull request. |
| **3. Explicit Constraints** | Enforced via JSON Schema validation (`rubrics/schema/`), Gatekeeper minimum thresholds, hard ceilings when automated tests or evidence are missing, and zero external runtime dependencies. |
| **4. Defers When Impact Is High** | Trend analysis (`src/node/core/trend-analyzer.mjs`) compares every evaluation against `docs/reports/self-score.history.json`. Any discipline regression beyond tolerance or gatekeeper failure halts automated approval and escalates to the human maintainer. |
| **5. System-Level Optimization** | Rolls up atomic criteria across 7 distinct disciplines so code quality, reliability, UX, financial efficiency, and customer success are balanced holistically. |
| **6. Progress Through Structure** | All rubrics follow strict JSON schemas with 1–10 slot definitions, examples, and deterministic weighted rollup math. |
| **7. Visible Accountability** | Every score in `docs/SCORING_REGISTER.md` and `docs/reports/self-score.report.json` lists concrete evidence citations, detractors, and prioritized next steps. |
