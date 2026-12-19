# Single-Source Markdown Rubric Format Specification (`RUBRIC_FORMAT_SPEC.md`)

> **Governing ADR:**
> **Rule:** Define every Discipline ($L_1$), Domain ($L_2$), Category ($L_3$), and Criterion ($L_4$) **once** inside the compact hierarchical tree under `rubrics/disciplines/<discipline-id>/` indexed by `rubrics/registry.json` and `rubrics/tiers/*.manifest.json`, with optional user extension Markdown files. Never duplicate giant monolithic preset JSON blobs; run `python -m agentic_scorecard --compile-rubrics` or `npm run build:rubrics` to refresh manifests and verify parity.

---

## 1. Heading Grammar (4-Level Hierarchy)

Each source file declares headings at exact levels:

```markdown
# Discipline: `<discipline-id>` — <Discipline Title>
## Domain: `<domain-id>` — <Domain Title>
### Category: `<category-id>` — <Category Title>
#### Criterion: `<criterion-id>` — <Criterion Title>
```

* **Globally Unique IDs**: Every Discipline, Domain, Category, and Criterion ID must be globally unique across all loaded Markdown files.
* **User Extension Attachment Directives**: To attach a custom Domain, Category, or Criterion *into an existing built-in parent* from an external extension Markdown file, declare `- **parentDisciplineId**: <id>` on `## Domain:`, `- **parentDomainId**: <id>` on `### Category:`, or `- **parentCategoryId**: <id>` on `#### Criterion:`.

---

## 2. Bullet Metadata Syntax (`- **key**: value`)

Directly underneath each heading, list metadata bullets using `- **key**: value`:

* **List fields** separate items with ` | `:
  * `persona.expertise`, `docsToFollow`, `bestPractices`, `considerations`, `evaluationMethods`, `externalConnector.ingestionModes`, `industryStandards`, `improvementPlaybook`, `actionItemTemplates`, `tags`
* **Action-Oriented Guidance Fields** (supported on Discipline, Domain, Category, or Criterion):
  * `industryStandards`: Best-in-class named industry standards (pipe-separated, e.g., `OWASP ASVS L2 | NIST SSDF | SLSA L2`).
  * `improvementPlaybook`: Step-by-step concrete remediation & maturity elevation instructions (pipe-separated).
  * `actionItemTemplates`: Copy-pasteable task/ticket templates for upgrading a repository from benchmark to AAA.
  * `agentInstructions`: Direct behavioral instruction for coding/governance agents reviewing or fixing this area.
* **Tier membership** (`tiers`): Comma-separated subset of `lite, standard, comprehensive`.
  * `lite`: Fast `$0` anchor/gatekeeper evaluation (1 primary criterion per core discipline).
  * `standard`: Balanced multi-domain evaluation covering core and secondary domains.
  * `comprehensive`: Exhaustive multi-criterion evaluation plus adversarial meta-scoring.
* **Per-Tier Evaluation Directives** (required on `#### Criterion:`):
  * `tierEvaluation.lite`: How the criterion (or its discipline anchor) is evaluated or deferred in `lite` tier.
  * `tierEvaluation.standard`: Concrete deterministic / hybrid evaluation rules for `standard` tier.
  * `tierEvaluation.comprehensive`: Exhaustive verification, fuzzing, adversarial cross-examination, or live operational expectations in `comprehensive` tier.
* **Criterion Calibration Slots**:
  * `slot.msp` (score 5), `slot.benchmark` (score 7), `slot.aaa` (score 10), `example.low`, `example.high` — expanded automatically into all 10 calibrated slots (`1..10`) by both `src/python/agentic_scorecard/rubric_compiler.py` and `src/node/core/rubric-compiler.mjs`.

---

## 3. Plan-Lock & Drift Auditing

* Lock a deterministic plan before scoring: `python -m agentic_scorecard --lock-plan --profile comprehensive`
* Writes `docs/reports/evaluation-plan.lock.json` and `docs/EVALUATION_PLAN_LOCK.md` containing source `.md` SHA-256 hashes, compiled `rubricFingerprint`, active tier evaluation rules, excluded criteria IDs, and custom extensions/components.
* Verify zero drift: `python -m agentic_scorecard --audit-plan docs/reports/evaluation-plan.lock.json`

---

## 4. Extensible User & Component Hooks

1. **Custom Markdown Extensions**: Pass `--extensions path/to/custom.md` or set `"customRubricPaths": ["..."]` in `repo-score.config.json`, or place `.md` files inside `<repo>/.repo-scoring/rubrics/*.md`. Start quickly via `--scaffold-rubric <discipline-id>` or copying `rubrics/templates/CUSTOM_DISCIPLINE_STUB.md`.
2. **Local Rubric Overrides**: Set `"rubricOverrides": { "weights": {...}, "minRequiredScores": {...}, "gatekeepers": {...}, "disabledCriteria": [...] }` in `repo-score.config.json` or `.repo-scoring/config.json`.
3. **Custom Probe Hooks, Tools & Tests**: Declare safe read-only checks under `"customProbeHooks"` (`file-exists`, `glob-count`, `regex-match`) and optional CLI tools/test commands under `"customTools"` / `"customTests"` (executed when `--run-custom-hooks` is passed), or pass Python `custom_hooks={"<criterionId>": fn}` / JS `customHooks`. Unhooked custom criteria receive an honest `5.0` MSP baseline with explicit action steps.
