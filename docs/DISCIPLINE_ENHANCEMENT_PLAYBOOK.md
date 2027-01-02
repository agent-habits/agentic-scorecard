# Discipline Research, Scanning & Enhancement Playbook

> **Status:** Authoritative Methodology & Backlog Guide (`v1.2.0`)
> **Architecture:** Dual-Track Evidence (`internal-repo` vs. `external-operational`) & Discipline Lifecycle

---

## 1. Purpose: How We Research, Scan & Enhance Disciplines Over Time

A scoring framework is only as insightful as the domain expertise encoded inside its disciplines. This playbook defines the repeatable 5-stage process for researching a new or existing discipline, splitting its evidence into **Internal Repository Evidence** vs. **External Operational Evidence**, and graduating it into an automated, adversarially calibrated rubric pack.

```mermaid
flowchart LR
    S1["Stage 1: Research & Exemplar Scan<br/>(Survey standards + pioneer repos)"]
    S2["Stage 2: 4-Level Decomposition & Track Split<br/>(Tag every Criterion: internal-repo vs external-operational)"]
    S3["Stage 3: 1-10 Slot Calibration<br/>(Anchor 1=Broken, 5=MSP, 10=Reference)"]
    S4["Stage 4: Probe & Adapter Build<br/>(Repo probes + External API/Human ingest)"]
    S5["Stage 5: Adversarial Red-Team & Dogfood<br/>(Cross-examine scores against inflation)"]

    S1 --> S2 --> S3 --> S4 --> S5
```

---

## 2. Case Study & Flagship Blueprint: AI & Agentic Development Governance (`ai-agent-development`)

**`agentic-scorecard` itself serves as the `10/10` reference model** for the `ai-agent-development` discipline.

### How `ai-agent-development` Splits Internal vs. External Operational Criteria

Notice how the **Discipline (`ai-agent-development`)** and **Domains** unify both tracks, while each atomic **Criterion ($L_4$)** is strictly one or the other:

| Hierarchy Node | Level | Evidence Source Track | What It Evaluates & How Evidence Is Collected |
|:--- |:---: |:---: |:--- |
| **`ai-agent-development`** | L1 Discipline | *Split / Connected* | Overall effectiveness of how engineers manage, constrain, observe, and govern AI coding agents. |
| **`ai.agent-management-and-governance`** | L2 Domain | *Split / Connected* | Agent instructions, skills, bounded roles, human-led prompt traceability, and review rituals. |
| **`ai.gov.agent-instructions-and-skills`** | **L4 Criterion** | **`internal-repo`** | **Repo-Evidenced**: Presence and depth of root `AGENTS.md`, `.agents/skills/*/SKILL.md`, `.agents/rules/*.md`, and explicit Habit 1–7 constraints in the repository. |
| **`ai.gov.human-led-prompt-traceability`** | **L4 Criterion** | **`internal-repo`** | **Repo-Evidenced**: Verbatim prompt recording (`docs/HUMAN_PROMPT_LEDGER.md`), ADR decision links (`docs/adr/`), and PM hierarchy (`INIT → EPIC → STORY → TASK`). |
| **`ai.ops.external-agent-telemetry-and-review-ops`** | **L4 Criterion** | **`external-operational`** | **Externally-Evidenced**: Fetched from external agent orchestration logs, token/cost dashboards, PR review telemetry, or ingested from human operational reports (`--external-data`). |

---

## 3. Dual-Track Evidence Architecture across All Disciplines

Every Discipline in `agentic-scorecard` can have both **Internal Repo Criteria** (always runnable locally and in PR gates) and **External Operational Criteria** (runnable when connected to external APIs or human-supplied operational reports, and emitted in a logically separated report connected by the same Discipline/Domain/Category IDs):

| Discipline ($L_1$) | Internal Repository Evidence (`internal-repo`) | External Operational Evidence (`external-operational`) |
|:--- |:--- |:--- |
| **`engineering-design`** | SRP file size bounds, modular imports, JSON schemas, zero runtime dep bloat in `package.json`. | Architecture review board sign-offs, cross-repo dependency graph service telemetry. |
| **`quality`** | Unit/integration test files in `tests/`, local test runner pass rate, `validate-drift.mjs`. | Cloud CI/CD historical flake rate, external QA test management system (TestRail/Xray), coverage trend service. |
| **`reliability`** | Read-only probe safety, `.gitignore` secret hygiene, error boundaries, snapshot rollback code. | Production uptime SLA (`99.95%`), PagerDuty/Incident MTTR, Datadog/Sentry live error rates. |
| **`user-experience`** | Semantic ARIA attributes in HTML templates, CSS design tokens, CLI `--help` flags. | Live user session analytics, external WCAG audit reports, developer NPS survey explanations. |
| **`product`** | `VISION_AND_ORIGIN.md`, `HUMAN_PROMPT_LEDGER.md`, `PROJECT_MANAGEMENT.md`, `BACKLOG.md`, ADRs. | External ticket system (Jira/Linear/GitHub Issues API) sprint velocity and cycle-time telemetry. |
| **`financial`** | `lite`/`standard`/`comprehensive` presets, compact `< 150 KB` repo artifact sizes. | Cloud provider billing APIs (AWS/GCP), actual monthly LLM token spend invoices, CI minute usage. |
| **`customer-success`** | `README.md` quickstart, `examples/` starter kits, `CONTRIBUTING.md`, `.github/ISSUE_TEMPLATE/`. | External support ticket resolution SLA (Zendesk/GitHub Discussions), community adoption metrics. |
| **`ai-agent-development`** | `AGENTS.md`, `.agents/skills/*/SKILL.md`, `.agents/rules/*.md`, prompt ledger, self-scoring gates. | Agent session trace logs, autonomous PR merge-to-revert ratio, human intervention frequency reports. |

---

## 4. Stage 0 — Syllabus-to-Rubric Extraction Pipeline

When introducing or deepening a discipline from academic or professional curricula, map syllabus structure directly into the 4-level hierarchy without blurring orthogonal axes:

| Curriculum Artifact | Framework Level | Authoring Artifact |
|:--- |:---: |:--- |
| University Degree / Department | **L1 Discipline** | `rubrics/disciplines/<id>/discipline.md` |
| Core Course Sequence / Concentration | **L2 Domain** | `domains/<domain-id>/domain.md` |
| Syllabus Unit / Module | **L3 Category** | `categories[]` inside `domain.md` |
| Learning Outcome / Grading Rubric | **L4 Criterion** | `domains/<domain-id>/criteria/<id>.md` |

### Open-Syllabus Reference Registry

| Field | Authoritative Open Curricula & Standards |
|:--- |:--- |
| CS & Systems | MIT OCW (6.006/6.046, 6.1810 OS, 6.824 Distributed Systems), CMU 15-445, Stanford CS143/CS144, ACM/IEEE CS2023 |
| ML & AI | Stanford CS229/CS224N/CS231N, Sutton & Barto RL, NIST AI RMF, alignment & evaluation harnesses |
| Math & Physics | MIT OCW 18.06/18.05/6.042, Lean/Coq/TLA+ formal specs, MIT 8.01–8.04 & computational physics |
| Design & Rhetoric | Bauhaus/Swiss Grid, RISD foundations, Diataxis technical writing, Harvard/Yale Open Courses *Theory of Literature* |
| Legal, Medicine & Philosophy | ABA/IRAC methodology, SPDX/GDPR, AAMC/Stanford Biomedical Informatics (HL7/FHIR, HIPAA/PHI), MIT 24.00 / Oxford PPE / SEP |

### Extraction Checklist

- Tag each criterion with an honest `assessmentMode` (`deterministic-no-llm`, `static-plus-llm`, `hybrid-static-operational`, or `operational-only`).
- Document every threshold or "magic number" inside `parameters` with `default`, `unit`, `[min, max, step]`, and plain-English `rationale`.
- Author complete Markdown narrative (`summary`, `whatItMeans`, `whyItMatters`, `justification`, `>= 2` `perspectives`, `>= 2` annotated `references` with `whyRead` & `agentResearchHint`) and a constructive 1–10 `rankGuide`.
- Attach mandatory non-advisory `disclaimer` notices on regulated domains (medicine, law).

### Discipline Maturity Graduation (`stub -> beta -> mature`)

| `maturityStatus` | Minimum Structure | Default Activation | Required Metadata |
|:--- |:--- |:--- |:--- |
| **`stub`** | 1+ domain, 1+ criterion | **Opt-in only** (never auto-detected or in core tiers) | `curriculumSources`, `enhancementUrl`, mandatory `disclaimer` if regulated |
| **`beta`** | 2+ domains, 2+ criteria per domain | Extended opt-in / archetype-scoped | Full narrative, `curriculumSources`, `parameters`, `1–10` enablement guides |
| **`mature`** | 2+ domains, full probes & operational split | Core or mature extended | Full narrative, verified probes, adversarial calibration, zero lint violations |

---

## 5. Active Discipline Enhancement Roadmap (Backlog Wave 1 – Wave 3)

Tracked across the public release roadmap (`src/node/core/evidence-track-engine.mjs`, `docs/templates/operational/`, and `src/python/agentic_scorecard/ops_connectors.py`):

* **Wave 1 (Delivered)**: Formalize the Discipline Research & Enhancement Playbook and implement the **`ai-agent-development`** discipline with both `internal-repo` and `external-operational` criteria.
* **Wave 2 (Delivered)**: Enforce the `evidenceSource` (`internal-repo` vs. `external-operational`) schema invariant across all criteria and build the Dual-Track Split Report & External Operational Ingestion Engine (`src/node/core/evidence-track-engine.mjs`).
* **Wave 3 (Planned Expansion)**: Deep-scan and expand external operational connectors (GitHub Issues/PR Telemetry Adapter, Cloud CI Test History Adapter, FinOps Token/Cost Report Ingester, and Human Operational Narrative Parser).
