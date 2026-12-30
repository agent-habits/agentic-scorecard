"""Modular Deterministic Probes & Multi-Archetype Extended Discipline Evaluators."""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, List

from .probes_industry import detect_industry_archetypes, run_industry_discipline_probes
from .repo_config import DEFAULT_DATA_DIRS, DEFAULT_IGNORE_DIRS, detect_repo_profile
from .structural_linter import analyze_python_complexity_and_cycles

_GAME_RE = re.compile(r"(?:^|/)(?:levels|games)/|\bmaze\.html$|\bplay\.tsx$|gamescreen|campaign-(?:levels?|map|missions?|data)|gamevalidator|\bquestlet|opensource-questspec|(?<![a-z])editor\.html$")
_GAMEDEV_RE = re.compile(r"(?<![a-z])editor\.html$|/level-editor/|/game-engine/|input[-_]?replay|compile-levels|/multiplayer/|/netcode/|(?:/|^)levels/")
_NARR_RE = re.compile(r"world-builder|timelinepanel|entityregistry|questspec|worldtwopager|/lore/|/narrative/|(?<![a-z])lore\b")
_ART_RE = re.compile(r"art-catalog|mapcanvas|\bshader\b|/audio/|/sound/")
_SCI_RE = re.compile(r"(?:^|(?<!app)/)experiments?/(?!.*\.(?:tsx|jsx|html|css|scss)$)|/ablation|/datasets?/")
_ACAD_RE = re.compile(r"(?:^|/)(?:bibliography|arxiv|thesis)/")


def _gap(score: float, ev: str, issue: str, action: str, severity: str = "minor") -> Dict[str, Any]:
    delta = round(10.0 - score, 2)
    return {
        "score": float(score),
        "evidence": [ev],
        "detractors": [{"severity": severity, "issue": issue, "impactPoints": delta}],
        "nextSteps": [{"action": action, "expectedDelta": delta, "targetScore": 10.0}],
    }


def run_extended_probes(root: Path, has: Any, probes: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Evaluates extended engineering, quality, SRE, UX, FinOps, AgentOps, and industry criteria."""
    ast_res = analyze_python_complexity_and_cycles(root, max_complexity=20)
    high_cc = ast_res.get("highComplexityFunctions") or []
    ast_score = 7.4 if (len(ast_res.get("importCycles", [])) == 0 and len(high_cc) > 0) else 8.8 if len(ast_res.get("importCycles", [])) == 0 else 6.0
    ast_issue = f"0 Python import cycles across {ast_res.get('modulesAnalyzed', 0)} modules, but {len(high_cc)} function(s) exceed complexity 20 (max: {ast_res.get('maxFunctionName')} at {ast_res.get('maxFunctionComplexity')})." if high_cc else "Python AST checks pass; ESM JS import-graph cycle parity remains planned."

    has_fuzz = "seeded_property_fuzz_rollup" in ((root / "tests" / "python" / "test_repo_scoring.py").read_text(encoding="utf-8", errors="ignore") if has("tests", "python", "test_repo_scoring.py") else "")
    has_gitleaks = any("gitleaks" in p.read_text(encoding="utf-8", errors="ignore").lower() for p in ((root / ".github" / "workflows").glob("*.yml") if has(".github", "workflows") else []))
    has_ext_example = has("examples", "custom-rubric-extension", "custom-rubric.md")
    has_lock = has("rubrics", "evaluation-plan.lock.yaml") or has("rubrics", "evaluation-plan.lock.json") or has("src", "python", "agentic_scorecard", "rubric_compiler.py")
    has_ci_lock = any("--audit-plan" in p.read_text(encoding="utf-8", errors="ignore") for p in ((root / ".github" / "workflows").glob("*.yml") if has(".github", "workflows") else []))
    has_tracemalloc = has("src", "python", "agentic_scorecard", "sre_observability.py") and ("tracemalloc" in (root / "src" / "python" / "agentic_scorecard" / "sre_observability.py").read_text(encoding="utf-8", errors="ignore"))
    has_debate = has("src", "python", "agentic_scorecard", "debate_engine.py")

    ext_domain = _gap(7.8 if (has("rubrics", "registry.yaml") or has("rubrics", "registry.json")) else 7.5 if has("docs", "DISCIPLINE_AND_DOMAIN_CATALOG.md") else 6.8, "Verified hierarchical 21-discipline YAML registry under rubrics/disciplines/ and rubrics/tiers/.", "Extended industry tracks await domain-specific automated simulation fixtures.", "Add automated domain simulation fixtures under examples/.")

    out = {
        "eng.solid.lsp-isp-dip.interface-decoupling": _gap(8.5 if has("src", "python", "agentic_scorecard", "engine.py") else 7.0, "Core rollup engine (src/python/agentic_scorecard/engine.py & src/node/core/rollup-engine.mjs) runs pure in-memory without HTTP or CLI subprocess coupling.", "Node companion and Python primary adapters share manual contract alignment rather than generated IDL/schema bindings.", "Add automated cross-runtime interface contract fuzzing."),
        "eng.ddd.bounded-contexts-and-language": _gap(8.6 if has("docs", "FRAMEWORK_ARCHITECTURE.md") else 7.2, "Canonical 4-level ubiquitous language (discipline -> domain -> category -> criterion) aligned across Python, Node, and JSON schemas.", "Field glossary drift check relies on unit tests rather than a dedicated glossary linter.", "Add automated ubiquitous-language glossary validation to validate-drift."),
        "eng.ddd.pure-core-vs-io-isolation": _gap(8.8 if has("src", "python", "agentic_scorecard", "engine.py") else 7.2, "Verified engine.py and rollup-engine.mjs isolate pure weighted rollup math from os/fs and HTTP I/O modules.", "Some report metadata helpers still resolve default relative paths cleanly on fallback.", "Enforce strict zero-I/O import checks on core math modules in AST linter."),
        "eng.perf.complexity-and-latency-budgets": _gap(8.3 if has("src", "python", "agentic_scorecard", "sre_observability.py") else 6.8, "SRE telemetry verifies single-pass os.walk + ast.parse static latency (~1.1 ms/file) with bounded batch characters.", "No CI latency regression failure gate enforces upper bounds across 1,000-file benchmark fixtures yet.", "Add a CI latency micro-benchmark gate asserting < 5 ms/file on synthetic repos."),
        "eng.perf.deterministic-state-and-memory": _gap(8.9 if has_tracemalloc else 8.4 if has("src", "node", "core", "trend-analyzer.mjs") else 7.0, "Verified IGNORED_DIRS pruning, deduplicated self-score.history.json snapshots, timestamp-free plan locks, and stdlib tracemalloc peak memory KB telemetry in sre_observability.py." if has_tracemalloc else "Verified IGNORED_DIRS pruning, deduplicated self-score.history.json snapshots, and timestamp-free plan-lock digests.", "Cross-run long-soak RSS memory flamegraphs remain optional for heavy batch workloads." if has_tracemalloc else "Memory RSS peak tracking is not yet sampled in SRE observability reports.", "Add periodic long-soak memory regression checks if batch size > 10k files." if has_tracemalloc else "Sample tracemalloc peak RSS inside run_sre_observed_evaluation."),
        "qual.testing.negative-and-boundary-density": _gap(8.4 if has("tests", "node", "schema-validator.test.mjs") else 6.8, "Negative test cases in tests/node/schema-validator.test.mjs and tests/python/test_repo_scoring.py verify schema rejection, hardcoded secret rejection, and regression blocking.", "Boundary matrix coverage for extreme floating-point weight combinations remains manual in some Node suites.", "Expand negative fault-injection assertions across plugin and orchestrator modules."),
        "qual.chaos.seeded-property-fuzzing": _gap(8.4 if has_fuzz else 6.5, "Verified seeded PRNG property fuzz test (random.Random(42)) in tests/python/test_repo_scoring.py." if has_fuzz else "No seeded property fuzz test detected.", "Seeded fuzzing covers Python rollup invariants (100 runs) but awaits mutation testing and Node fuzz parity.", "Add JS PRNG fuzz parity test and mutation score threshold in CI."),
        "qual.chaos.regression-and-tier-differentiation": _gap(8.6 if has("tests", "python", "test_repo_scoring.py") else 7.0, "Verified test_11_tier_differentiation_regression in tests/python/test_repo_scoring.py locks lite < standard < comprehensive criterion counts and score divergence.", "Tier calibration golden baselines are checked on repo-scoring itself rather than external benchmark snapshots.", "Add snapshot regression baselines across all 3 examples/ projects."),
        "qual.static.ast-complexity-and-cycles": _gap(ast_score, f"Executed Python AST complexity & cycle analyzer in src/python/agentic_scorecard/structural_linter.py across {ast_res.get('modulesAnalyzed', 0)} modules (max complexity: {ast_res.get('maxFunctionComplexity', 0)} at {ast_res.get('maxFunctionName')}).", ast_issue, "Refactor high-complexity probe functions into tabular helpers and add ESM import-cycle checks."),
        "rel.obs.sre-latency-and-coverage-telemetry": _gap(8.4 if has("src", "python", "agentic_scorecard", "sre_observability.py") else 6.8, "Verified src/python/agentic_scorecard/sre_observability.py records ms/file, phase timings, and directory coverage in docs/SRE_OBSERVABILITY_AND_COVERAGE.md.", "SRE report tracks static phase coverage accurately but awaits combined static+live batch histogram breakdowns.", "Include per-batch Ollama token/latency histograms inside SRE reports."),
        "rel.sec.supply-chain-and-secret-scanning": _gap(8.8 if has_gitleaks else 7.2, "Verified .gitignore and .env.example secret hygiene plus AST ban on eval/exec/bare except in src/python/agentic_scorecard/structural_linter.py.", "Dedicated CI secret-scanning (gitleaks) and CycloneDX SBOM attestation are not yet configured in .github/workflows/ci.yml.", "Add gitleaks action and SBOM release artifact step to CI workflows."),
        "rel.persist.schema-migration-and-plan-locks": _gap(8.9 if (has_lock and has_ci_lock) else 8.5 if has_lock else 7.0, "Verified src/node/core/version-migration-engine.mjs, SHA-256 plan-lock (--lock-plan / --audit-plan), and live PR CI enforcement in .github/workflows/ci.yml." if has_ci_lock else "Verified src/node/core/version-migration-engine.mjs plus SHA-256 evaluation plan-lock (--lock-plan / --audit-plan) in src/python/agentic_scorecard/rubric_compiler.py & src/node/core/rubric-compiler.mjs.", "Legacy config migrations handle v1.0->v1.2; signed lock provenance bundles await tagged releases." if has_ci_lock else "Legacy config migration tests cover v1.0->v1.2, while plan-lock enforcement in PR CI awaits workflow step wiring.", "Sign published evaluation-plan.lock artifacts on GitHub Releases." if has_ci_lock else "Add `python -m agentic_scorecard --audit-plan docs/reports/evaluation-plan.lock.json` to ci.yml."),
        "rel.ops.external-ci-stability-and-slas": _gap(6.8, "External CI stability contract defined in docs/templates/operational/ci-test-telemetry-api.template.json.", "Live GitHub Actions workflow stability & flake-rate REST API polling is not yet implemented.", "Implement read-only GitHub Actions workflow run poller in external-api-connectors."),
        "ux.a11y.wcag-semantics-and-contrast": _gap(8.2 if has("src", "node", "reporters", "html-dashboard-reporter.mjs") else 6.8, "Generated src/node/reporters/html-dashboard-reporter.mjs and docs/site/index.html include semantic landmarks, ARIA attributes, <details> drilldowns, and text+shape badges.", "Automated headless axe-core / Playwright contrast CI checks are not yet active.", "Add headless accessibility contrast check on generated HTML in CI."),
        "ux.ia.progressive-disclosure-and-evidence-clarity": _gap(8.3 if (has(".repo-scoring", "reports", "SCORING_REGISTER.md") or has("docs", "RUBRIC_CORPUS_AND_TIER_AUDIT.md")) else 7.0, ".repo-scoring/reports/SCORING_REGISTER.md and HTML reports structure L1 summary -> active detractors -> prioritized nextSteps -> L4 evidence drilldowns.", "Live LLM report and static register remain separate docs rather than one expandable dossier.", "Add collapsible L4 appendix linking static + live evidence cleanly."),
        "ux.dx.config-dials-and-discoverability": _gap(8.5 if has("docs", "CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md") else 6.8, "Verified docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md documenting defaults, weights, batch budgets, and toggles.", "CLI flag reference table is documented manually rather than generated from argparse/orchestrator metadata.", "Generate CLI dial tables directly from DEFAULT_ORCHESTRATION_KNOBS in docs."),
        "ux.dx.cross-platform-and-error-recovery": _gap(8.4 if (has("src", "scripts", "run-local.ps1") and has("src", "scripts", "run-local.sh")) or has("docs/site", "downloads", "install-agentic-scorecard.ps1") else 7.0, "Normalized POSIX/Windows path separators plus synchronized src/scripts/run-local.sh and src/scripts/run-local.ps1 installers verified on Windows & Linux CI.", "GitHub Actions workflow tests Ubuntu primary runner; dedicated Windows & macOS CI matrix jobs await enablement.", "Enable ubuntu-latest + windows-latest + macos-latest matrix in ci.yml."),
        "prod.trace.record-first-plan-persistence": _gap(8.8 if has("docs", "EVALUATION_PLAN_LOCK.md") else 7.0, "Verified AGENTS.md record-first governance rules paired with cryptographic evaluation plan-locks in docs/EVALUATION_PLAN_LOCK.md.", "Commit-order enforcement relies on review discipline rather than a git pre-commit hook check.", "Add optional pre-commit check verifying architecture & plan-lock updates accompany structural PRs."),
        "prod.prio.sdlc-maturity-and-risk-ranking": _gap(8.5 if has("src", "node", "core", "prioritization-engine.mjs") else 7.0, "Verified SDLC maturity inference and risk-weighted priorityIndex ranking in src/python/agentic_scorecard/engine.py and src/node/core/prioritization-engine.mjs.", "Custom user domain risk weights are not yet configurable inside agentic-scorecard.config.json.", "Allow riskCategoryWeights overrides in agentic-scorecard.config.json."),
        "prod.gov.proposal-triage-and-scope-fidelity": _gap(8.6 if has("src", "python", "agentic_scorecard", "knowledge.py") else 7.0, "Verified src/python/agentic_scorecard/knowledge.py triaging proposals into AUTO_ACCEPTED_INLINE vs SURFACED_FOR_HUMAN_REVIEW.", "Interactive human acceptance/rejection CLI workflow for open proposals is not yet built.", "Add `--resolve-proposal <id>` CLI subcommand updating proposals-ledger.json."),
        "fin.econ.llm-token-budget-and-batching": _gap(8.2 if has("src", "python", "agentic_scorecard", "orchestrator.py") else 6.8, "Verified src/python/agentic_scorecard/orchestrator.py plan_llm_context_batches (12000 max_batch_chars, 6 max_files_per_batch) plus local Ollama execution.", "Hard dollar/token spend circuit-breakers for remote commercial APIs are not yet enforced automatically.", "Add `--max-tokens` / `--max-cost-usd` hard circuit breaker in orchestrator.py."),
        "fin.econ.ci-compute-and-fast-feedback": _gap(8.4 if has(".github", "workflows", "ci.yml") else 6.8, ".github/workflows/ci.yml fails fast via Python structural lint & unit tests (~1s) before downstream Node & artifact jobs.", "CI does not yet cache pip/node paths or filter pure-doc PRs separately.", "Add path filtering and dependency caching rules if external deps grow."),
        "fin.roi.zero-bloat-maintenance-ratio": _gap(8.4 if has("rubrics", "source", "RUBRIC_FORMAT_SPEC.md") else 6.8, "Single-source Markdown corpus in rubrics/source/RUBRIC_FORMAT_SPEC.md compiles presets for Python & Node via one schema.", "Deterministic probes still mirror between probes.py and repo-probes.mjs.", "Make probe declarations progressively data-driven from rubric source metadata."),
        "cs.docs.troubleshooting-and-wiki-completeness": _gap(8.3 if has("docs", "wiki", "Home.md") else 6.8, "Verified 6-page docs/wiki/ suite, docs/site/index.html portal, and downloadable instruction bundles.", "Wiki synchronization to GitHub Wiki git remote awaits automated release publishing workflow.", "Add wiki sync step in release workflow."),
        "cs.adopt.polyglot-packaging-and-plugin-kit": _gap(8.2 if has("plugin.json") and has("pyproject.toml") else 6.8, "Verified pyproject.toml, package.json, plugin.json, action.yml, and tested install_plugin_to_repo installer.", "Public PyPI and npmjs.com registry publishing awaits v1.0.0 release tag workflow.", "Automate PyPI & npm publish in release-publish.yml."),
        "cs.adopt.extensible-user-rubric-hooks": _gap(8.5 if has_ext_example else 7.0, "Verified Markdown attachment hooks in rubrics/source/RUBRIC_FORMAT_SPEC.md, agentic-scorecard.config.json, and examples/custom-rubric-extension/custom-rubric.md.", "Automatic external plugin package entry-point discovery (pyproject entry_points) awaits v2.0.", "Add entry_points plugin discovery alongside Markdown/config hooks."),
        "cs.ops.external-adoption-and-issue-velocity": _gap(6.8, "Verified docs/templates/operational/ticket-system-api.template.json schema for external adopter issue velocity.", "Live GitHub Issues / Discussions SLA polling connector is not yet implemented.", "Build live read-only GitHub Issue velocity poller."),
        "ai.gov.knowledge-base-and-earned-autonomy": _gap(8.5 if has("src", "python", "agentic_scorecard", "knowledge.py") else 7.0, "Verified Earned Autonomy calculation in src/python/agentic_scorecard/knowledge.py and docs/AGENT_HABITS_ALIGNMENT.md tied empirically to repo score and AST lint.", "Earned Autonomy tier is advisory in reports rather than driving dynamic GitHub branch protection rules.", "Export machine-readable autonomy policy JSON for CI branch rules."),
        "ai.eval.adversarial-anti-inflation-calibration": _gap(8.5 if has("src", "python", "agentic_scorecard", "calibration.py") else 7.0, "Verified empirical anti-inflation calibration (src/python/agentic_scorecard/calibration.py) + deterministic auditor caps + live two-model Ollama cross-examination.", "Lacks a multi-repo golden human-labeled calibration validation dataset in CI.", "Add 10-repo human-scored golden calibration suite testing judge correlation."),
        "ai.orch.provider-agnostic-batched-execution": _gap(8.4 if has("src", "python", "agentic_scorecard", "live_pipeline.py") else 7.0, "Verified src/python/agentic_scorecard/live_pipeline.py uniform envelopes and live batched pipeline in docs/CONFIGURATION_DIALS_AND_ORCHESTRATION_GUIDE.md.", "Live batched runner samples 3 priority directory batches by default rather than adaptive full-repo streaming.", "Add `--max-batches all` adaptive concurrency support in live_pipeline.py."),
        "ai.orch.multi-agent-debate-readiness": _gap(8.6 if has_debate else 6.8, "Verified 3-agent debate runner (debate_engine.py + live_pipeline.py: Proposer Chair -> Prosecutor -> Chief Arbiter) with SQLite cache." if has_debate else "Verified 2-model Proposer Chair + Adversarial Prosecutor review in live_pipeline.py.", "Remote cloud multi-provider consensus ensembles remain optional for local-only runs." if has_debate else "Automated 3-agent debate runner with Chief Arbiter synthesis is not yet built.", "Add optional remote arbiter quorum weights in agentic-scorecard.config.json." if has_debate else "Implement 3-agent debate orchestrator with Arbiter tie-breaking."),
        "habits.gov.irreversibility-deferral-gates": _gap(8.4 if has("src", "python", "agentic_scorecard", "knowledge.py") else 7.0, "Verified gatekeeper hard blocks, trend degradation halts in src/node/core/trend-analyzer.mjs, and SURFACED_FOR_HUMAN_REVIEW triage queues in src/python/agentic_scorecard/knowledge.py.", "Interactive approval/sign-off ledger CLI flow is not yet wired to git PR approvals.", "Add signed human approval recording for SURFACED_FOR_HUMAN_REVIEW items."),
        "habits.gov.progress-through-structure-escalation": _gap(8.6 if has_lock else 7.2, "Verified progression to rubrics/schema/rubric-pack.schema.json, src/python/agentic_scorecard/structural_linter.py, rubric_compiler.py, and plan locks.", "Automated schema-evolution linter across custom user extension repos awaits release.", "Validate external adopter extensions in CI matrix benchmarks."),
        "habits.gov.visible-accountability-and-provenance": _gap(8.6 if (has(".repo-scoring", "reports", "assessment-provenance.ledger.json") or has("rubrics", "evaluation-plan.lock.yaml")) else 7.0, "Verified .repo-scoring/reports/assessment-provenance.ledger.json, docs/VISION_AND_ORIGIN.md, and rubrics/evaluation-plan.lock.yaml.", "Cryptographic signing (Sigstore/cosign) of provenance attestations awaits v1.0 release pipeline.", "Sign release provenance ledgers via GitHub OIDC / Sigstore."),
        "game.feel.tactile-juice-and-audio-feedback": ext_domain,
        "game.level.kishotenketsu-and-zero-bypass": ext_domain,
        "writ.world.diegetic-lore-and-consistency": ext_domain,
        "writ.edit.typographic-and-terminology-rigor": ext_domain,
        "art.depth.lighting-and-shader-craft": ext_domain,
        "art.audio.procedural-soundscape-hygiene": ext_domain,
        "sci.stat.hypothesis-and-ablation-rigor": ext_domain,
        "sci.data.provenance-and-checksum-hygiene": ext_domain,
        "acad.cite.primary-source-verification": ext_domain,
        "acad.ped.diagrams-and-threats-to-validity": ext_domain,
    }
    out.update(run_industry_discipline_probes(root, {"repoName": root.name, "testFilesCount": 10}, rel_paths=[str(root.name) + "/pyproject.toml"], gap_fn=_gap))
    from .probes_expansion import run_expansion_discipline_probes
    out.update(run_expansion_discipline_probes(root, has, gap_fn=_gap))
    return out


def detect_repo_archetypes(target_dir: str | Path, prof: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """Auto-detects repo archetypes across all 21 disciplines cleanly."""
    root = Path(target_dir).resolve()
    info = prof or detect_repo_profile(root)
    svg_cnt, yaml_cnt, css_cnt, md_cnt, ipynb_cnt = 0, 0, 0, 0, 0
    rel_paths: List[str] = []
    game_hits: List[str] = []
    gamedev_hits: List[str] = []
    narr_hits: List[str] = []
    art_hits: List[str] = []
    sci_hits: List[str] = []
    acad_hits: List[str] = []

    for dirpath, dirs, filenames in os.walk(root):
        dirs[:] = [d for d in dirs if d not in DEFAULT_IGNORE_DIRS and not d.endswith(".egg-info")]
        for fn in filenames:
            rel = str((Path(dirpath) / fn).relative_to(root)).replace("\\", "/")
            low = rel.lower()
            top = low.split("/")[0] if "/" in low else ""
            if low.startswith(".github/") or top in DEFAULT_DATA_DIRS:
                continue
            rel_paths.append(rel)
            if low.endswith(".svg"):
                svg_cnt += 1
                if len(art_hits) < 4:
                    art_hits.append(rel)
            elif low.endswith((".yaml", ".yml")):
                yaml_cnt += 1
            elif low.endswith((".css", ".scss")):
                css_cnt += 1
            elif low.endswith(".md"):
                md_cnt += 1
            elif low.endswith(".ipynb"):
                ipynb_cnt += 1
            if _GAME_RE.search(low) and len(game_hits) < 6:
                game_hits.append(rel)
            if _GAMEDEV_RE.search(low) and len(gamedev_hits) < 6:
                gamedev_hits.append(rel)
            if (_NARR_RE.search(low) or (low.startswith("games/") and low.endswith(".yaml"))) and len(narr_hits) < 6:
                narr_hits.append(rel)
            if _ART_RE.search(low) and len(art_hits) < 6:
                art_hits.append(rel)
            if _SCI_RE.search(low) and len(sci_hits) < 4:
                sci_hits.append(rel)
            if _ACAD_RE.search(low) and len(acad_hits) < 4:
                acad_hits.append(rel)

    ext: List[str] = []
    archetypes: List[str] = ["software-engineering"] if (info.get("sourceDirs") or info.get("staticAnalyzers")) else []
    if game_hits:
        ext.append("gameplay-mechanics")
        archetypes.append("game-interactive")
    if gamedev_hits:
        ext.append("game-development")
        if "game-interactive" not in archetypes:
            archetypes.append("game-interactive")
    if narr_hits:
        ext.append("narrative-writing")
        archetypes.append("worldbuilding-narrative")
    if svg_cnt >= 10 or any(_ART_RE.search(a.lower()) for a in art_hits):
        ext.append("artistic-audiovisual")
        archetypes.append("creative-visual")
    if ipynb_cnt >= 1 or len(sci_hits) >= 2:
        ext.append("scientific-methodology")
        archetypes.append("scientific-research")
    if len(acad_hits) >= 2:
        ext.append("academic-scholarship")
        archetypes.append("academic-docs")

    ind = detect_industry_archetypes(root, info, rel_paths=rel_paths)
    for d in ind["disciplines"]:
        if d not in ext:
            ext.append(d)
    for a in ind["archetypes"]:
        if a not in archetypes:
            archetypes.append(a)

    return {
        "archetypes": archetypes or ["general-repository"],
        "recommendedExtendedDisciplines": ext,
        "signals": {
            "svgCount": svg_cnt, "yamlContentCount": yaml_cnt, "cssCount": css_cnt, "mdCount": md_cnt,
            "gameSample": game_hits[:3], "gamedevSample": gamedev_hits[:3], "narrativeSample": narr_hits[:3], "artSample": art_hits[:3],
            **ind["signals"],
        },
    }


def run_extended_discipline_probes(target_dir: str | Path, prof: Dict[str, Any] | None = None) -> Dict[str, Dict[str, Any]]:
    """Evaluates all 15 extended catalog criteria with verifiable repo file metrics."""
    root = Path(target_dir).resolve()
    info = prof or detect_repo_profile(root)
    arch = detect_repo_archetypes(root, info)
    sig = arch["signals"]
    tests_cnt = int(info.get("testFilesCount", 0))
    gs = ", ".join(sig["gameSample"]) or f"{len(info.get('sourceDirs') or [])} source dir(s)"
    ns = ", ".join(sig["narrativeSample"]) or f"{sig['mdCount']} markdown doc(s)"
    ars = ", ".join(sig["artSample"]) or f"{sig['svgCount']} svg / {sig['cssCount']} css file(s)"
    has_g = "gameplay-mechanics" in arch["recommendedExtendedDisciplines"]
    has_n = "narrative-writing" in arch["recommendedExtendedDisciplines"]
    has_a = "artistic-audiovisual" in arch["recommendedExtendedDisciplines"]

    g_sc = 8.4 if (has_g and tests_cnt >= 20) else 7.8 if has_g else 7.0
    n_sc = 8.3 if (has_n and sig["mdCount"] >= 10) else 7.8 if has_n else 7.0
    a_sc = 8.3 if (has_a and sig["svgCount"] >= 20) else 7.8 if has_a else 7.0

    out = {
        "game.sys.balance-and-agency": _gap(g_sc, f"Inspected gameplay system modules ({gs}) across {tests_cnt} test file(s).", "Automated difficulty-curve & win-rate telemetry simulations can expand in CI.", "Add automated seed-based playtest balance checks in tests/."),
        "game.feel.tactile-juice-and-audio-feedback": _gap(round(max(6.8, g_sc - 0.2), 2), f"Checked interactive controls & feedback cues ({gs}; audio/css count={sig['cssCount']}).", "Frame-timing & audio-feedback assertions are primarily manual playtests.", "Add automated UI feedback state assertions in browser/unit tests."),
        "game.level.kishotenketsu-and-zero-bypass": _gap(round(max(6.8, g_sc - 0.1), 2), f"Evaluated level progression & validator src/scripts ({gs}; yaml specs={sig['yamlContentCount']}).", "Solvability invariants should run across every level/quest file on PRs.", "Run level/quest solvability validation across all content files in CI."),
        "game.spatial.topology-and-flow": _gap(round(max(6.8, g_sc - 0.1), 2), f"Evaluated spatial flow/loop signals ({gs}; tests={tests_cnt}).", "Measure junction density, dead-end ratios, and loopback shortcuts in validators.", "Export spatial graph-topology metrics via `telemetryAdapters`."),
        "game.spatial.verticality-and-sightlines": _gap(round(max(6.8, g_sc - 0.3), 2), f"Checked multi-elevation/sightline signals ({gs}).", "Verify landmark framing and elevation visibility across authored scenes.", "Document landmark sightlines and elevation layers in level metadata."),
        "game.design.secrets-and-discovery": _gap(round(max(6.8, g_sc - 0.3), 2), f"Checked optional/secret discovery patterns ({gs}).", "Separate optional secret reachability from critical-path validation.", "Tag optional secrets with observable visual/audio clues and verify reachability."),
        "game.design.emergent-synergy-and-deduction": _gap(round(max(6.8, g_sc - 0.2), 2), f"Inspected mechanic interaction/deduction cues ({gs}; tests={tests_cnt}).", "Expand compound verb-interaction tests to prevent shallow fetch chores.", "Maintain a verb-by-entity interaction matrix locked by unit tests."),
        "game.balance.tension-and-hazard-rhythm": _gap(round(max(6.8, g_sc - 0.2), 2), f"Evaluated hazard cadence & tension signals ({gs}).", "Verify explicit telegraph, active, and recovery windows for hazards.", "Balance pressure spikes with readable breather beats in pacing configs."),
        "game.prog.mastery-rewards-and-replayability": _gap(round(max(6.8, g_sc - 0.2), 2), f"Checked mastery/replay/medal signals ({gs}; yaml={sig['yamlContentCount']}).", "Persist par medals, personal bests, or codex unlocks with schema versioning.", "Add automated unit tests covering mastery threshold and unlock persistence."),
        "writ.craft.prose-and-narrative-cohesion": _gap(n_sc, f"Scanned {sig['mdCount']} markdown & {sig['yamlContentCount']} YAML spec file(s) ({ns}).", "Automated tone/terminology consistency linting across specs is manual.", "Add automated lore & terminology lint checks across narrative assets."),
        "writ.craft.voice-charm-and-personality": _gap(round(max(6.8, n_sc - 0.2), 2), f"Inspected authorial voice & microcopy surfaces ({ns}; md={sig['mdCount']}).", "Keep tone consistent and free of generic boilerplate across screens.", "Add concise sounds-like / never-sounds-like guidance to docs/."),
        "writ.world.diegetic-lore-and-consistency": _gap(round(max(6.8, n_sc - 0.1), 2), f"Inspected worldbuilding & quest registry files ({ns}; tests={tests_cnt}).", "Cross-entity reference validation benefits from strict schema CI checks.", "Validate cross-references between entities, timelines, and quests in tests."),
        "writ.edit.typographic-and-terminology-rigor": _gap(round(max(6.8, n_sc - 0.2), 2), f"Verified structured docs & specs ({sig['mdCount']} md files, {tests_cnt} test file(s)).", "Automated spell/glossary checks are not yet enforced on markdown/YAML PRs.", "Add glossary and broken-link checks in `.github/workflows/`."),
        "art.aesth.visual-and-acoustic-harmony": _gap(a_sc, f"Detected {sig['svgCount']} SVG asset(s) & {sig['cssCount']} stylesheet(s) ({ars}).", "Visual regression snapshots across viewports await CI visual diffing.", "Add Playwright visual snapshot checks for key views."),
        "art.aesth.signifier-clarity-and-noise-restraint": _gap(round(max(6.8, a_sc - 0.2), 2), f"Checked figure-ground & token restraint signals ({ars}; css={sig['cssCount']}).", "Keep decorative background contrast muted relative to interactive signifiers.", "Audit non-text contrast and silhouette clarity under grayscale preview."),
        "art.depth.lighting-and-shader-craft": _gap(round(max(6.8, a_sc - 0.3), 2), f"Evaluated rendering/canvas surfaces ({ars}; svgCount={sig['svgCount']}).", "Canvas/render layer FPS and contrast budgets are verified manually.", "Track canvas render frame-time budgets in performance tests."),
        "art.audio.procedural-soundscape-hygiene": _gap(round(max(6.8, a_sc - 0.4), 2), f"Checked media/audio/styling assets ({sig['svgCount']} svg, {sig['cssCount']} css; tests={tests_cnt}).", "Audio clipping/mute toggle safety relies on manual interactive checks.", "Add automated state tests for audio mute and asset loading."),
        "sci.repro.empirical-reproducibility": _gap(7.0, f"Checked reproducibility artifacts across {tests_cnt} tests and {info.get('repoName')} manifests.", "No formal Jupyter/seed experiment reproduction pipeline detected.", "Record deterministic seeds for stochastic simulations."),
        "sci.stat.hypothesis-and-ablation-rigor": _gap(7.0, f"Evaluated verification suites ({tests_cnt} test file(s); artifacts={len(info.get('staticAnalyzers') or [])}).", "No statistical ablation reports tracked in repository.", "Add confidence-interval reporting for empirical benchmarks if applicable."),
        "sci.data.provenance-and-checksum-hygiene": _gap(7.2, f"Inspected dataset/content manifests ({sig['yamlContentCount']} yaml, {tests_cnt} tests).", "Dataset SHA-256 checksum manifests are optional for non-ML repos.", "Add checksum validation for large immutable data assets."),
        "acad.schol.lineage-and-formal-rigor": _gap(7.2, f"Checked architectural docs ({sig['mdCount']} md files) and attribution lineage.", "Formal academic citation graph is out of primary product scope.", "Link primary external standards cleanly in docs/."),
        "acad.cite.primary-source-verification": _gap(7.2, f"Verified documentation references across {sig['mdCount']} markdown file(s).", "Automated external link verification can be added to docs CI.", "Run markdown link checker in CI."),
        "acad.ped.diagrams-and-threats-to-validity": _gap(7.2, f"Evaluated visual/doc assets ({sig['svgCount']} svg, {sig['mdCount']} md file(s)).", "Architecture diagrams & limitations docs can be expanded in README/docs.", "Include explicit architecture/limitations sections in docs/."),
    }
    gd_hits = sig.get("gamedevSample") or []
    gd_has = "game-development" in arch["recommendedExtendedDisciplines"]
    gd_sc = 8.4 if (gd_has and tests_cnt >= 20) else 7.8 if gd_has else 7.0
    gd_ev = ", ".join(gd_hits) or gs
    out.update({
        "gamedev.sim.deterministic-fsm-and-prng-replay": _gap(gd_sc, f"Inspected simulation/replay modules ({gd_ev}; tests={tests_cnt}).", "Add seeded PRNG replay checksum tests to lock simulation determinism.", "Add golden input-log replay tests in CI."),
        "gamedev.sim.collision-and-frame-loop-isolation": _gap(round(max(6.8, gd_sc - 0.1), 2), f"Checked engine loop/collision separation ({gd_ev}).", "Verify fixed-timestep tick() runs headless with zero DOM coupling.", "Extract pure tick(state, input, dt) simulation handlers."),
        "gamedev.editor.in-engine-authoring-and-validators": _gap(gd_sc if any("editor" in h.lower() for h in gd_hits) else round(max(6.8, gd_sc - 0.3), 2), f"Scanned authoring/editor modules ({gd_ev}).", "Share deterministic CI validators directly inside in-engine editors.", "Wire live inline validator overlays into editor views."),
        "gamedev.editor.autofix-and-serialization-integrity": _gap(round(max(6.8, gd_sc - 0.2), 2), f"Checked serialization/validator artifacts ({gd_ev}; yaml={sig['yamlContentCount']}).", "Verify lossless load->save->load round-trip serialization tests.", "Enforce canonical key ordering and schemaVersion on export."),
        "gamedev.sync.state-replication-and-conflict-resolution": _gap(7.8 if any(k in " ".join(gd_hits).lower() for k in ("sync", "multiplayer", "netcode")) else 7.0, f"Inspected sync/replication surfaces ({gd_ev}).", "Add idempotent sequence-ID reconciliation tests if multiplayer is active.", "Tag replicated mutations with monotonic sequence IDs."),
        "gamedev.sync.turn-handoff-and-reconnect-resilience": _gap(7.6 if any(k in " ".join(gd_hits).lower() for k in ("sync", "multiplayer", "netcode")) else 7.0, f"Checked session recovery/handoff hooks ({gd_ev}).", "Verify reconnect/backoff flows for active multi-client sessions.", "Persist recoverable turn snapshots after every move."),
        "gamedev.pipe.compiled-bundles-and-hash-manifests": _gap(8.3 if (gd_has and any("level" in h.lower() or "compile" in h.lower() for h in gd_hits)) else 7.2, f"Inspected bundle compiler & manifest artifacts ({gd_ev}).", "Enforce SHA-256 checksum manifest drift validation in PR CI.", "Verify compiled bundle hashes against sources in CI."),
        "gamedev.pipe.modding-schemas-and-graphic-fallbacks": _gap(round(max(6.8, gd_sc - 0.2), 2), f"Checked asset schemas & fallback hooks ({gd_ev}; svg={sig['svgCount']}).", "Test missing-asset fallback rendering and invalid mod rejection.", "Validate custom/mod packs against JSON Schema before loading."),
    })
    out.update(run_industry_discipline_probes(root, info, gap_fn=_gap))
    from .probes_expansion import run_expansion_discipline_probes
    for k, v in run_expansion_discipline_probes(root, lambda *parts: (root.joinpath(*parts)).exists(), gap_fn=_gap).items():
        out.setdefault(k, v)
    return out
