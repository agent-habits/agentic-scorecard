"""
Primary Command-Line Interface for `agentic-scorecard` (`python -m agentic_scorecard`).

Executes the 100% Native Pure-Python 4-Level Scoring Engine.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import (
    __version__, apply_component_triage_action, audit_collaborative_loop, audit_evaluation_plan_lock, build_evaluation_plan_lock,
    build_feedback_sync_plan, build_integrations_and_stubs_catalog, build_offline_markdown_zip, build_rubric_explorer_catalog, compare_versioned_runs, compile_rubrics_from_source, dogfood_with_live_llm,
    ensure_repo_scoring_workspace, evaluate_components_and_anomalies, evaluate_pr_non_regression_gate,
    evaluate_workspace_repos, export_instruction_bundle, export_repo_scoring_badge, generate_target_repo_feedback_report, get_repo_root,
    install_plugin_to_repo, lint_rubric_corpus, load_provenance_ledger, load_rubric_preset,
    recommend_ollama_models, render_feedback_report_markdown,
    render_interactive_html_report, render_portable_backlog_markdown, render_portfolio_portal_html,
    render_sre_observability_markdown, route_models_for_repo, run_interactive_ui_clickthrough_audit, run_python_structural_and_lint_audit,
    run_repo_score, run_sre_observed_evaluation, run_unified_live_model_scoring, scaffold_custom_rubric_stub,
    score_repo_as_plugin_with_ollama, score_rubric_corpus, serve_multi_repo_portal, serve_report_directory, serve_scoring_api,
    suggest_repo_config_and_integrations, write_feedback_report_bundle,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="agentic-scorecard",
        description="Agentic Scorecard (Python Primary Engine) — 4-Level Hierarchical Governance & Scoring Framework",
    )
    parser.add_argument("--version", action="version", version=f"agentic-scorecard (Python Primary) {__version__}")
    parser.add_argument("--self", action="store_true", help="Evaluate agentic-scorecard against itself")
    parser.add_argument("--target", default=".", help="Target repository directory to evaluate")
    parser.add_argument("--profile", default="comprehensive", choices=["lite", "standard", "comprehensive", "full-catalog"])
    parser.add_argument("--mode", default="once", choices=["once", "periodic", "pr-diff", "ticket-intent"])
    parser.add_argument("--evidence-track", default="internal", choices=["internal", "external", "combined"])
    parser.add_argument("--disciplines", help="Comma-separated list of Discipline IDs to evaluate")
    parser.add_argument("--domains", help="Comma-separated list of Domain IDs to evaluate")
    parser.add_argument("--extensions", help="Comma-separated custom Markdown rubric files/directories to merge")
    parser.add_argument("--compile-rubrics", action="store_true", help="Refresh hierarchical rubrics/registry.json and rubrics/tiers/*.manifest.json")
    parser.add_argument("--lock-plan", action="store_true", help="Write auditable SHA-256 evaluation plan lock (rubrics/evaluation-plan.lock.json & docs/EVALUATION_PLAN_LOCK.md)")
    parser.add_argument("--audit-plan", metavar="LOCK_PATH", help="Verify zero drift between a saved plan lock and current Markdown rubric sources")
    parser.add_argument("--min-score", type=float, default=6.5, help="Minimum required passing score (1.0 - 10.0)")
    parser.add_argument("--strictness", choices=["enterprise-strict", "balanced", "lenient"], help="Scoring strictness preset (default: enterprise-strict)")
    parser.add_argument("--horizon", choices=["conservative", "next-step", "quarterly", "aaa-north-star"], help="Backlog/target planning horizon preset (default: next-step)")
    parser.add_argument("--check", action="store_true", help="Enforce gatekeepers, adversarial audit, and min-score")
    parser.add_argument("--export-bundle", "--init", metavar="DEST_DIR", dest="export_bundle", help="Export Agent Instruction Set Bundle to directory")
    parser.add_argument("--export-zip", nargs="?", const=".repo-scoring/exports/agentic-scorecard-offline-kit.zip", metavar="OUT_ZIP", help="Export air-gapped on-demand offline rubric + skill .zip payload")
    parser.add_argument("--zip-tier", default="full-catalog", choices=["lite", "standard", "comprehensive", "full-catalog"], help="Rubric tier scope for --export-zip")
    parser.add_argument("--zip-disciplines", default="", help="Optional comma-separated disciplines for --export-zip")
    parser.add_argument("--zip-no-agents", action="store_true", help="Exclude .agents/ files from --export-zip")
    parser.add_argument("--zip-no-templates", action="store_true", help="Exclude docs/templates/ and rubric templates from --export-zip")
    parser.add_argument("--zip-no-docs", action="store_true", help="Exclude architecture/catalog docs from --export-zip")
    parser.add_argument("--install-plugin", metavar="TARGET_REPO", help="Install agentic-scorecard as a drop-in Agent Plugin & Governance Kit into TARGET_REPO")
    parser.add_argument("--plugin-score", metavar="TARGET_REPO", help="Score an external repository as a plugin using static probes + live local Ollama")
    parser.add_argument("--ollama-url", metavar="URL", help="Override local Ollama / OpenAI-compatible URL (defaults to .env REPO_SCORE_LLM_BASE_URL)")
    parser.add_argument("--ollama-model", metavar="MODEL", help="Override local Ollama model name (defaults to .env REPO_SCORE_LLM_MODEL)")
    parser.add_argument("--static-only", "--no-llm", action="store_true", dest="static_only", help="Run 100%% deterministic non-LLM static scoring")
    parser.add_argument("--llm-live", action="store_true", help="Execute live LLM scoring using personal .env endpoint (Ollama / OpenAI-compatible)")
    parser.add_argument("--ci-artifact-bundle", metavar="PATH", help="Optional path to downloaded CI instruction bundle JSON/MD to verify during --llm-live")
    parser.add_argument("--print-provenance", action="store_true", help="Print Assessment Provenance Ledger summary as JSON")
    parser.add_argument("--lint-structure", action="store_true", help="Run pure-Python repo structure, file-size, JSON, and AST lint audit")
    parser.add_argument("--lint-rubrics", action="store_true", help="Lint YAML rubric corpus formatting, schema, refs, and cleanliness")
    parser.add_argument("--score-rubrics", action="store_true", help="Self-score the rubrics/ component across 6 quality dimensions")
    parser.add_argument("--sre-report", action="store_true", help="Run SRE observability, phase latency, ms/file, and directory coverage report")
    parser.add_argument("--feedback-report", action="store_true", help="Generate full external/self repo feedback dossier with improvement items & suggested config")
    parser.add_argument("--suggest-config", action="store_true", help="Suggest tailored repo-score.config.json and missing operational integrations")
    parser.add_argument("--max-batches", default="6", help="Max LLM context batches to run ('6', 'all', etc.)")
    parser.add_argument("--scan-strategy", choices=["file-first", "discipline-first", "dual-cross"], help="Override full-content scan pass strategy")
    parser.add_argument("--db-path", metavar="PATH", help="SQLite ScoreStore DB path (defaults to <target>/.repo-scoring/scores.db)")
    parser.add_argument("--init-workspace", action="store_true", help="Initialize <target>/.repo-scoring/ workspace and add to .gitignore")
    parser.add_argument("--workspace-repos", metavar="PATHS", help="Comma-separated local repo paths to evaluate into each repo's .repo-scoring/")
    parser.add_argument("--serve-portal", metavar="PATHS", help="Serve Multi-Repo Visual Portfolio Portal for comma-separated repo paths")
    parser.add_argument("--serve-self", action="store_true", help="After --feedback-report, launch interactive local src/portal for --target")
    parser.add_argument("--no-ops-live", action="store_true", help="Skip live read-only GitHub Actions/PR/Issue operational queries")
    parser.add_argument("--scaffold-rubric", metavar="DISCIPLINE_ID", help="Scaffold a starter custom discipline rubric in <target>/.repo-scoring/rubrics/")
    parser.add_argument("--score-components", action="store_true", help="Score discovered/declared subsystems independently with auto-tags and anomalies")
    parser.add_argument("--compare-runs", nargs=2, metavar=("PREV_JSON", "CURR_JSON"), help="Compare two saved feedback JSON runs with cross-version migration")
    parser.add_argument("--export-backlog", metavar="OUT_PATH", help="Generate portable BACKLOG_EXPORT.md for --target to bring items into another repo")
    parser.add_argument("--run-custom-hooks", action="store_true", help="Execute opt-in local customTools/customTests shell hooks from repo config")
    parser.add_argument("--model-advisor", action="store_true", help="Inspect installed Ollama models and print role assignments & pull suggestions")
    parser.add_argument("--route-model", action="store_true", help="Select dynamic Proposer/Prosecutor/Arbiter models by VRAM, repo size & discipline")
    parser.add_argument("--vram-gb", type=float, help="Optional host VRAM ceiling in GB for --route-model")
    parser.add_argument("--serve-api", action="store_true", help="Serve local SQLite Scoring Query & PR Gate HTTP API")
    parser.add_argument("--pr-gate", action="store_true", help="Run standalone/baseline PR non-regression gate on --target")
    parser.add_argument("--base-branch", default="main", help="Baseline branch name for --pr-gate")
    parser.add_argument("--plan-feedback-sync", action="store_true", help="Generate dry-run config & draft GitHub issue sync plan in .repo-scoring/sync-plan/")
    parser.add_argument("--export-badge", nargs="?", const="-", metavar="OUT_PATH", help="Export branded Agentic Scorecard SVG posture badge")
    parser.add_argument("--audit-ui-e2e", action="store_true", help="Run zero-dep headless Chrome interactive click-through UX audit across Portal, Report & Docs Site")
    parser.add_argument("--serve-report", metavar="DIR", help="Serve generated HTML/MD reports locally on 127.0.0.1")
    parser.add_argument("--port", type=int, default=8765, help="Local preview HTTP port for --serve-report")
    parser.add_argument("--out-dir", metavar="DIR", help="Optional output directory to save feedback report .html/.md/.json")
    parser.add_argument("--write-report", action="store_true", help="Persist live Ollama scoring report to docs/LIVE_OLLAMA_SCORING_REPORT.md")
    parser.add_argument("--print-proposals", action="store_true", help="Print ranked MVP Improvement Proposals as JSON")
    parser.add_argument("--audit-loop-only", action="store_true", help="Run pure-Python 8-stage collaborative loop audit")
    parser.add_argument("--print-preset", action="store_true", help="Print the selected rubric preset metadata as JSON")
    parser.add_argument("--print-rubric-catalog", action="store_true", help="Print interactive rubric catalog & suggested diffs as JSON")
    parser.add_argument("--print-integrations", action="store_true", help="Print CI, config, LLM & planned stub integrations as JSON")
    parser.add_argument("--triage-action", metavar="ACTION:PATH", help="Apply headless component triage (register|allow-dip|exclude):<path>")

    args = parser.parse_args(argv)

    if args.install_plugin:
        print(json.dumps(install_plugin_to_repo(args.install_plugin), indent=2)); return 0
    if args.export_bundle:
        print(json.dumps(export_instruction_bundle(args.export_bundle), indent=2)); return 0
    if args.export_zip:
        z_discs = [d.strip() for d in args.zip_disciplines.split(",") if d.strip()] if args.zip_disciplines else None
        out = build_offline_markdown_zip(args.export_zip, target_repo=args.target, tier=args.zip_tier, disciplines=z_discs, include_agents=not args.zip_no_agents, include_templates=not args.zip_no_templates, include_docs=not args.zip_no_docs)
        print(json.dumps(out, indent=2)); return 0
    if args.print_rubric_catalog:
        print(json.dumps(build_rubric_explorer_catalog(args.target), indent=2)); return 0
    if args.print_integrations:
        print(json.dumps(build_integrations_and_stubs_catalog(args.target), indent=2)); return 0
    if args.triage_action:
        act, _, comp_p = args.triage_action.partition(":")
        print(json.dumps(apply_component_triage_action(args.target, act, comp_p), indent=2)); return 0
    if args.plugin_score:
        print(json.dumps(score_repo_as_plugin_with_ollama(target_repo_dir=args.plugin_score, profile=args.profile, ollama_url=args.ollama_url, ollama_model=args.ollama_model), indent=2)); return 0
    if args.init_workspace:
        print(json.dumps(ensure_repo_scoring_workspace(args.target, update_gitignore=True), indent=2)); return 0
    if args.serve_portal:
        serve_multi_repo_portal([p.strip() for p in args.serve_portal.split(",") if p.strip()], port=args.port); return 0
    if args.serve_report:
        serve_report_directory(args.serve_report, port=args.port); return 0
    if args.serve_api:
        serve_scoring_api(args.db_path or (Path(args.target).resolve() / ".repo-scoring" / "scores.db"), port=args.port); return 0
    if args.model_advisor:
        print(json.dumps(recommend_ollama_models(), indent=2)); return 0
    if args.route_model:
        disc = (args.disciplines or "engineering-design").split(",")[0].strip()
        print(json.dumps(route_models_for_repo(args.target, discipline=disc, host_vram_gb=args.vram_gb), indent=2)); return 0
    if args.suggest_config:
        print(json.dumps(suggest_repo_config_and_integrations(args.target), indent=2)); return 0
    if args.pr_gate:
        d = generate_target_repo_feedback_report(args.target, profile=args.profile, include_live_llm=False, save_to_db=False, include_ops_live=False, strictness=args.strictness, horizon=args.horizon)
        gate = evaluate_pr_non_regression_gate(d, db_path=args.db_path or (Path(args.target).resolve() / ".repo-scoring" / "scores.db"), base_branch=args.base_branch, min_score=args.min_score)
        print(json.dumps(gate, indent=2))
        return int(gate["exitCode"]) if args.check else 0
    if args.plan_feedback_sync:
        print(json.dumps(build_feedback_sync_plan(args.target), indent=2)); return 0
    if args.export_badge is not None:
        out_p = None if args.export_badge == "-" else args.export_badge
        print(json.dumps(export_repo_scoring_badge(args.target, out_path=out_p), indent=2)); return 0
    if args.audit_ui_e2e:
        paths = [p.strip() for p in args.workspace_repos.split(",") if p.strip()] if args.workspace_repos else [args.target]
        res = run_interactive_ui_clickthrough_audit(paths, out_dir=args.out_dir)
        print(json.dumps(res, indent=2))
        ok = res.get("passedChecks") == res.get("totalChecks") and res.get("consoleErrorsCount", 0) == 0 and res.get("failedRequestsCount", 0) == 0
        return 0 if (not args.check or ok) else 1

    if args.scaffold_rubric:
        print(json.dumps(scaffold_custom_rubric_stub(args.target, args.scaffold_rubric), indent=2))
        return 0

    if args.score_components:
        print(json.dumps(evaluate_components_and_anomalies(args.target), indent=2))
        return 0

    if args.compare_runs:
        prev_d = json.loads(Path(args.compare_runs[0]).read_text(encoding="utf-8"))
        curr_d = json.loads(Path(args.compare_runs[1]).read_text(encoding="utf-8"))
        p_sum = (prev_d.get("comprehensiveReport") or {}).get("summary") or {}
        c_sum = (curr_d.get("comprehensiveReport") or {}).get("summary") or {}
        p_run = {"staticScore": p_sum.get("finalScore", 0.0), "versionMetadata": prev_d.get("versionMetadata") or {}, "disciplines": {d["id"]: d["score"] for d in (prev_d.get("comprehensiveReport") or {}).get("disciplines") or []}}
        c_run = {"currentScore": c_sum.get("finalScore", 0.0), "versionMetadata": curr_d.get("versionMetadata") or {}, "disciplines": {d["id"]: d["score"] for d in (curr_d.get("comprehensiveReport") or {}).get("disciplines") or []}}
        print(json.dumps(compare_versioned_runs(p_run, c_run, intentional_dip_components=(curr_d.get("componentAudit") or {}).get("intentionalDipComponents")), indent=2))
        return 0

    if args.export_backlog:
        dossier = generate_target_repo_feedback_report(args.target, profile=args.profile, include_live_llm=args.llm_live, max_batches=6, include_ops_live=not args.no_ops_live, run_custom_hooks=args.run_custom_hooks, strictness=args.strictness, horizon=args.horizon)
        out_p = Path(args.export_backlog).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(render_portable_backlog_markdown(dossier), encoding="utf-8")
        print(json.dumps({"targetRepo": dossier["targetRepo"], "backlogExportPath": str(out_p).replace("\\", "/"), "improvementItemsCount": len(dossier["improvementItems"]), "calibration": dossier.get("calibration"), "projectedFutureScore": dossier["comprehensiveReport"]["summary"].get("projectedFutureScore")}, indent=2))
        return 0

    max_b: int | str = "all" if str(args.max_batches).strip().lower() == "all" else int(args.max_batches)
    ops_live = not args.no_ops_live
    if args.workspace_repos:
        paths = [p.strip() for p in args.workspace_repos.split(",") if p.strip()]
        res = evaluate_workspace_repos(paths, profile=args.profile, include_live_llm=args.llm_live, max_batches=max_b, scan_strategy=args.scan_strategy, include_ops_live=ops_live, run_custom_hooks=args.run_custom_hooks, strictness=args.strictness, horizon=args.horizon)
        print(json.dumps(res, indent=2))
        return 0

    if args.feedback_report:
        dossier = generate_target_repo_feedback_report(args.target, profile=args.profile, include_live_llm=args.llm_live, max_batches=max_b, scan_strategy=args.scan_strategy, db_path=args.db_path, include_ops_live=ops_live, run_custom_hooks=args.run_custom_hooks, strictness=args.strictness, horizon=args.horizon)
        md_text = render_feedback_report_markdown(dossier)
        if args.out_dir == "-":
            print(md_text)
            return 0
        html_text = render_interactive_html_report(dossier, markdown_text=md_text)
        written = write_feedback_report_bundle(dossier, md_text, html_text, out_dir=args.out_dir)
        print(json.dumps({"targetRepo": dossier["targetRepo"], "sqliteRunId": dossier.get("sqliteRunId"), **written, "comprehensiveScore": dossier["comprehensiveReport"]["summary"]["finalScore"], "liveHybridScore": (dossier.get("liveLlmEvaluation") or {}).get("scores", {}).get("hybridCompositeScore"), "liveOperationalEvidence": dossier.get("liveOperationalEvidence"), "fullContentScan": {k: dossier["fullContentScan"][k] for k in ("strategy", "totalFiles", "totalLinesScanned", "totalChunks", "chunksCachedReused", "chunksFreshlyScanned", "linesDroppedCount")}, "llmHealthTelemetry": (dossier.get("liveLlmEvaluation") or {}).get("llmHealthTelemetry"), "improvementItemsCount": len(dossier["improvementItems"])}, indent=2))
        if args.serve_self:
            serve_multi_repo_portal([args.target], port=args.port)
        return 0

    if args.llm_live:
        target_path = Path(args.target).resolve()
        if args.write_report or max_b != 3:
            pack = load_rubric_preset(args.profile if args.profile != "full-catalog" else "comprehensive")
            res = run_unified_live_model_scoring(target_path, pack, profile=args.profile, max_batches=max_b, write_report=args.write_report)
        elif target_path != get_repo_root().resolve() or args.ollama_url or args.ollama_model:
            res = score_repo_as_plugin_with_ollama(
                target_repo_dir=target_path,
                profile=args.profile,
                ollama_url=args.ollama_url,
                ollama_model=args.ollama_model,
            )
        else:
            res = dogfood_with_live_llm(args.target, ci_artifact_bundle_path=args.ci_artifact_bundle)
        print(json.dumps(res, indent=2))
        return 0

    if args.print_preset:
        pack = load_rubric_preset(args.profile)
        print(
            json.dumps(
                {
                    "id": pack.get("id"),
                    "version": pack.get("version"),
                    "schemaVersion": pack.get("schemaVersion"),
                    "primaryLanguage": "python",
                    "disciplineCount": len(pack.get("disciplines", [])),
                },
                indent=2,
            )
        )
        return 0

    if args.audit_loop_only:
        res = audit_collaborative_loop(Path(args.target))
        print(json.dumps(res, indent=2))
        return 0

    if args.print_provenance:
        ledger = load_provenance_ledger(args.target)
        print(json.dumps(ledger.get("summary", {}), indent=2))
        return 0

    if args.lint_structure:
        lint_res = run_python_structural_and_lint_audit(args.target)
        print(json.dumps(lint_res, indent=2))
        return 0 if (not args.check or lint_res["passed"]) else 1
    if args.lint_rubrics:
        rb = lint_rubric_corpus(args.target); print(json.dumps(rb, indent=2)); return 0 if (not args.check or rb["passed"]) else 1
    if args.score_rubrics:
        sr = score_rubric_corpus(args.target); print(json.dumps(sr, indent=2)); return 0 if (not args.check or sr["passed"]) else 1

    ext_paths = [e.strip() for e in args.extensions.split(",") if e.strip()] if args.extensions else None
    disciplines = [d.strip() for d in args.disciplines.split(",") if d.strip()] if args.disciplines else None
    domains = [d.strip() for d in args.domains.split(",") if d.strip()] if args.domains else None

    if args.compile_rubrics:
        res = compile_rubrics_from_source(get_repo_root(), extension_paths=ext_paths, write_presets=True)
        print(json.dumps({k: len(res[k]["disciplines"]) for k in ("comprehensivePack", "standardPack", "litePack", "fullCatalogPack")}, indent=2))
        return 0

    if args.lock_plan:
        lock = build_evaluation_plan_lock(get_repo_root(), tier=args.profile, disciplines=disciplines, domains=domains, evidence_track=args.evidence_track, extension_paths=ext_paths, write_files=True)
        print(json.dumps({k: lock[k] for k in ("lockId", "tier", "rubricFingerprint", "includedCount", "excludedCount", "customExtensionsApplied")}, indent=2))
        return 0

    if args.audit_plan:
        audit = audit_evaluation_plan_lock(get_repo_root(), args.audit_plan)
        print(json.dumps(audit, indent=2))
        return 0 if audit["passed"] else 1

    if args.sre_report:
        pack = load_rubric_preset("comprehensive")
        sre = run_sre_observed_evaluation(args.target, pack, profile=args.profile)
        if args.write_report:
            target_root = Path(args.target).resolve()
            sre_out = json.loads(json.dumps(sre).replace(str(target_root).replace("\\", "/"), "."))
            out_json = target_root / ".repo-scoring" / "reports" / "sre-observability.report.json"
            out_json.parent.mkdir(parents=True, exist_ok=True)
            out_json.write_text(json.dumps(sre_out, indent=2) + "\n", encoding="utf-8", newline="\n")
            out_md = target_root / ".repo-scoring" / "reports" / "SRE_OBSERVABILITY_AND_COVERAGE.md"
            out_md.write_text(render_sre_observability_markdown(sre_out), encoding="utf-8", newline="\n")
        print(json.dumps(sre, indent=2))
        return 0

    result = run_repo_score(
        target_dir=args.target,
        profile=args.profile,
        mode=args.mode,
        evidence_track=args.evidence_track,
        no_llm=True if args.static_only else True,
        disciplines=disciplines,
        domains=domains,
        min_score=args.min_score,
        check=args.check,
        extensions=ext_paths,
        strictness=args.strictness or "enterprise-strict",
    )

    if args.print_proposals:
        print(json.dumps(result["improvementProposals"], indent=2))
        return int(result["exitCode"])

    if result["stdout"]:
        print(result["stdout"])
    if result["stderr"]:
        print(result["stderr"], file=sys.stderr)
    return int(result["exitCode"])


if __name__ == "__main__":
    sys.exit(main())
