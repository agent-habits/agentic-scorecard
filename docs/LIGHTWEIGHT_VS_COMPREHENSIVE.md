# Orthogonal Depth Profiles (`lite` / `standard` / `comprehensive`) & Modular Discipline Selection

> **Status:** Authoritative Guide (`v1.1.0`)
> **Repository:** `agent-habits/agentic-scorecard`
> **Design Principle:** Orthogonal Depth Profiles vs. Modular Discipline/Domain Selection

---

## 1. Two Orthogonal Axes: Scope (Which Disciplines) vs. Depth (`lite` / `standard` / `comprehensive`)

A foundational design principle of `agentic-scorecard` is that **Evaluation Depth** and **Discipline/Domain Selection** are orthogonal:

1. **Scope (`--disciplines` / `--domains`) — *What* You Evaluate**:
   * Users can scale the number of active Disciplines from `1` to `12+` (or `16+` cataloged in [`docs/DISCIPLINE_AND_DOMAIN_CATALOG.md`](DISCIPLINE_AND_DOMAIN_CATALOG.md)), picking the exact domains relevant to their project:
     * **Core Software & Business Disciplines**: `engineering-design`, `quality`, `reliability`, `user-experience`, `product`, `financial`, `customer-success`
     * **Extended Creative, Game, Scientific & Academic Disciplines**: `gameplay-mechanics`, `narrative-writing`, `artistic-audiovisual`, `scientific-methodology`, `academic-scholarship`

2. **Depth (`--profile lite | standard | comprehensive`) — *How Deeply* You Evaluate Each Selected Discipline**:
   * **`lite` (Shallow / Fast Depth)**: Evaluates **1 primary Domain, 1 Category, and 1 Anchor Criterion** per selected Discipline using fast deterministic probes (`$0` token cost, `< 150ms`). Ideal for small projects, prototypes, or rapid pre-commit checks across any set of disciplines.
   * **`standard` (Balanced Depth)**: Evaluates **all selected Domains and Categories** with 1 primary Criterion per Category. Ideal for active development and PR checks.
   * **`comprehensive` (Exhaustive Depth + Adversarial Audit)**: Evaluates **all Domains, Categories, and Sub-Criteria** across every selected Discipline, with full **Adversarial Meta-Scoring Cross-Examination** and **SDLC Risk-Weighted Prioritization**.

---

## 2. Depth Profile Matrix

| Dimension | `lite` Depth Profile | `standard` Depth Profile | `comprehensive` Depth Profile |
|:--- |:--- |:--- |:--- |
| **Depth Per Selected Discipline** | 1 Primary Domain → 1 Category → 1 Anchor Criterion | All Selected Domains & Categories → 1 Primary Criterion per Category | All Selected Domains, Categories & Sub-Criteria + Adversarial Audit |
| **Discipline Selection** | Any 1 to $N$ Disciplines | Any 1 to $N$ Disciplines | Any 1 to $N$ Disciplines |
| **Token / Compute Cost** | **$0.00** (`< 150ms` deterministic probes) | **Low** (`< 500ms` probes + targeted rubric checks) | **Configurable** (Full probes + multi-chair & adversarial cross-examination) |

---

## 3. CLI Examples: Mixing Scope and Depth Freely

```bash
# 1. Lightweight depth across just 2 software disciplines (fast microservice check)
node src/node/bin/agentic-scorecard.mjs --target . --profile lite --disciplines engineering-design,quality --no-write

# 2. Lightweight depth across Game Development, Artistic, and Narrative Writing disciplines
node src/node/bin/agentic-scorecard.mjs --target /path/to/your-game-repo --profile lite --disciplines gameplay-mechanics,artistic-audiovisual,narrative-writing --no-write

# 3. Comprehensive depth across Scientific Methodology & Academic Scholarship
node src/node/bin/agentic-scorecard.mjs --target . --profile comprehensive --disciplines scientific-methodology,academic-scholarship --no-write

# 4. Evaluate all 12 executable disciplines (Core 7 + Gameplay, Writing, Artistic, Scientific, Academic)
node src/node/bin/agentic-scorecard.mjs --target . --profile comprehensive --all-disciplines --no-write
```
