"""
Primary Command-Line Interface for `agentic-scorecard` (`python scorecard.py`).

Purpose:
  Dispatches all scoring, linting, portal, export, PR-gate, and diagnostic commands
  using the 100% pure-Python stdlib engine.

Execution Flow:
  1. `cli_parser.build_cli_parser(__version__)` builds the 6-group CLI help & flags.
  2. Flags dispatch top-down (exports/plugins -> rubric/lint -> portal/API -> scoring).
  3. Run `python scorecard.py modes` for a compact copy-paste table of every mode.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from . import (
    __version__, apply_component_triage_action, audit_collaborative_loop, audit_evaluation_plan_lock, build_evaluation_plan_lock,
    build_feedback_sync_plan, build_integrations_and_stubs_catalog, build_offline_markdown_zip, build_rubric_explorer_catalog, compare_versioned_runs, compile_rubrics_from_source, discover_repository_setup, dogfood_with_live_llm,
    ensure_repo_scoring_workspace, evaluate_components_and_anomalies, evaluate_pr_non_regression_gate,
    evaluate_workspace_repos, export_instruction_bundle, export_repo_scoring_badge, generate_target_repo_feedback_report, get_repo_root,
    install_plugin_to_repo, lint_rubric_corpus, load_provenance_ledger, load_rubric_preset,
    format_direct_score_report, render_yaml_document, resolve_format,
    recommend_ollama_models, render_discovery_agent_playbook, render_feedback_report_markdown,
    render_interactive_html_report, render_portable_backlog_markdown, render_portfolio_portal_html,
    render_sre_observability_markdown, route_models_for_repo, run_interactive_ui_clickthrough_audit, run_python_structural_and_lint_audit,
    run_repo_score, run_sre_observed_evaluation, run_unified_live_model_scoring, scaffold_custom_rubric_stub,
    score_repo_as_plugin_with_ollama, score_rubric_corpus, serve_multi_repo_portal, serve_report_directory, serve_scoring_api,
    suggest_repo_config_and_integrations, write_discovered_config, write_feedback_report_bundle,
)
from .cli_parser import build_cli_parser


def main(argv: list[str] | None = None) -> int:
    parser = build_cli_parser(__version__)
    args = parser.parse_args(argv)

    if args.discover or args.init_config:
        plan = discover_repository_setup(args.target, profile=args.profile)
        if args.init_config:
            plan["persisted"] = write_discovered_config(args.target, plan, target_scope="root", overwrite=args.force)
        dfmt = (args.output_format or "json").lower()
        if dfmt == "md":
            print(render_discovery_agent_playbook(plan))
        elif dfmt in ("yaml", "yml"):
            print(render_yaml_document(plan, header="Agentic Scorecard Discovery Plan"), end="")
        else:
            print(json.dumps(plan, indent=2))
        return 0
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
        serve_multi_repo_portal([p.strip() for p in args.serve_portal.split(",") if p.strip()], port=args.port, portal_mode=args.portal); return 0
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
    if args.config_action:
        if args.component and args.config_action != "presets":
            from .component_policy import explain_component_config, export_component_config_yaml_with_diff
            out = export_component_config_yaml_with_diff(args.target, args.component) if args.config_action == "export-yaml" else explain_component_config(args.target, args.component)
        else:
            from .config_presets import run_config_cli; out = run_config_cli(args.config_action, args.target)
        print(json.dumps(out, indent=2)); return 0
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

    if args.score_components or args.rollup_report:
        from .component_rollup import evaluate_hierarchical_components
        if args.rollup_report: print(json.dumps(evaluate_hierarchical_components(args.target), indent=2)); return 0
        res = evaluate_components_and_anomalies(args.target)
        if args.component:
            hit = next((c for c in res["components"] if c["id"] == args.component or c["path"] == args.component), None)
            print(json.dumps(hit or {"error": f"Unknown component: {args.component}"}, indent=2)); return 0 if hit else 1
        print(json.dumps(res, indent=2)); return 0

    if args.compare_runs:
        prev_d, curr_d = json.loads(Path(args.compare_runs[0]).read_text(encoding="utf-8")), json.loads(Path(args.compare_runs[1]).read_text(encoding="utf-8"))
        p_sum, c_sum = (prev_d.get("comprehensiveReport") or {}).get("summary") or {}, (curr_d.get("comprehensiveReport") or {}).get("summary") or {}
        p_run = {"staticScore": p_sum.get("finalScore", 0.0), "versionMetadata": prev_d.get("versionMetadata") or {}, "disciplines": {d["id"]: d["score"] for d in (prev_d.get("comprehensiveReport") or {}).get("disciplines") or []}}
        c_run = {"currentScore": c_sum.get("finalScore", 0.0), "versionMetadata": curr_d.get("versionMetadata") or {}, "disciplines": {d["id"]: d["score"] for d in (curr_d.get("comprehensiveReport") or {}).get("disciplines") or []}}
        print(json.dumps(compare_versioned_runs(p_run, c_run, intentional_dip_components=(curr_d.get("componentAudit") or {}).get("intentionalDipComponents")), indent=2)); return 0

    if args.export_backlog:
        from .agent_report_exporter import export_repo_report
        dossier = generate_target_repo_feedback_report(args.target, profile=args.profile, include_live_llm=args.llm_live, max_batches=6, include_ops_live=not args.no_ops_live, run_custom_hooks=args.run_custom_hooks, strictness=args.strictness, horizon=args.horizon)
        bfmt = resolve_format(args.output_format, args.export_backlog, default="backlog-md", kind="backlog")
        exp = export_repo_report(dossier, fmt=bfmt, repo_root=Path(args.target).resolve())
        out_p = Path(args.export_backlog).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(exp["content"], encoding="utf-8", newline="\n")
        print(json.dumps({"targetRepo": dossier["targetRepo"], "backlogExportPath": str(out_p).replace("\\", "/"), "format": exp["format"], "improvementItemsCount": len(dossier["improvementItems"]), "calibration": dossier.get("calibration"), "projectedFutureScore": dossier["comprehensiveReport"]["summary"].get("projectedFutureScore")}, indent=2))
        return 0
    if args.export_agent_report is not None:
        from .agent_report_exporter import export_repo_report
        dossier = generate_target_repo_feedback_report(args.target, profile=args.profile, include_live_llm=args.llm_live, max_batches=6, include_ops_live=not args.no_ops_live, run_custom_hooks=args.run_custom_hooks, strictness=args.strictness, horizon=args.horizon)
        afmt = resolve_format(args.agent_report_format or args.output_format, None if args.export_agent_report == "-" else args.export_agent_report, default="agent-md", kind="agent")
        exp = export_repo_report(dossier, fmt=afmt, repo_root=Path(args.target).resolve(), component_id=args.component)
        if args.export_agent_report == "-":
            print(exp["content"], end="" if exp["content"].endswith("\n") else "\n"); return 0
        out_p = Path(args.export_agent_report).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(exp["content"], encoding="utf-8", newline="\n")
        print(json.dumps({"targetRepo": dossier["targetRepo"], "agentReportPath": str(out_p).replace("\\", "/"), "format": exp["format"], **exp["meta"]}, indent=2)); return 0

    max_b: int | str = "all" if str(args.max_batches).strip().lower() == "all" else int(args.max_batches)
    ops_live = not args.no_ops_live
    if args.workspace_repos:
        paths = [p.strip() for p in args.workspace_repos.split(",") if p.strip()]
        res = evaluate_workspace_repos(paths, profile=args.profile, include_live_llm=args.llm_live, max_batches=max_b, scan_strategy=args.scan_strategy, include_ops_live=ops_live, run_custom_hooks=args.run_custom_hooks, strictness=args.strictness, horizon=args.horizon)
        print(json.dumps(res, indent=2))
        return 0

    if args.feedback_report:
        dossier = generate_target_repo_feedback_report(args.target, profile=args.profile, include_live_llm=args.llm_live, max_batches=max_b, scan_strategy=args.scan_strategy, db_path=args.db_path, include_ops_live=ops_live, run_custom_hooks=args.run_custom_hooks, strictness=args.strictness, horizon=args.horizon, auto_discover=not args.no_discover, rediscover=args.rediscover)
        if args.out_dir == "-":
            if args.output_format and args.output_format not in ("md", "feedback-md", "text"):
                from .agent_report_exporter import export_repo_report
                exp = export_repo_report(dossier, fmt=resolve_format(args.output_format, default="feedback-md", kind="score"), repo_root=Path(args.target).resolve(), feedback_md_renderer=render_feedback_report_markdown, html_renderer=render_interactive_html_report)
                print(exp["content"], end="" if exp["content"].endswith("\n") else "\n")
            else:
                print(render_feedback_report_markdown(dossier))
            return 0
        md_text = render_feedback_report_markdown(dossier)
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
    if args.lint_rubrics or args.human_readability:
        from .rubric_authoring import audit_rubric_human_readability
        rb = lint_rubric_corpus(args.target) if args.lint_rubrics else {"passed": True}
        if args.human_readability:
            rb["humanReadability"] = audit_rubric_human_readability(args.target)
        print(json.dumps(rb, indent=2)); return 0 if (not args.check or rb["passed"]) else 1
    if args.migrate_rubric_md:
        from .rubric_authoring import migrate_yaml_to_markdown
        res = migrate_yaml_to_markdown(args.target, args.migrate_rubric_md, apply=args.apply, remove_yaml=args.remove_yaml)
        print(json.dumps(res, indent=2)); return 0 if res["passed"] else 1
    if args.scaffold_criterion:
        from .rubric_authoring import scaffold_criterion_markdown
        print(json.dumps(scaffold_criterion_markdown(args.target, args.scaffold_criterion, title=args.title), indent=2)); return 0
    if args.score_rubrics:
        sr = score_rubric_corpus(args.target); print(json.dumps(sr, indent=2)); return 0 if (not args.check or sr["passed"]) else 1

    ext_paths = [e.strip() for e in args.extensions.split(",") if e.strip()] if args.extensions else None
    disciplines = [d.strip() for d in args.disciplines.split(",") if d.strip()] if args.disciplines else None
    domains = [d.strip() for d in args.domains.split(",") if d.strip()] if args.domains else None

    if getattr(args, "serve_mcp", False):
        from .mcp_stdio import serve_mcp_stdio
        serve_mcp_stdio([Path(args.target).resolve()], state_path="auto")
        return 0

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
        auto_discover=not args.no_discover,
        rediscover=args.rediscover,
    )

    if args.print_proposals:
        print(json.dumps(result["improvementProposals"], indent=2))
        return int(result["exitCode"])

    if (args.output_format and args.output_format != "text") or args.output_path:
        eff_fmt = resolve_format(args.output_format, args.output_path, default="json", kind="score")
        rendered = format_direct_score_report(result["report"], eff_fmt, repo_name=Path(args.target).resolve().name)
        if args.output_path and args.output_path != "-":
            out_p = Path(args.output_path).resolve()
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(rendered, encoding="utf-8", newline="\n")
            s = result["reportSummary"]
            print(json.dumps({"targetRepo": str(Path(args.target).resolve()).replace("\\", "/"), "outputPath": str(out_p).replace("\\", "/"), "format": eff_fmt, "finalScore": s.get("finalScore"), "tier": s.get("tier")}, indent=2))
        else:
            print(rendered, end="" if rendered.endswith("\n") else "\n")
        return int(result["exitCode"])

    if result["stdout"]:
        print(result["stdout"])
    if result["stderr"]:
        print(result["stderr"], file=sys.stderr)
    return int(result["exitCode"])


if __name__ == "__main__":
    sys.exit(main())
