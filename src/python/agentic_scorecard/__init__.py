"""
agentic_scorecard — Primary Python Implementation of Agentic Scorecard (@agent-habits/agentic-scorecard,..0026).

Python is the Primary Language of Choice for `Agentic Scorecard` (`agentic_scorecard`).
All 4-level hierarchical scoring (`Disciplines -> Domains -> Categories -> Criteria`),
deterministic probes, static analyzer outcome bridges, methodical provenance ledgers,
adversarial auditing, SDLC risk-weighted prioritization, and `.env`-driven live
Ollama / OpenAI-compatible endpoint execution run 100% natively in pure Python.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

from .engine import (
    SLIDING_SCALE_GEARS,
    audit_criterion_evaluation,
    classify_tier,
    evaluate_and_rollup,
    filter_rubric_by_evidence_track,
    filter_rubric_by_scope_and_depth,
    prioritize_next_steps,
    resolve_sliding_scale_gear,
)
from .llm import build_llm_config_from_env, dogfood_with_live_llm as _dogfood_with_live_llm, load_dotenv
from .plugin import install_plugin_to_repo as _install_plugin_to_repo, score_repo_as_plugin_with_ollama as _score_repo_as_plugin_with_ollama
from .probes import discover_and_evaluate_static_analyzers, run_all_probes
from .probes_extended import detect_repo_archetypes, run_extended_discipline_probes
from .calibration import HORIZON_PRESETS, STRICTNESS_PRESETS, apply_strictness_calibration, prepare_calibrated_evaluation
from .rubric_breakdown import build_hierarchical_scorecard, render_portable_backlog_json, render_portable_backlog_markdown, render_scorecard_csv
from .probes_industry import detect_industry_archetypes, run_industry_discipline_probes
from .extensibility import apply_local_rubric_overrides, enrich_improvement_items_with_playbooks, evaluate_declarative_probe_hooks, scaffold_custom_rubric_stub
from .components import evaluate_components_and_anomalies, parse_architecture_components
from .component_tree import assign_files_to_components, build_component_tree, resolve_file_owner, validate_component_tree
from .versioning import build_version_envelope, compare_versioned_runs, format_subtle_trend_note, migrate_config_dict, migrate_score_snapshot
from .provenance import audit_collaborative_loop, build_assessment_provenance_ledger, evaluate_workspace_portfolio, generate_mvp_improvement_proposals
from .js_static_analyzer import analyze_js_esm_complexity_and_cycles, scan_static_external_cdn_links
from .structural_linter import analyze_polyglot_complexity_and_cycles, run_python_structural_and_lint_audit
from .knowledge import build_knowledge_and_proposal_ledger, compute_earned_autonomy_profile, render_knowledge_register_markdown
from .sre_observability import render_sre_observability_markdown, run_sre_observed_evaluation
from .orchestrator import DEFAULT_ORCHESTRATION_KNOBS, SUPPORTED_PROVIDERS, build_provider_envelope, plan_llm_context_batches
from .live_pipeline import render_live_ollama_report_markdown, run_unified_live_model_scoring
from .repo_config import ensure_repo_scoring_workspace, load_repo_config, suggest_repo_config_and_integrations
from .discovery import discover_repository_setup, filter_pack_by_discovery, render_discovery_agent_playbook, resolve_or_run_discovery, summarize_discovery_ctx, write_discovered_config
from .repo_hygiene import audit_repo_organization, lint_markdown_files
from .feedback_report import generate_target_repo_feedback_report, render_feedback_report_markdown, write_feedback_report_bundle
from .feedback_sync import build_feedback_sync_plan
from .debate_engine import run_three_agent_debate_batch
from .portfolio_portal import create_portal_server, evaluate_workspace_repos, load_portfolio_entries, render_portfolio_portal_html, serve_multi_repo_portal
from .score_store import SQLiteScoreStore, resolve_db_path
from .badge_and_e2e import export_repo_scoring_badge, render_repo_scoring_badge_svg, run_interactive_ui_clickthrough_audit
from .service_api import compute_run_diff_from_db, create_scoring_api_server, evaluate_pr_non_regression_gate, query_portfolio_from_db, query_repo_components_from_db, serve_scoring_api
from .ops_connectors import collect_live_operational_evidence, parse_github_remote
from .ui_auditor import audit_command_center_surface, audit_copywriting_clarity, audit_css_variables, audit_portal_assets, audit_portal_component, audit_static_docs_site_surface, audit_ui_surface_quality
from .chunk_scanner import build_full_repo_chunks, run_multipass_full_content_scan
from .model_advisor import recommend_ollama_models, route_models_for_repo, select_dynamic_model_route
from .offline_bundle import build_offline_markdown_zip
from .posture_workbench import apply_component_triage_action, build_integrations_and_stubs_catalog, build_rubric_explorer_catalog, get_repo_posture_config, update_repo_posture_config
from .html_report import render_interactive_html_report, serve_report_directory
from .scan_manager import PortalScanManager, WorkspaceRegistry, inspect_ollama_status
from .service_benchmark import render_service_benchmark_markdown, run_service_architecture_benchmark
from .docker_stack import build_compose_command, detect_host_hardware_profile, validate_docker_stack_files
from .hybrid_ingestion import ContentAddressedWorkspaceStore, build_content_addressed_manifest, build_delta_upload_payload, push_repo_delta_to_service
from .ops_reinforcement import OperationalEvidenceStore, compute_closed_loop_reinforcement, normalize_operational_telemetry
from .enterprise_governance import TenantGovernanceStore, mint_oidc_workload_token, verify_oidc_workload_token
from .rubric_auditor import audit_rubric_corpus_and_tiers, render_rubric_corpus_audit_markdown
from .rubric_store import RubricStore
from .report_formats import format_direct_score_report, render_pure_scores_csv, render_yaml_document, resolve_format
from .yaml_codec import dumps_yaml, lint_yaml_text, loads_yaml
from .rubric_linter import lint_rubric_corpus, score_rubric_corpus, validate_extension_manifest
from .rubric_authoring import audit_rubric_human_readability, dump_rubric_markdown, migrate_yaml_to_markdown, scaffold_criterion_markdown
from .config_presets import explain_effective_config, export_repo_config_yaml_with_diff, list_governance_presets, render_commented_scorecard_yaml
from .operational_adapters import ingest_local_operational_feeds, write_operational_feed_template
from .rubric_compiler import audit_evaluation_plan_lock, build_evaluation_plan_lock, compile_rubrics_from_source, compute_canonical_rubric_fingerprint, merge_rubric_extensions, parse_rubric_markdown
from .telemetry_adapters import evaluate_telemetry_adapters, load_content_roster
from .verdicts import normalize_verdict, score_band
from .finding_state import apply_finding_triage, load_finding_states
from .findings import compute_finding_id, export_findings, normalize_repo_findings, query_findings

__version__ = "0.6.0-alpha.1"
FRAMEWORK_NAME = "@agent-habits/agentic-scorecard"
PRIMARY_LANGUAGE = "python"
AGENT_HABITS_FAMILY = "agent-habits"
AGENT_HABITS_HOMEPAGE = "https://agent-habits.github.io"
CREATOR_NAME = "Inbar Rose"
CREATOR_URL = "https://inbarrose.com"
ORIGIN_INSPIRATION = {
    "ecosystemName": "Agent Habits",
    "ecosystemUrl": "https://agent-habits.github.io",
    "repositoryUrl": "https://github.com/agent-habits/agentic-scorecard",
    "creatorName": "Inbar Rose",
    "creatorUrl": "https://inbarrose.com",
}


def get_repo_root() -> Path:
    """Resolves the root directory containing rubrics/, docs/templates/, and src/python/."""
    pkg_dir = Path(__file__).resolve().parent
    candidate_root = pkg_dir.parent.parent.parent
    if (candidate_root / "rubrics" / "registry.yaml").exists() or (candidate_root / "rubrics" / "registry.json").exists() or (candidate_root / "rubrics" / "presets").exists():
        return candidate_root
    return pkg_dir


def load_rubric_preset(profile: str = "comprehensive") -> Dict[str, Any]:
    """Loads a built-in 4-level rubric tier ('lite', 'standard', 'comprehensive', or 'full-catalog')."""
    if profile not in ("lite", "standard", "comprehensive", "full-catalog"):
        raise ValueError(f"Unsupported profile '{profile}'. Expected 'lite', 'standard', 'comprehensive', or 'full-catalog'.")
    root = get_repo_root()
    store = RubricStore(root)
    if store.is_hierarchical:
        return store.load_tier_pack(profile)
    preset_path = root / "rubrics" / "presets" / f"{profile}.rubric.json"
    with open(preset_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_schema(schema_name: str = "rubric-pack") -> Dict[str, Any]:
    """Loads 'rubric-pack' or 'score-report' JSON schema as a Python dict."""
    root = get_repo_root()
    schema_path = root / "rubrics" / "schema" / f"{schema_name}.schema.json"
    with open(schema_path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_provenance_ledger(target_dir: str | Path = ".") -> Dict[str, Any]:
    """Loads or builds the Methodical Assessment Provenance Ledger (.repo-scoring/reports/assessment-provenance.ledger.json)."""
    root = Path(target_dir).resolve()
    ledger_path = root / ".repo-scoring" / "reports" / "assessment-provenance.ledger.json"
    if not ledger_path.exists():
        ledger_path = root / "docs" / "reports" / "assessment-provenance.ledger.json"
    if ledger_path.exists():
        return json.loads(ledger_path.read_text(encoding="utf-8"))
    pack = filter_rubric_by_evidence_track(load_rubric_preset("comprehensive"), "internal")
    probes = run_all_probes(root)
    static_rep = discover_and_evaluate_static_analyzers(root, probes)
    return build_assessment_provenance_ledger(root, pack, probes, static_rep)


def export_instruction_bundle(dest_dir: str | Path) -> Dict[str, Any]:
    """Copies the portable Agent Skill, Rule, Instructions Templates, and starter config into `dest_dir`."""
    root = get_repo_root()
    dest = Path(dest_dir).resolve()
    dest.mkdir(parents=True, exist_ok=True)
    copied: List[str] = []

    mappings = [
        (root / ".agents" / "skills" / "agentic-scorecard" / "SKILL.md", dest / ".agents" / "skills" / "agentic-scorecard" / "SKILL.md"),
        (root / ".agents" / "rules" / "agentic-scorecard-governance.md", dest / ".agents" / "rules" / "agentic-scorecard-governance.md"),
        (root / "docs" / "templates" / "instructions" / "AGENTS.template.md", dest / "AGENTS.agentic-scorecard.md"),
        (root / "examples" / "lightweight-starter" / "repo-score.config.json", dest / "agentic-scorecard.config.json"),
    ]
    for src_file, dst_file in mappings:
        if src_file.exists():
            dst_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src_file, dst_file)
            copied.append(str(dst_file.relative_to(dest)).replace("\\", "/"))

    return {"destination": str(dest).replace("\\", "/"), "filesCopied": copied}


def install_plugin_to_repo(target_repo_dir: str | Path) -> Dict[str, Any]:
    """Installs `agentic-scorecard` as a self-contained Agent Plugin & Governance Kit into any external repository."""
    return _install_plugin_to_repo(get_repo_root(), target_repo_dir)


def score_repo_as_plugin_with_ollama(
    target_repo_dir: str | Path,
    profile: str = "standard",
    ollama_url: Optional[str] = None,
    ollama_model: Optional[str] = None,
    max_llm_criteria: int = 3,
    timeout_sec: int = 45,
) -> Dict[str, Any]:
    """Scores ANY external repository as a plugin using 4-level static probes + live local Ollama AI Chair review."""
    pack = load_rubric_preset("comprehensive")
    return _score_repo_as_plugin_with_ollama(
        plugin_root_dir=get_repo_root(),
        target_repo_dir=target_repo_dir,
        rubric_pack=pack,
        profile=profile,
        ollama_url=ollama_url,
        ollama_model=ollama_model,
        max_llm_criteria=max_llm_criteria,
        timeout_sec=timeout_sec,
    )


def dogfood_with_live_llm(
    target_dir: str | Path = ".",
    ci_artifact_bundle_path: Optional[str | Path] = None,
    timeout_sec: int = 45,
) -> Dict[str, Any]:
    """Runs live local Ollama / OpenAI-compatible dogfooding using the native Python provenance ledger."""
    ledger = load_provenance_ledger(target_dir)
    return _dogfood_with_live_llm(
        target_dir=target_dir,
        provenance_ledger=ledger,
        ci_artifact_bundle_path=ci_artifact_bundle_path,
        timeout_sec=timeout_sec,
        version=__version__,
    )


def run_repo_score(
    target_dir: str | Path = ".",
    profile: str = "comprehensive",
    mode: str = "once",
    evidence_track: str = "internal",
    no_llm: bool = True,
    disciplines: Optional[List[str]] = None,
    domains: Optional[List[str]] = None,
    min_score: float = 6.5,
    check: bool = False,
    extensions: Optional[List[str | Path]] = None,
    custom_hooks: Optional[Dict[str, Any]] = None,
    strictness: str = "enterprise-strict",
    auto_discover: bool = True,
    rediscover: bool = False,
) -> Dict[str, Any]:
    """Executes the 100% Native Pure-Python 4-Level Scoring Engine against `target_dir`."""
    target = Path(target_dir).resolve()
    disc_ctx = resolve_or_run_discovery(target, explicit_disciplines=disciplines, explicit_domains=domains, auto_discover=auto_discover, rediscover=rediscover, persist_workspace=True, profile=profile)
    cfg_data = load_repo_config(target)
    cfg_exts, eff_strict = cfg_data.get("customRubricPaths", []), str(strictness or cfg_data.get("scoringStrictness") or "enterprise-strict")
    ext_list = [str(Path(target, p) if not Path(p).is_absolute() else p) for p in [*cfg_exts, *(extensions or [])]]
    need_full = bool(disciplines or profile == "full-catalog" or disc_ctx.get("extendedDisciplines"))
    base_pack = (compile_rubrics_from_source(get_repo_root(), extension_paths=ext_list or None)["fullCatalogPack" if need_full else "comprehensivePack"]) if (ext_list or need_full) else load_rubric_preset("comprehensive")
    scoped_pack = filter_rubric_by_scope_and_depth(base_pack, depth="comprehensive" if profile == "full-catalog" else profile, disciplines=disciplines, domains=domains)
    active_pack = filter_rubric_by_evidence_track(filter_pack_by_discovery(scoped_pack, disc_ctx), track=evidence_track)

    probes = run_all_probes(target, custom_hooks=custom_hooks)
    cal_pack, cal_probes = prepare_calibrated_evaluation(active_pack, probes, strictness=eff_strict)
    static_report = discover_and_evaluate_static_analyzers(target, cal_probes)
    gear = resolve_sliding_scale_gear(profile=profile, no_llm=no_llm, has_llm_endpoints=not no_llm)

    report = evaluate_and_rollup(
        cal_pack,
        cal_probes,
        options={"targetRepo": {"name": target.name, "path": str(target).replace("\\", "/")}},
    )
    provenance_ledger = build_assessment_provenance_ledger(target, cal_pack, cal_probes, static_report)
    loop_audit = audit_collaborative_loop(target)
    proposals = generate_mvp_improvement_proposals(report)

    s = report["summary"]
    passed_gate = s["gatekeepersPassed"] and s["adversarialAuditPassed"] and s["finalScore"] >= min_score
    exit_code = 0 if (not check or passed_gate) else 1
    stdout_line = (
        f"[repo-score (Python Primary)] Gear: {gear['gear']} ({gear['id']}) | Mode: {mode} ({'PASS' if passed_gate else 'GATE_FAILED'}) "
        f"| Static Analyzers: {static_report['analyzerCount']} PASS | Target: {target.name} "
        f"| Score: {s['finalScore']:.2f}/10.00 ({s['normalizedPercentage']:.1f}% - {s['tier']}-Tier)"
    )

    return {
        "exitCode": exit_code,
        "stdout": stdout_line,
        "stderr": "" if exit_code == 0 else f"Governance check failed: score {s['finalScore']:.2f} < {min_score:.2f} or gatekeeper failed.",
        "primaryEngineLanguage": "python",
        "slidingScaleGear": gear,
        "report": report,
        "reportSummary": s,
        "staticAnalysisReport": static_report,
        "provenanceLedger": provenance_ledger,
        "collaborativeLoop": loop_audit,
        "improvementProposals": proposals, "discoverySetup": summarize_discovery_ctx(disc_ctx),
    }


def run_static_score(target_dir: str | Path = ".", profile: str = "comprehensive") -> Dict[str, Any]:
    """Runs 100% deterministic, zero-LLM static code analysis & probe scoring in native Python."""
    return run_repo_score(target_dir=target_dir, profile=profile, mode="once", no_llm=True)


__all__ = [
    "__version__", "FRAMEWORK_NAME", "PRIMARY_LANGUAGE",
    "AGENT_HABITS_FAMILY", "AGENT_HABITS_HOMEPAGE", "CREATOR_NAME", "CREATOR_URL", "ORIGIN_INSPIRATION", "SLIDING_SCALE_GEARS",
    "get_repo_root", "load_rubric_preset", "load_schema", "load_provenance_ledger", "load_dotenv", "build_llm_config_from_env",
    "run_all_probes", "discover_and_evaluate_static_analyzers",
    "detect_repo_archetypes", "run_extended_discipline_probes", "detect_industry_archetypes", "run_industry_discipline_probes",
    "evaluate_and_rollup", "classify_tier", "audit_criterion_evaluation", "prioritize_next_steps",
    "filter_rubric_by_scope_and_depth", "filter_rubric_by_evidence_track", "resolve_sliding_scale_gear",
    "build_assessment_provenance_ledger", "audit_collaborative_loop", "generate_mvp_improvement_proposals",
    "evaluate_workspace_portfolio", "export_instruction_bundle", "install_plugin_to_repo", "score_repo_as_plugin_with_ollama",
    "run_python_structural_and_lint_audit", "analyze_js_esm_complexity_and_cycles", "analyze_polyglot_complexity_and_cycles", "scan_static_external_cdn_links", "build_knowledge_and_proposal_ledger", "compute_earned_autonomy_profile", "render_knowledge_register_markdown",
    "run_sre_observed_evaluation", "render_sre_observability_markdown",
    "DEFAULT_ORCHESTRATION_KNOBS", "SUPPORTED_PROVIDERS", "plan_llm_context_batches", "build_provider_envelope",
    "run_unified_live_model_scoring", "render_live_ollama_report_markdown",
    "parse_rubric_markdown", "merge_rubric_extensions", "compile_rubrics_from_source", "RubricStore", "dumps_yaml", "loads_yaml", "lint_yaml_text", "format_direct_score_report", "render_pure_scores_csv", "render_yaml_document", "resolve_format", "lint_rubric_corpus", "score_rubric_corpus", "validate_extension_manifest", "audit_rubric_human_readability", "dump_rubric_markdown", "migrate_yaml_to_markdown", "scaffold_criterion_markdown",
    "build_evaluation_plan_lock", "audit_evaluation_plan_lock", "compute_canonical_rubric_fingerprint",
    "load_repo_config", "ensure_repo_scoring_workspace", "suggest_repo_config_and_integrations", "explain_effective_config", "export_repo_config_yaml_with_diff", "list_governance_presets", "render_commented_scorecard_yaml",
    "discover_repository_setup", "filter_pack_by_discovery", "render_discovery_agent_playbook", "resolve_or_run_discovery", "summarize_discovery_ctx", "write_discovered_config",
    "generate_target_repo_feedback_report", "render_feedback_report_markdown", "write_feedback_report_bundle",
    "apply_local_rubric_overrides", "evaluate_declarative_probe_hooks", "enrich_improvement_items_with_playbooks", "scaffold_custom_rubric_stub",
    "build_hierarchical_scorecard", "render_portable_backlog_markdown", "render_portable_backlog_json", "render_scorecard_csv", "STRICTNESS_PRESETS", "HORIZON_PRESETS", "apply_strictness_calibration", "prepare_calibrated_evaluation",
    "SQLiteScoreStore", "resolve_db_path", "build_full_repo_chunks", "run_multipass_full_content_scan",
    "recommend_ollama_models", "route_models_for_repo", "select_dynamic_model_route", "render_interactive_html_report", "serve_report_directory",
    "build_feedback_sync_plan", "compute_run_diff_from_db", "create_scoring_api_server", "evaluate_pr_non_regression_gate", "query_portfolio_from_db", "query_repo_components_from_db", "serve_scoring_api",
    "export_repo_scoring_badge", "render_repo_scoring_badge_svg", "run_interactive_ui_clickthrough_audit",
    "create_portal_server", "run_three_agent_debate_batch", "evaluate_workspace_repos", "load_portfolio_entries",
    "render_portfolio_portal_html", "serve_multi_repo_portal", "collect_live_operational_evidence", "parse_github_remote", "audit_ui_surface_quality", "audit_command_center_surface", "audit_static_docs_site_surface", "audit_copywriting_clarity",
    "PortalScanManager", "WorkspaceRegistry", "inspect_ollama_status", "render_service_benchmark_markdown", "run_service_architecture_benchmark",
    "build_compose_command", "detect_host_hardware_profile", "validate_docker_stack_files",
    "ContentAddressedWorkspaceStore", "build_content_addressed_manifest", "build_delta_upload_payload", "push_repo_delta_to_service",
    "OperationalEvidenceStore", "compute_closed_loop_reinforcement", "normalize_operational_telemetry",
    "TenantGovernanceStore", "mint_oidc_workload_token", "verify_oidc_workload_token",
    "audit_rubric_corpus_and_tiers", "render_rubric_corpus_audit_markdown",
    "evaluate_components_and_anomalies", "parse_architecture_components",
    "build_version_envelope", "compare_versioned_runs", "format_subtle_trend_note", "migrate_config_dict", "migrate_score_snapshot", "evaluate_telemetry_adapters", "load_content_roster",
    "normalize_verdict", "score_band", "apply_finding_triage", "load_finding_states", "compute_finding_id", "export_findings", "normalize_repo_findings", "query_findings",
    "dogfood_with_live_llm", "run_repo_score", "run_static_score",
]
