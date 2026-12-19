# Custom Rubric & Component Extension (`examples/custom-rubric-extension`)

This extension file demonstrates **both** user extension patterns supported by `agentic-scorecard`:

1. **Attaching a custom Criterion** (`eng.solid.srp.custom-component-boundary`) directly into an existing built-in Category (`eng.solid.srp-and-ocp`) using `parentCategoryId`.
2. **Defining a brand-new custom Discipline** (`custom-compliance`) with its own Domain, Category, and Criterion.

---

# Discipline: `custom-compliance` — Organization Compliance & Release Attestation

- **weight**: 1.1
- **scope**: user-extension
- **tiers**: standard, comprehensive
- **persona.role**: Organization Compliance Lead
- **persona.personality**: Ensures internal team compliance checks integrate cleanly alongside standard rubrics.
- **persona.expertise**: Release Checklists | Internal Policy Compliance
- **docsToFollow**: examples/custom-rubric-extension/README.md | repo-score.config.json
- **bestPractices**: Attach organization-specific checks via declarative Markdown instead of forking the framework.
- **considerations**: Evaluated alongside core disciplines once loaded via `--extensions` or `customRubricPaths`.
- **evaluationMethods**: Custom compliance config and webhook/script probe verification

## Domain: `compliance.release-controls` — Custom Release Controls

- **weight**: 1.0
- **tiers**: standard, comprehensive
- **persona.role**: Release Control Auditor
- **persona.expertise**: Sign-Off Checklists | Custom Component Policies
- **docsToFollow**: examples/custom-rubric-extension/repo-score.config.json
- **bestPractices**: Register `customComponents` and custom probe hooks cleanly per module.
- **considerations**: Custom extensions inherit full 4-level rollup and adversarial auditing.
- **evaluationMethods**: Check custom component manifests and optional custom probe hooks

### Category: `compliance.release.checklists` — Team Sign-Off & Change Control

- **weight**: 1.0
- **tiers**: standard, comprehensive
- **persona.role**: Change Control Judge
- **persona.expertise**: Change Attestations | Component Ownership
- **docsToFollow**: examples/custom-rubric-extension/repo-score.config.json
- **bestPractices**: Require explicit component owners for custom extensions.
- **considerations**: Demonstrates standalone custom discipline compilation.
- **evaluationMethods**: Verify component owner mappings

#### Criterion: `compliance.release.custom-signoff` — Custom Team Release Sign-Off Policy

- **weight**: 1.0
- **tiers**: standard, comprehensive
- **isGatekeeper**: false
- **minRequiredScore**: 5.0
- **evidenceSource**: internal-repo
- **probeId**: probe:custom.compliance-signoff
- **component**: custom-compliance-module
- **tierEvaluation.lite**: Omitted in lite tier.
- **tierEvaluation.standard**: Verifies custom component registration and basic release sign-off doc.
- **tierEvaluation.comprehensive**: Executes custom team sign-off probe hook and audits sign-off records.
- **persona.role**: Custom Compliance Reviewer
- **persona.expertise**: Team Sign-Off Controls | Custom Probe Hooks
- **docsToFollow**: examples/custom-rubric-extension/README.md
- **bestPractices**: Wire a custom probe hook for `compliance.release.custom-signoff`.
- **considerations**: Without a registered custom probe hook, falls back to an honest 5.0 MSP baseline.
- **evaluationMethods**: Run custom team compliance hook or inspect config manifest.
- **slot.msp**: Team release policy is documented alongside component ownership.
- **slot.benchmark**: Custom rubric config and component owner mappings pass validation.
- **slot.aaa**: Custom team release policy verified automatically on every PR via custom probe hook.
- **example.low**: Ad-hoc team releases with no documented component owners.
- **example.high**: `custom-rubric.md` + `repo-score.config.json` + registered Python/JS probe hook.

---

#### Criterion: `eng.solid.srp.custom-component-boundary` — Custom Domain Component Boundary Contract

- **parentCategoryId**: eng.solid.srp-and-ocp
- **weight**: 0.8
- **tiers**: comprehensive
- **isGatekeeper**: false
- **minRequiredScore**: 5.0
- **evidenceSource**: internal-repo
- **probeId**: probe:custom.component-boundary
- **component**: custom-payments-worker
- **tierEvaluation.lite**: Omitted in lite tier.
- **tierEvaluation.standard**: Omitted in standard tier.
- **tierEvaluation.comprehensive**: Attached directly inside built-in `eng.solid.srp-and-ocp` via `parentCategoryId` to enforce team-specific component boundaries.
- **persona.role**: Team Component Boundary Reviewer
- **persona.expertise**: Custom Component Boundaries | Attached Criterion Extension
- **docsToFollow**: examples/custom-rubric-extension/repo-score.config.json
- **bestPractices**: Register team `customComponents` and isolate critical modules into dedicated folders.
- **considerations**: Demonstrates attaching a criterion directly into a built-in category via `parentCategoryId`.
- **evaluationMethods**: Check `customComponents` boundary rules via user probe hook.
- **slot.msp**: Team component is mapped to an explicit directory and owner role.
- **slot.benchmark**: Scoped boundary lines and component contract docs are verified locally.
- **slot.aaa**: Automated team boundary probe hook enforces strict domain isolation in CI.
- **example.low**: Critical custom component mixed directly into unrelated core handlers.
- **example.high**: Dedicated component directory registered in `customComponents` with custom probe hook.
