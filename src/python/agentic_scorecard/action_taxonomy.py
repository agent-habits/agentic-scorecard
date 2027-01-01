"""Two-level Fix Action Taxonomy (10 parent Fix Areas -> 32 specific Fix Actions).

Uses deterministic finding-type, rule-code, exact criterion-ID, and prefix matching
with zero mid-word substring collisions (e.g. "ci" in "disciplines" or "ast" in "contrast").
"""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

# (area_id, area_title, area_summary)
ACTION_AREAS: List[Tuple[str, str, str]] = [
    ("action:architecture", "Architecture & Reliability",
     "Modularize oversized files, decouple boundaries, stabilize state, and harden fault tolerance."),
    ("action:testing", "Testing & Static Verification",
     "Expand unit, E2E, fuzz/regression suites, and automated static analyzers."),
    ("action:ci-delivery", "CI/CD, PR Gates & Change Hygiene",
     "Configure required CI checks, atomic PR templates for blind replay, and fast CI compute."),
    ("action:ai-guardrails", "AI Governance & Agent Habits",
     "Strengthen agent instructions, bounded roles, deferral gates, traceability, and evals."),
    ("action:contracts", "Contracts, Schemas & Purity",
     "Enforce formal schemas, version/plan-lock sync, and zero-dependency offline purity."),
    ("action:security", "Security, Privacy & Supply Chain",
     "Eliminate secrets, pin dependencies, enforce least privilege, and protect user data."),
    ("action:observability", "Observability & Operational Telemetry",
     "Emit structured diagnostics, track latency/coverage trends, and connect live feeds."),
    ("action:ux-dx", "UX, Accessibility & Developer Ergonomics",
     "Improve WCAG accessibility, responsive UI states, CLI help, and configuration ergonomics."),
    ("action:docs-content", "Documentation, Plans & Craft",
     "Keep ADRs, plans, quickstarts, runnable examples, and prose clear and current."),
    ("action:components-ecosystem", "Components, Packaging & Extensibility",
     "Align component scopes/configs, packaging, and extensibility hooks."),
]

# (sub_id, area_id, sub_title, sub_summary) — 32 specific fix actions
ACTION_SUB_SPACES: List[Tuple[str, str, str, str]] = [
    ("action:architecture/split-oversized-modules", "action:architecture", "Split oversized modules & SRP bounds",
     "Decompose oversized or high-complexity files into focused single-responsibility modules."),
    ("action:architecture/decouple-interfaces-and-cycles", "action:architecture", "Decouple interfaces & break cycles",
     "Invert dependencies, isolate pure core from I/O, and remove circular imports."),
    ("action:architecture/performance-and-state-determinism", "action:architecture", "Tune performance & deterministic state",
     "Meet latency/memory budgets and keep simulation, game, or audio state deterministic."),
    ("action:architecture/resilience-and-recovery", "action:architecture", "Harden resilience, failover & recovery",
     "Add timeouts, graceful degradation, offline sync, backups, and rollback safety."),
    ("action:testing/unit-and-boundary-tests", "action:testing", "Add unit, math & boundary tests",
     "Cover core logic, negative/boundary cases, and scoring/rollup math invariants."),
    ("action:testing/e2e-and-integration-tests", "action:testing", "Expand E2E & integration suites",
     "Verify end-to-end workflows, APIs, and cross-module contracts in automated suites."),
    ("action:testing/fuzz-and-regression-tests", "action:testing", "Add fuzzing & regression checks",
     "Seeded property fuzzing, regression baselines, and tier/behavior differentiation checks."),
    ("action:testing/static-analyzers-and-lint", "action:testing", "Adopt static analyzers & AST lint",
     "Configure linters, type checks, AST complexity gates, and analyzer outcome tracking."),
    ("action:ci-delivery/pr-gates-and-branch-protection", "action:ci-delivery", "Configure PR gates & branch protection",
     "Enforce required CI workflows, branch protection rulesets, and safe release rollouts."),
    ("action:ci-delivery/blind-replay-and-atomic-prs", "action:ci-delivery", "Improve blind-replay & atomic PR clarity",
     "Scope commits atomically and record intent, blast radius, and rollback in PR templates."),
    ("action:ci-delivery/ci-speed-and-finops", "action:ci-delivery", "Optimize CI speed, profiles & artifact cost",
     "Keep CI fast with lightweight profiles, bounded bundles, and cache/asset hygiene."),
    ("action:ai-guardrails/agent-instructions-and-skills", "action:ai-guardrails", "Refine AGENTS.md, skills & dev guardrails",
     "Author substantive AGENTS.md/CLAUDE.md rules, scoped skills, and review guardrails."),
    ("action:ai-guardrails/bounded-roles-and-deferral-gates", "action:ai-guardrails", "Define bounded roles & deferral gates",
     "Bound agent permissions, dry-run defaults, escalation paths, and irreversibility gates."),
    ("action:ai-guardrails/accountability-and-prompt-lineage", "action:ai-guardrails", "Log accountability & prompt lineage",
     "Record human-led traceability, runtime audit logs, and outcome planning evidence."),
    ("action:ai-guardrails/llm-orchestration-and-evals", "action:ai-guardrails", "Calibrate LLM orchestration & evals",
     "Harden token budgets, golden eval harnesses, calibration, and fallback debate execution."),
    ("action:contracts/schemas-and-error-boundaries", "action:contracts", "Enforce schemas & typed error contracts",
     "Define JSON/OpenAPI/data schemas, fail-safe errors, and API versioning/idempotency."),
    ("action:contracts/version-sync-and-plan-locks", "action:contracts", "Sync versions, artifacts & plan locks",
     "Keep package versions, evaluation plan locks, and migration/replication manifests aligned."),
    ("action:contracts/zero-dep-and-offline-purity", "action:contracts", "Preserve zero-dep & offline purity",
     "Remove unnecessary runtime dependencies, external CDNs, and dead-code bloat."),
    ("action:security/secret-hygiene-and-boundaries", "action:security", "Harden secret hygiene & boundaries",
     "Block leaked credentials, enforce secret scanning, and tighten sandbox/input boundaries."),
    ("action:security/dependencies-and-supply-chain", "action:security", "Pin dependencies & supply-chain checks",
     "Pin packages, triage vulnerabilities, and publish SLSA/SBOM/licensing metadata."),
    ("action:security/authz-crypto-and-privacy", "action:security", "Tighten authz, crypto & privacy controls",
     "Enforce least privilege, modern crypto, PII minimization, and bias/data governance."),
    ("action:observability/structured-logs-and-diagnostics", "action:observability", "Add structured logs & diagnostics",
     "Emit actionable error traces, runbooks, alert hygiene, and diagnostic evidence."),
    ("action:observability/latency-coverage-and-trends", "action:observability", "Track latency, coverage & trend metrics",
     "Capture scan/serving latency, SLO error budgets, coverage, and longitudinal trends."),
    ("action:observability/operational-telemetry-feeds", "action:observability", "Connect live operational telemetry feeds",
     "Wire CI stability, issue velocity, runtime decision, and outcome feed adapters."),
    ("action:ux-dx/accessibility-and-keyboard", "action:ux-dx", "Fix accessibility, contrast & keyboard UX",
     "Meet WCAG contrast, ARIA/keyboard semantics, dynamic type, and reduced-motion rules."),
    ("action:ux-dx/responsive-states-and-visuals", "action:ux-dx", "Polish responsive UI states & visuals",
     "Refine dashboards, empty/loading/error states, typography, layout, and audiovisual craft."),
    ("action:ux-dx/cli-and-config-ergonomics", "action:ux-dx", "Improve CLI, help & config ergonomics",
     "Clarify CLI flags, exit codes, cross-platform errors, hotkeys, and config discoverability."),
    ("action:docs-content/architecture-adrs-and-plans", "action:docs-content", "Document ADRs, plans & scope specs",
     "Record proposals, ADRs, roadmap priorities, threats-to-validity, and rigor notes."),
    ("action:docs-content/quickstart-examples-and-docs-site", "action:docs-content", "Update quickstarts, examples & docs links",
     "Keep README, API docs, runnable examples, changelogs, and relative links accurate."),
    ("action:docs-content/copywriting-and-creative-craft", "action:docs-content", "Refine prose, glossary & creative craft",
     "Tighten clarity, inclusive tone, i18n, world/level design, and narrative consistency."),
    ("action:components-ecosystem/component-config-triage", "action:components-ecosystem", "Triage component scopes & config drift",
     "Align component boundaries, exclude paths, and repository config with actual layout."),
    ("action:components-ecosystem/packaging-and-extensibility", "action:components-ecosystem", "Improve packaging & extensibility hooks",
     "Maintain polyglot packaging, plugin kits, editors, modding hooks, and rubric extensions."),
]

_AREA_MAP: Dict[str, Tuple[str, str]] = {aid: (title, summary) for aid, title, summary in ACTION_AREAS}
_SUB_MAP: Dict[str, Tuple[str, str, str]] = {sid: (aid, title, summary) for sid, aid, title, summary in ACTION_SUB_SPACES}

# Exact rule/criterion ID -> sub_id (zero mid-word collision risk).
_EXACT_MAP: Dict[str, str] = {
    "eng.solid.srp.file-cohesion": "action:architecture/split-oversized-modules",
    "eng.solid.minimal-footprint-and-parsimony": "action:contracts/zero-dep-and-offline-purity",
    "prod.trace.adr-guides-and-dev-playbook": "action:docs-content/architecture-adrs-and-plans",
    "qual.testing.behavioral-vs-ephemeral-tests": "action:testing/e2e-and-integration-tests",
    "ux.dx.collaboration-and-extensibility-readiness": "action:components-ecosystem/packaging-and-extensibility",
    "rel.persist.scalability-robustness-and-dr": "action:architecture/resilience-and-recovery",
    "rel.obs.enterprise-supportability-and-siem": "action:observability/structured-logs-and-diagnostics",
    "eng.org.repo-organization-and-hygiene": "action:components-ecosystem/component-config-triage",
    "eng.solid.lsp-isp-dip.interface-decoupling": "action:architecture/decouple-interfaces-and-cycles",
    "eng.solid.ocp.declarative-extensibility": "action:components-ecosystem/packaging-and-extensibility",
    "eng.ddd.modularity-and-layering": "action:architecture/decouple-interfaces-and-cycles",
    "eng.ddd.pure-core-vs-io-isolation": "action:architecture/decouple-interfaces-and-cycles",
    "eng.ddd.bounded-contexts-and-language": "action:architecture/decouple-interfaces-and-cycles",
    "eng.schemas.contract-integrity": "action:contracts/schemas-and-error-boundaries",
    "eng.schemas.fail-safe-error-contracts": "action:contracts/schemas-and-error-boundaries",
    "eng.schemas.zero-cdn-offline-purity": "action:contracts/zero-dep-and-offline-purity",
    "eng.schemas.zero-dependency-purity": "action:contracts/zero-dep-and-offline-purity",
    "fin.roi.dependency-and-dead-code-control": "action:contracts/zero-dep-and-offline-purity",
    "fin.roi.zero-bloat-maintenance-ratio": "action:contracts/zero-dep-and-offline-purity",
    "fin.econ.ci-compute-and-fast-feedback": "action:ci-delivery/ci-speed-and-finops",
    "fin.econ.lightweight-profile-availability": "action:ci-delivery/ci-speed-and-finops",
    "fin.econ.artifact-and-bundle-footprint": "action:ci-delivery/ci-speed-and-finops",
    "fin.econ.binary-asset-and-cache-hygiene": "action:ci-delivery/ci-speed-and-finops",
    "fin.econ.llm-token-budget-and-batching": "action:ai-guardrails/llm-orchestration-and-evals",
    "ai.gov.agent-instructions-and-skills": "action:ai-guardrails/agent-instructions-and-skills",
    "ai.gov.developer-guardrails-and-review-process": "action:ai-guardrails/agent-instructions-and-skills",
    "ai.gov.blind-replay-and-atomic-change-clarity": "action:ci-delivery/blind-replay-and-atomic-prs",
    "ai.gov.human-led-prompt-traceability": "action:ai-guardrails/accountability-and-prompt-lineage",
    "ai.gov.knowledge-base-and-earned-autonomy": "action:ai-guardrails/bounded-roles-and-deferral-gates",
    "ai.ops.context-budget-and-fallback-resilience": "action:ai-guardrails/llm-orchestration-and-evals",
    "ai.ops.external-agent-and-pipeline-telemetry": "action:observability/operational-telemetry-feeds",
    "habits.h2.ci-workflow-signal-integration": "action:ci-delivery/pr-gates-and-branch-protection",
    "habits.code.workflow-embedded-and-structured-progress": "action:ci-delivery/pr-gates-and-branch-protection",
    "habits.h5.outcome-config-and-planning": "action:ai-guardrails/accountability-and-prompt-lineage",
    "habits.h5.system-health-and-handoff-clarity": "action:ai-guardrails/accountability-and-prompt-lineage",
    "habits.h7.accountability-config-and-planning": "action:ai-guardrails/accountability-and-prompt-lineage",
    "habits.gov.visible-accountability-and-provenance": "action:ai-guardrails/accountability-and-prompt-lineage",
    "habits.ops.system-outcomes-and-deferral-telemetry": "action:observability/operational-telemetry-feeds",
    "habits.ops.runtime-decision-auditability": "action:observability/operational-telemetry-feeds",
    "qual.drift.version-and-artifact-sync": "action:contracts/version-sync-and-plan-locks",
    "qual.drift.docs-and-link-integrity": "action:docs-content/quickstart-examples-and-docs-site",
    "qual.static.ast-complexity-and-cycles": "action:testing/static-analyzers-and-lint",
    "qual.static.analyzer-adoption-and-outcomes": "action:testing/static-analyzers-and-lint",
    "qual.testing.e2e-and-integration-coverage": "action:testing/e2e-and-integration-tests",
    "rel.persist.schema-migration-and-plan-locks": "action:contracts/version-sync-and-plan-locks",
    "rel.ops.external-ci-stability-and-slas": "action:observability/operational-telemetry-feeds",
    "rel.sec.boundary-and-secret-hygiene": "action:security/secret-hygiene-and-boundaries",
    "rel.sec.supply-chain-and-secret-scanning": "action:security/dependencies-and-supply-chain",
    "cs.ops.external-adoption-and-issue-velocity": "action:observability/operational-telemetry-feeds",
    "cs.docs.copywriting-and-anti-slop-clarity": "action:docs-content/copywriting-and-creative-craft",
    "cs.examples.community-and-ci-templates": "action:ci-delivery/pr-gates-and-branch-protection",
    "prod.habits.self-scoring-dogfooding": "action:ci-delivery/pr-gates-and-branch-protection",
    "prod.habits.vision-and-seven-habits": "action:ai-guardrails/bounded-roles-and-deferral-gates",
    "prod.trace.release-notes-and-changelog-hygiene": "action:docs-content/quickstart-examples-and-docs-site",
    "ux.a11y.wcag-semantics-and-contrast": "action:ux-dx/accessibility-and-keyboard",
    "ux.a11y.keyboard-and-aria-semantics": "action:ux-dx/accessibility-and-keyboard",
    "ux.vis.public-docs-site-and-brand-fidelity": "action:docs-content/quickstart-examples-and-docs-site",
    "art.aesth.typography-and-color-contrast": "action:ux-dx/accessibility-and-keyboard",
    "art.motion.animation-clarity-and-reduced-motion": "action:ux-dx/accessibility-and-keyboard",
    "art.pipe.asset-budget-and-optimization": "action:ci-delivery/ci-speed-and-finops",
    "saas.rel.zero-downtime-rollouts-and-feature-flags": "action:ci-delivery/pr-gates-and-branch-protection",
    "saas.ops.slo-error-budgets-and-finops": "action:observability/latency-coverage-and-trends",
    "saas.ops.runbooks-and-alert-hygiene": "action:observability/structured-logs-and-diagnostics",
    "devtool.sdk.semver-and-plugin-extensibility": "action:components-ecosystem/packaging-and-extensibility",
    "devtool.diag.actionable-errors-and-debug-traces": "action:observability/structured-logs-and-diagnostics",
    "devtool.life.deprecation-and-migration-guides": "action:contracts/version-sync-and-plan-locks",
    "acad.open.versioned-citations-and-doi-hygiene": "action:contracts/version-sync-and-plan-locks",
    "acad.open.replication-package-and-licensing": "action:security/dependencies-and-supply-chain",
    "music.prod.sample-licensing-and-metadata-tags": "action:security/dependencies-and-supply-chain",
    "music.prod.stem-organization-and-reproducibility": "action:components-ecosystem/component-config-triage",
    "sci.repro.environment-pinning-and-seed-control": "action:security/dependencies-and-supply-chain",
    "sci.data.provenance-and-checksum-hygiene": "action:contracts/version-sync-and-plan-locks",
    "sci.ethics.data-governance-and-bias-disclosure": "action:security/authz-crypto-and-privacy",
}

# Ordered (prefix_tuple, sub_id) fallback rules using strict criterion/domain prefixes.
_PREFIX_RULES: List[Tuple[Tuple[str, ...], str]] = [
    (("qual.testing.",), "action:testing/unit-and-boundary-tests"),
    (("qual.chaos.",), "action:testing/fuzz-and-regression-tests"),
    (("qual.static.",), "action:testing/static-analyzers-and-lint"),
    (("eng.perf.", "mobile.perf.", "music.dsp.", "gamedev.sim."), "action:architecture/performance-and-state-determinism"),
    (("rel.resil.", "rel.persist.", "saas.resil.", "saas.arch.", "mobile.resil.", "gamedev.sync.", "game.save."), "action:architecture/resilience-and-recovery"),
    (("rel.obs.",), "action:observability/latency-coverage-and-trends"),
    (("sec.supply.",), "action:security/dependencies-and-supply-chain"),
    (("sec.authz.", "sec.crypto.", "sec.priv.", "mobile.sec."), "action:security/authz-crypto-and-privacy"),
    (("sec.appsec.", "rel.sec."), "action:security/secret-hygiene-and-boundaries"),
    (("ai.eval.", "ai.orch.", "dataml.eval.", "dataml.serve."), "action:ai-guardrails/llm-orchestration-and-evals"),
    (("ai.gov.", "ai.ops.", "habits.h1.", "habits.h3.", "habits.h4.", "habits.h6.", "habits.cfg.", "habits.gov."), "action:ai-guardrails/bounded-roles-and-deferral-gates"),
    (("dataml.pipe.", "saas.api."), "action:contracts/schemas-and-error-boundaries"),
    (("dataml.gov.",), "action:ai-guardrails/accountability-and-prompt-lineage"),
    (("ux.a11y.", "mobile.a11y."), "action:ux-dx/accessibility-and-keyboard"),
    (("ux.dx.", "ux.input.", "devtool.cli."), "action:ux-dx/cli-and-config-ergonomics"),
    (("ux.ia.", "ux.vis.", "mobile.ux.", "art.aesth.", "art.depth.", "art.audio.", "music.mix."), "action:ux-dx/responsive-states-and-visuals"),
    (("cs.docs.", "cs.examples.", "devtool.docs."), "action:docs-content/quickstart-examples-and-docs-site"),
    (("prod.trace.", "prod.gov.", "prod.prio.", "sci.repro.", "sci.stat.", "sci.peer.", "acad.cite.", "acad.schol.", "acad.ped."), "action:docs-content/architecture-adrs-and-plans"),
    (("writ.", "game.balance.", "game.design.", "game.feel.", "game.sys.", "game.prog.", "game.level.", "game.spatial."), "action:docs-content/copywriting-and-creative-craft"),
    (("cs.adopt.", "gamedev.editor.", "gamedev.pipe."), "action:components-ecosystem/packaging-and-extensibility"),
]

# Legacy 10-entry view kept for callers that inspect parent area tuples.
ACTION_SPACES = [(aid, title, summary, ()) for aid, title, summary in ACTION_AREAS]


def _pack(sub_id: str) -> Dict[str, str]:
    aid, sub_title, sub_summary = _SUB_MAP[sub_id]
    area_title, _ = _AREA_MAP[aid]
    return {
        "actionGroupId": aid,
        "actionGroupTitle": area_title,
        "actionSubId": sub_id,
        "actionSubTitle": sub_title,
        "actionSummary": sub_summary,
    }


def classify_action_space(finding: Dict[str, Any]) -> Dict[str, str]:
    """Deterministically maps a finding to (actionGroupId, actionSubId)."""
    ftype = str(finding.get("type") or "")
    rule_id = str(finding.get("ruleId") or "").split(" (", 1)[0].strip()
    crit_id = str(finding.get("criterionId") or "").split(" (", 1)[0].strip()
    if ftype == "component_anomaly":
        return _pack("action:components-ecosystem/component-config-triage")
    if ftype == "operational_gap":
        return _pack("action:observability/operational-telemetry-feeds")
    if ftype == "structural_lint":
        rl = rule_id.lower()
        if "cycle" in rl or "import" in rl:
            return _pack("action:architecture/decouple-interfaces-and-cycles")
        if "lineviolation" in rl or "srp" in rl or "oversized" in rl or "max_lines" in rl:
            return _pack("action:architecture/split-oversized-modules")
        return _pack("action:testing/static-analyzers-and-lint")
    for key in (crit_id, rule_id):
        if key and key in _EXACT_MAP:
            return _pack(_EXACT_MAP[key])
    for key in (crit_id, rule_id):
        if not key:
            continue
        for prefixes, sub_id in _PREFIX_RULES:
            if key.startswith(prefixes):
                return _pack(sub_id)
    if "rel.obs.actionable-diagnostics" in (crit_id, rule_id):
        return _pack("action:observability/structured-logs-and-diagnostics")
    return _pack("action:components-ecosystem/component-config-triage")


__all__ = ["ACTION_AREAS", "ACTION_SPACES", "ACTION_SUB_SPACES", "classify_action_space"]
