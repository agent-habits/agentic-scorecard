# Framework Architecture & 4-Level Hierarchy Specification

> **Status:** Authoritative Specification (`v1.0.0`)
> **Repository:** `agent-habits/agentic-scorecard` (`@agent-habits/agentic-scorecard`)
> **Design Foundation:** 4-Level Hierarchical Taxonomy & Agent Persona Inheritance

---

## 1. The 4-Level Scoring Taxonomy

To evaluate any repository, software product, documentation suite, or operational system with both executive clarity and surgical precision, `agentic-scorecard` enforces a strict **4-Level Hierarchy**:

```mermaid
flowchart TD
    Repo["Repository / System Master Score (1.00 - 10.00 / 100% + Tier)"]
    Repo --> D1["Level 1: Discipline<br/>(e.g., Engineering Design, Quality, Reliability, UX, Product, Financial, Customer Success)"]
    D1 --> Dom1["Level 2: Domain<br/>(e.g., SOLID Principles, Accessibility, Observability, Cost Efficiency)"]
    Dom1 --> Cat1["Level 3: Category<br/>(e.g., Single Responsibility & Modularity, Keyboard & Screen Reader Parity)"]
    Cat1 --> Crit1["Level 4: Criterion (Atomic Unit)<br/>(1-10 Calibrated Slot Rubric + Empirical Probes + Detractors + Next Steps)"]
```

### Level Definitions

| Level | Name | Role in Hierarchy | Example (Software Engineering) | Example (UX & Product) |
|:---: |:--- |:--- |:--- |:--- |
| **L1** | **Discipline** | Macro organizational pillar representing a major school of governance. | `engineering-design` (Engineering Design & Architecture) | `user-experience` (User Experience & Human Factors) |
| **L2** | **Domain** | Specialized body of knowledge and standards within a Discipline. | `solid-principles` (SOLID Principles & Modularity) | `accessibility` (Accessibility & Inclusive Design) |
| **L3** | **Category** | Cohesive functional cluster of evaluation targets within a Domain. | `single-responsibility` (SRP & File Cohesion) | `keyboard-and-focus` (Keyboard Navigation & Focus Discipline) |
| **L4** | **Criterion** | **The smallest atomic unit in the hierarchy.** Contains the `1–10` slot rubric, evidence probes, score, detractors, and next steps. | `file-cohesion-and-size-bounds` (File Line Bounds & Single Actor Responsibility) | `modal-escape-and-aria-contracts` (Dialog Escape Handling & ARIA Semantics) |

---

## 2. Node Anatomy: Persona, Expertise & Governance Metadata

Every node across all four levels (`Discipline`, `Domain`, `Category`, `Criterion`) carries structured agent context. Child nodes inherit and specialize the context of their parent node:

1. **Identity & Taxonomy (`id`, `title`, `level`, `parentId`, `weight`)**:
   * Kebab-case stable identifier (`eng.solid.srp.file-bounds`) and relative weight (`default: 1.0`).
2. **Agent Persona (`persona`)**:
   * **Chair Title**: e.g., *"Principal Software Architect & SOLID Custodian"* or *"WCAG Accessibility & Inclusive Design Director"*.
   * **Personality & Tone**: Unsparing, adversarial against inflation, constructive, evidence-driven.
   * **Expertise & Mental Models**: Specific frameworks the agent applies when judging (e.g., Robert C. Martin's SRP/OCP, WCAG 2.2 AA, Google SRE Golden Signals).
3. **Authoritative Docs & References (`docsToFollow`, `bestPractices`)**:
   * Links to internal repo ADRs, style guides, and industry specifications the agent must consult before grading.
4. **Considerations & Anti-Patterns (`considerations`, `antiPatterns`)**:
   * Nuances to weigh (e.g., project stage, static vs. distributed runtime) and common traps that must be penalized (e.g., "cosmetic compliance without behavioral tests").
5. **Evaluation Methodology (`evaluationMethods`)**:
   * How the criterion is judged:
     * `deterministic-probe`: Automated script/AST/CLI metric check (e.g., line counts, test pass rate, bundle size, schema lint).
     * `agentic-rubric-judge`: Structured LLM/agent evaluation anchored against the 1–10 slot table with mandatory file/line citations.
     * `hybrid`: Deterministic metric establishes a hard ceiling or baseline, and the agent evaluates qualitative depth within that range.

---

## 3. Atomic Criterion Rubric Specification (The 1–10 Scale)

Each **Criterion (Level 4)** defines an explicit **1-to-10 Rubric Table**. Every integer slot from `1` to `10` (or structured anchor bands `1`, `2`, `3`, `4`, `5`, `6`, `7`, `8`, `9`, `10`) MUST specify:

* **`score`**: Integer `1` through `10`.
* **`label`**: Canonical anchor title.
* **`expectation`**: Clear, observable explanation of what is expected at this slot.
* **`examples`**: Concrete positive/negative examples and code/artifact structures.
* **`evidenceRequired`**: Measurable proof required to claim this score.

### Canonical 1–10 Calibration Anchors (Anti-Inflation Standard)

To prevent agents from defaulting to flattering `9/10` or `10/10` scores, all rubrics in `agentic-scorecard` share a universal calibration scale:

| Slot | Anchor Label | Universal Calibration Meaning |
|:---: |:--- |:--- |
| **1** | **Broken / Hostile** | Crashes, corrupts state, violates security/safety boundaries, or completely absent when mandatory. |
| **2** | **Barebones Concept** | Rudimentary stub or placeholder; frequent failures; no validation or structure. |
| **3** | **Early Rough Draft** | Works on a single happy path via copy-paste or monolithic hacks; high technical debt; zero tests. |
| **4** | **Serviceable Prototype** | Functional mechanics operate, but flat, fragile, or inconsistent; lacks automated guardrails. |
| **5** | **Minimum Shippable Product (MSP)** | **Baseline Production Standard.** Clean, functional, zero known bugs, basic test coverage, meets core spec without ceremony or advanced polish. |
| **6** | **Competent Commercial Standard** | Deliberate structure, consistent patterns, good error handling, clear documentation, and solid test coverage. |
| **7** | **High-Quality Benchmark** | Exemplary modularity, proactive edge-case resilience, automated drift/invariant checks, and frictionless ergonomics. |
| **8** | **Polished Standout** | Deep systemic synergy, self-healing or auto-validating pipelines, rich observability, zero friction. |
| **9** | **Masterwork** | Industry-leading craftsmanship; architectural elegance where every constraint is enforced by design. |
| **10** | **AAA / Reference Standard** | **Canonical Reference Implementation.** Battle-tested, mathematically/empirically verified, zero debt, worthy of teaching as an industry exemplar. |

---

## 4. Grading Output Contract: Score, Detractors & Next Steps

When a Criterion is graded (by an automated probe, an AI agent, or a hybrid runner), the resulting **Criterion Assessment** MUST produce:

1. **`score` (`1.00–10.00`)**: The calibrated score (and `rawScore` + `capApplied` if capped by a rule).
2. **`evidence` (`string[]`)**: Direct file links (`file:///...#L10-L25`), test outputs, or metric measurements proving the score.
3. **`detractors` (`Detractor[]` — *"What is bringing the score down"*)**:
   * Specific defects, missing validations, architectural smells, or friction points preventing a higher score.
   * Includes severity (`critical`, `major`, `minor`) and exact file/component location.
4. **`nextSteps` (`NextStep[]` — *"Actionable steps to raise the score"*)**:
   * Concrete, atomic engineering tasks explaining exactly what is needed to move from the current score $S$ to $S+1$ or target score $T$ (e.g., *"To move from 6.0 to 8.0: extract `GameLoop` input handling into `InputManager` (< 300 lines) and add unit tests in `tests/unit/`"*).

---

## 5. Mathematical Rollup & Governance Gates

### 5.1 Bottom-Up Weighted Rollup Formulas

Scores roll up deterministically from **Criteria → Categories → Domains → Disciplines → Repository Master Score**:

1. **Category Score ($L_3$)**:
   $$\text{Score}(\text{Cat}_c) = \frac{\sum_{i \in \text{Criteria}(c)} w_i \cdot \text{Score}(\text{Crit}_i)}{\sum_{i \in \text{Criteria}(c)} w_i} \in [1.00, 10.00]$$

2. **Domain Score ($L_2$)**:
   $$\text{Score}(\text{Dom}_d) = \frac{\sum_{c \in \text{Categories}(d)} w_c \cdot \text{Score}(\text{Cat}_c)}{\sum_{c \in \text{Categories}(d)} w_c} \in [1.00, 10.00]$$

3. **Discipline Score ($L_1$)**:
   $$\text{Score}(\text{Disc}_k) = \frac{\sum_{d \in \text{Domains}(k)} w_d \cdot \text{Score}(\text{Dom}_d)}{\sum_{d \in \text{Domains}(k)} w_d} \in [1.00, 10.00]$$

4. **Raw Repository Score ($L_0$)**:
   $$\text{RawRepoScore} = \frac{\sum_{k \in \text{Disciplines}} w_k \cdot \text{Score}(\text{Disc}_k)}{\sum_{k \in \text{Disciplines}} w_k} \in [1.00, 10.00]$$

5. **Final Repository Score & Normalized Percentage**:
   $$\text{FinalRepoScore} = \max\left(1.00, \text{RawRepoScore} - \sum \text{ActivePenalties}\right)$$
   $$\text{NormalizedPercentage} = \left(\frac{\text{FinalRepoScore}}{10.00}\right) \times 100\%$$

### 5.2 Gatekeepers, Ceilings & Deduction Penalties

To prevent high scores in cosmetic categories from masking critical failures in reliability or security:

* **Gatekeeper Criteria (`isGatekeeper: true`, `minRequiredScore`)**: If a gatekeeper criterion falls below `minRequiredScore` (e.g., build/tests failing, security credential leak, static purity violation), the entire Category/Domain is flagged `GATE_FAILED` and PR auto-merge is blocked.
* **Hard Ceilings (`maxCeiling`)**: Certain conditions cap a criterion or category (e.g., *"If zero automated tests exist for a module, Criterion score is capped at 4.0/10"*).
* **Global Deduction Penalties**: Explicit point deductions applied at the Domain or Repository level for critical infractions.

### 5.3 Universal Quality Tiers & Release Gates

| Final Score (`/10`) | Normalized (`%`) | Tier | Governance Gate Status | Human-Above-the-Loop Action |
|:---: |:---: |:---: |:--- |:--- |
| **9.00 – 10.00** | **90.0% – 100.0%** | **S-Tier (Exemplar)** | `PASS (Auto-Merge Eligible)` | Reference standard; zero intervention needed. |
| **8.00 – 8.99** | **80.0% – 89.9%** | **A-Tier (Production Grade)** | `PASS (Auto-Merge Eligible)` | High velocity autonomous delivery; review trends weekly. |
| **7.00 – 7.99** | **70.0% – 79.9%** | **B-Tier (Release Candidate)** | `PASS WITH ADVISORY` | Acceptable for active feature branches; schedule next-step directives. |
| **5.50 – 6.99** | **55.0% – 69.9%** | **C-Tier (MSP / Technical Debt)** | `HOLD (Requires Remediation Plan)` | Agent must execute top Next-Step directives before merge. |
| **< 5.50** | **< 55.0%** | **D/F-Tier (Deficient / Broken)** | `BLOCKED (Escalated to Human)` | Immediate halt on feature work; mandatory quality overhaul. |

---

## 6. Lightweight vs. Enterprise Adoption Profiles

Because a weekend prototype or small CLI utility does not need the same ceremony as a full production platform, `agentic-scorecard` supports **Adoption Profiles** out of the box:

| Profile | Target Project Size | Active Hierarchy Scope | Execution Speed & Cost |
|:--- |:--- |:--- |:--- |
| **`lite` (Lightweight)** | Small projects, scripts, prototypes, cheap/fast CI gates | 3 Core Disciplines (`Engineering`, `Quality`, `UX/DX`), ~6–10 Core Criteria, 100% deterministic + fast checks | `< 2 seconds`, `$0` token cost (pure static/AST probes + compact markdown report) |
| **`standard` (Balanced)** | Active web apps, games, libraries (web apps, games, libraries) | 4–6 Disciplines, 10–15 Domains, ~24–36 Criteria (hybrid deterministic probes + agent rubric assessments) | `< 10 seconds` local probes + targeted agent PR delta grading |
| **`comprehensive` (Enterprise / Full Product)** | Full multi-discipline products (multi-subsystem platforms, SaaS platforms) | All 7+ Disciplines (`Engineering Design`, `Quality`, `Reliability`, `UX`, `Product`, `Financial`, `Customer Success`) | Full panel evaluation, historical trend ledger, and interactive dashboard |

---

## 7. Hierarchical Multi-Level Component Scoring

Large monorepos and multi-surface repositories (such as `agentic-scorecard` itself: Python engine, Node companion, Governance Console portal, rubrics, and docs) can define arbitrary-depth component trees where every node participates in configuration, policy inheritance, scoring, findings attribution, and rollup reporting.

### 7.1 Composable Tree Declaration & Longest-Prefix Ownership

* **Root Configuration**: Declare nested `components:` trees inside root `scorecard.yaml` or `agentic-scorecard.config.json`.
* **Co-Located Overrides**: Optionally place `<dir>/scorecard.yaml` inside any sub-directory; co-located declarations merge on top of the root tree with validation against cycles, duplicate IDs, dangling parents, invalid weights, and paths escaping the repository root.
* **Merge Precedence**: `auto-discovered -> architecture-doc -> root-config -> colocated-yaml`.
* **Zero Double-Counting**: Every repository file maps to exactly one component node via longest-prefix directory ownership (`resolve_file_owner`).

### 7.2 N-Layer Config & Policy Cascade

Effective settings resolve deterministically from global defaults down to the leaf component:

`default -> preset -> org -> group -> repo-file -> repo-app -> ancestor(s) (file+app) -> component (file+app)`

Every knob exposes provenance (`--config explain --component <id>`), supports 1-click reset to parent in the Governance Console, and accepts human-approved AI Copilot Policy Diff Cards (`scope: "component"`).

### 7.3 Bottom-Up Weighted Composite Rollup & Dip Isolation

* **Sibling Weighting**: Sibling components default to equal weight (`1.0`) with explicit per-component `weight` overrides.
* **Dip Isolation**: Components marked `maturity: "experimental"` or `allowScoreDip: true` (or `rollupMode: "isolated"`) are reported independently (`DIP_TOLERATED`) without dragging down production parent rollups.
* **Transparent Composite Blend**: The repository score blends **30% Repo-Wide Governance + 70% Component Tree Rollup** by default (configurable via `rollupWeights`), displaying both numbers side-by-side alongside historical SQLite `component_scores` snapshots and per-component coding-agent briefs (`--export-agent-report --component <id>`).
