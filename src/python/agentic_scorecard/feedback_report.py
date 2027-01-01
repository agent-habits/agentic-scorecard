"""
Actionable Target-Repo Feedback Report Generator & Config/Integration Dossier.

Produces a complete markdown & JSON feedback package (`--feedback-report`) combining:
  - Multi-tier scores (`lite`, `standard`, `comprehensive`) & failing gatekeepers
  - Whole-repo SRE authored vs. data coverage & configurable SRP audit
  - Live local LLM Chair vs. Adversarial Prosecutor reviews & limit health telemetry
  - Actionable prioritized improvement items (`IMP-01..IMP-N`) for the target repo
  - Tailored `repo-score.config.json` & missing operational data integration checklist
"""

from __future__ import annotations

import json, time
from pathlib import Path
from typing import Any, Dict, List

from .agent_report_exporter import build_coding_agent_brief_data, render_coding_agent_brief_markdown
from .report_formats import render_pure_scores_csv, render_yaml_document
from .calibration import prepare_calibrated_evaluation
from .chunk_scanner import run_multipass_full_content_scan
from .components import evaluate_components_and_anomalies, render_components_markdown_section
from .discovery import filter_pack_by_discovery, resolve_or_run_discovery, summarize_discovery_ctx
from .engine import evaluate_and_rollup, filter_rubric_by_evidence_track, filter_rubric_by_scope_and_depth
from .extensibility import apply_local_rubric_overrides, enrich_improvement_items_with_playbooks, evaluate_declarative_probe_hooks, render_playbooks_markdown_section
from .governance_store import apply_runtime_policy_overlay
from .live_pipeline import run_unified_live_model_scoring
from .model_advisor import recommend_ollama_models
from .ops_connectors import collect_live_operational_evidence
from .probes import run_all_probes
from .probes_extended import detect_repo_archetypes
from .repo_config import ensure_repo_scoring_workspace, load_repo_config, suggest_repo_config_and_integrations
from .rubric_breakdown import build_hierarchical_scorecard, render_portable_backlog_json, render_portable_backlog_markdown, render_scorecard_csv
from .rubric_store import RubricStore
from .score_store import SQLiteScoreStore
from .sre_observability import run_sre_observed_evaluation
from .structural_linter import run_python_structural_and_lint_audit
from .telemetry_adapters import evaluate_telemetry_adapters, load_content_roster, render_content_roster_markdown
from .versioning import build_version_envelope, format_subtle_trend_note


def _load_preset(profile: str) -> Dict[str, Any]:
    pkg_root = Path(__file__).resolve().parents[3]
    store = RubricStore(pkg_root)
    return store.load_tier_pack(profile) if store.is_hierarchical else json.loads((pkg_root / "rubrics" / "presets" / f"{profile}.rubric.json").read_text(encoding="utf-8"))


def _build_improvement_items(comp_report: Dict[str, Any], lint_report: Dict[str, Any], live_report: Dict[str, Any] | None, suggestion: Dict[str, Any]) -> List[Dict[str, Any]]:
    items, seen_titles = [], set()
    def _add(source: str, priority: str, target_area: str, title: str, rationale: str, action: str) -> None:
        key = title.lower().strip()
        if key in seen_titles: return
        seen_titles.add(key)
        items.append({"itemId": f"IMP-{len(items) + 1:02d}", "source": source, "priority": priority, "area": target_area, "title": title, "rationale": rationale, "recommendedAction": action})

    if not suggestion["configFound"]:
        _add("config-suggester", "P0", "Governance & Standards", "Adopt tailored `repo-score.config.json`", "No repo-score config found; defaults had to infer source dirs and excludes.", "Copy the Suggested Config JSON into repo root so SRP bounds & excludes match your architecture.")

    for lv in (lint_report.get("violations", {}).get("lineViolations") or [])[:5]:
        _add("structural-linter", "P1", "engineering-design", f"Split oversized module `{lv['file']}` ({lv['lines']} lines > {lv['limit']})", f"Exceeds configured ceiling of {lv['limit']} lines.", f"Extract cohesive sub-modules out of `{lv['file']}` under `<= {lv['limit']}` lines.")

    for step in (comp_report.get("prioritizedNextSteps") or [])[:10]:
        prio = "P0" if step.get("isGatekeeper") else "P1" if float(step.get("expectedDelta", 0)) >= 2.0 else "P2"
        _add("static-rubric", prio, step.get("disciplineId", "general"), f"[{step.get('criterionId')}] {step.get('action')}", f"Score {step.get('currentScore')}/10 (delta +{step.get('expectedDelta')}, priorityIndex={step.get('priorityIndex')}).", step.get("action", ""))

    if live_report:
        for b in live_report.get("batchReviews") or []:
            prop = (b.get("primaryChair") or {}).get("proposedChange")
            if prop:
                _add(f"live-llm:{b['group']}", "P1", b["group"], f"Refactor `{b['group']}` batch ({b['batchId']}, score {b['calibratedBatchScore']}/10)", (b.get("adversarialProsecutor") or {}).get("adversarialNote", prop)[:180], prop)

    for op in suggestion.get("missingOperationalIntegrations") or []:
        _add("operational-gap", "P2", "external-operational", f"Connect {op['area']}", "No live operational telemetry feed detected.", op["recommendation"])

    return items


def generate_target_repo_feedback_report(
    target_dir: str | Path = ".", profile: str = "comprehensive", include_live_llm: bool = False,
    max_batches: int | str = 6, scan_strategy: str | None = None, db_path: str | Path | None = None,
    save_to_db: bool = True, include_ops_live: bool = True, run_custom_hooks: bool = False,
    strictness: str | None = None, horizon: str | None = None, llm_overrides: Dict[str, Any] | None = None,
    auto_discover: bool = True, rediscover: bool = False, policy_overlay: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Runs calibrated multi-tier, full-content chunk scan, SRE, linter, hooks, SQLite & optional live LLM."""
    root = Path(target_dir).resolve()
    ws, cfg, comp_pack = ensure_repo_scoring_workspace(root), apply_runtime_policy_overlay(load_repo_config(root), policy_overlay), _load_preset("comprehensive")
    eff_db = db_path or ws["dbPath"]
    eff_strict = str(strictness or cfg.get("scoringStrictness") or "enterprise-strict")
    eff_horizon = str(horizon or cfg.get("planningHorizon") or "next-step")
    tier_summaries, comp_report, comp_pack_used, comp_ov_summary = {}, {}, comp_pack, {}
    _t0 = time.perf_counter(); probes = run_all_probes(root, cfg_override=cfg); _probes_ms = round((time.perf_counter() - _t0) * 1000.0, 2)
    hook_res = evaluate_declarative_probe_hooks(root, cfg, run_commands=run_custom_hooks)
    if hook_res["probeOverrides"]:
        probes.update(hook_res["probeOverrides"])
    arch = detect_repo_archetypes(root)
    disc_ctx = resolve_or_run_discovery(root, auto_discover=auto_discover, rediscover=rediscover, persist_workspace=save_to_db, profile=profile)
    extra_ov = list((cfg.get("rubricOverrides") or {}).get("extraDisciplines") or [])
    ext_discs = [] if (cfg["isSelfRepo"] and not extra_ov) else list(dict.fromkeys((disc_ctx.get("extendedDisciplines") or arch["recommendedExtendedDisciplines"]) + extra_ov))
    for tier in ("lite", "standard", "comprehensive"):
        base_pack = _load_preset("full-catalog") if (tier == "comprehensive" and ext_discs) else comp_pack
        merged_pack, ov_summary = apply_local_rubric_overrides(root, base_pack, cfg)
        sel_ids = ([d["id"] for d in comp_pack["disciplines"]] + ext_discs + ov_summary["addedDisciplineIds"]) if (tier == "comprehensive" and base_pack is not comp_pack) else None
        scoped = filter_rubric_by_evidence_track(filter_rubric_by_scope_and_depth(merged_pack, depth="comprehensive" if tier == "comprehensive" else tier, disciplines=sel_ids), "internal")
        scoped = filter_pack_by_discovery(scoped, disc_ctx) if (tier == "comprehensive" and not cfg["isSelfRepo"]) else scoped
        cal_scoped, cal_probes = prepare_calibrated_evaluation(scoped, probes, strictness=eff_strict)
        rep = evaluate_and_rollup(cal_scoped, cal_probes, {"targetRepo": {"name": root.name, "path": str(root).replace("\\", "/")}})
        tier_summaries[tier] = rep["summary"]
        if tier == "comprehensive":
            comp_report, comp_pack_used, comp_ov_summary = rep, cal_scoped, ov_summary

    pack = _load_preset(profile if profile != "full-catalog" else "comprehensive")
    full_scan = run_multipass_full_content_scan(root, profile=profile, scan_strategy=scan_strategy, db_path=eff_db)
    _t1 = time.perf_counter(); lint_report = run_python_structural_and_lint_audit(root); _lint_ms = round((time.perf_counter() - _t1) * 1000.0, 2)
    sre_report = run_sre_observed_evaluation(root, pack, profile=profile if profile != "full-catalog" else "comprehensive", precomputed_probes=probes, precomputed_lint=lint_report, precomputed_timings={"deterministicProbesMs": _probes_ms, "pythonAstAndSizeLintMs": _lint_ms})
    suggestion = suggest_repo_config_and_integrations(root)
    model_advisor = recommend_ollama_models()
    ops_live = collect_live_operational_evidence(root) if include_ops_live else {"connected": False, "authSource": "skipped"}
    if ops_live.get("connected"):
        for item in suggestion.get("missingOperationalIntegrations") or []:
            if item.get("id") in ("op-ci-telemetry", "op-ticket-velocity"):
                item["status"] = "connected (live)"
    llm_ovr = llm_overrides or {}
    live_report = (
        run_unified_live_model_scoring(
            root, pack, profile=profile, max_batches=max_batches, write_report=False, db_path=eff_db,
            primary_model=llm_ovr.get("primaryModel"), adversarial_model=llm_ovr.get("adversarialModel"), arbiter_model=llm_ovr.get("arbiterModel"),
            base_url=llm_ovr.get("ollamaUrl"), strictness=eff_strict, include_paths=llm_ovr.get("includePaths"), only_uncovered=bool(llm_ovr.get("onlyUncovered")), merge_existing_reviews=llm_ovr.get("priorBatchReviews"), scan_scope=str(llm_ovr.get("scanScope") or "full"),
        )
        if include_live_llm
        else None
    )
    improvement_items = enrich_improvement_items_with_playbooks(_build_improvement_items(comp_report, lint_report, live_report, suggestion), comp_pack_used)
    scorecard = build_hierarchical_scorecard(comp_report, comp_pack_used, horizon=eff_horizon)
    version_meta = build_version_envelope(comp_pack_used, cfg)
    comp_audit = evaluate_components_and_anomalies(root, cfg, strictness=eff_strict)
    if isinstance(suggestion.get("suggestedConfig"), dict) and comp_audit.get("suggestedComponentsConfig"):
        suggestion["suggestedConfig"]["components"] = comp_audit["suggestedComponentsConfig"]

    dossier: Dict[str, Any] = {
        "dossierId": "repo-scoring-target-feedback-report", "versionMetadata": version_meta,
        "targetRepo": str(root).replace("\\", "/"), "repoName": root.name, "workspacePaths": ws,
        "detectedArchetypes": arch["archetypes"], "extendedDisciplinesEvaluated": ext_discs, "discoverySetup": summarize_discovery_ctx(disc_ctx), "componentAudit": comp_audit,
        "calibration": {"strictness": eff_strict, "horizon": eff_horizon, "horizonLabel": scorecard["horizonLabel"], "activeSprintCount": scorecard["activeSprintCount"], "horizonSummaries": scorecard["horizonSummaries"], "fullImprovementItemsCount": len(improvement_items)},
        "extensibility": {**comp_ov_summary, **{k: hook_res[k] for k in ("customHooksCount", "commandsExecuted", "commandsDeferred", "hookExecutions")}},
        "archetypeSignals": arch["signals"],
        "configStatus": {"configFound": cfg["configFound"], "configPath": cfg["configPath"], "standards": cfg["standards"]},
        "appliedGovernancePolicy": policy_overlay, "tierSummaries": tier_summaries,
        "comprehensiveReport": {
            "summary": {**comp_report["summary"], "projectedFutureScore": scorecard["projectedFutureScore"], "potentialGain": scorecard["potentialGain"]},
            "disciplines": scorecard["disciplines"],
            "topDetractors": (comp_report.get("topDetractors") or [])[:12],
        },
        "fullContentScan": full_scan, "modelAdvisor": model_advisor,
        "sreObservability": {"throughputMetrics": sre_report["throughputMetrics"], "latencyMetrics": sre_report["latencyMetrics"], "coverage": {k: v for k, v in sre_report["coverage"].items() if k != "evaluatedFilesSample"}},
        "structuralLint": lint_report, "liveOperationalEvidence": ops_live, "liveLlmEvaluation": live_report,
        "telemetryAdapters": {k: v for k, v in evaluate_telemetry_adapters(root, cfg).items() if k != "probeOverrides"}, "contentRoster": load_content_roster(root, cfg),
        "improvementItems": improvement_items, "configAndIntegrationSuggestions": suggestion,
    }
    if save_to_db:
        store = SQLiteScoreStore(eff_db, target_dir=root)
        run_id = store.save_full_run(root, dossier, scan_strategy=full_scan["strategy"])
        eff_score = float((live_report or {}).get("scores", {}).get("hybridCompositeScore") or comp_report["summary"]["finalScore"])
        crit_map = {cr["id"]: float(cr["score"]) for d in scorecard["disciplines"] for dom in d["domains"] for cat in dom["categories"] for cr in cat["criteria"]}
        disc_map = {d["id"]: float(d["score"]) for d in scorecard["disciplines"]}
        dossier["sqliteRunId"] = run_id
        dossier["historyRuns"] = store.get_repo_history(root.name, limit=20)
        dossier["prRegressionCheck"] = store.compare_against_baseline(
            root.name, eff_score, exclude_run_id=run_id, current_criteria_scores=crit_map,
            current_version_envelope=version_meta, rename_map=(cfg.get("versionMigrations") or {}).get("renamedCriteria"),
            intentional_dip_components=comp_audit.get("intentionalDipComponents"), current_disciplines=disc_map,
        )
    else:
        dossier["sqliteRunId"], dossier["historyRuns"], dossier["prRegressionCheck"] = None, [], {"baselineFound": False, "comparability": "STANDALONE", "status": "SKIPPED"}
    return dossier


def render_feedback_report_markdown(dossier: Dict[str, Any]) -> str:
    """Renders a target-repo Feedback Report Markdown document ready to share or apply."""
    tiers, comp, sre, cov = dossier["tierSummaries"], dossier["comprehensiveReport"], dossier["sreObservability"], dossier["sreObservability"]["coverage"]
    lint, live, sug = dossier["structuralLint"], dossier.get("liveLlmEvaluation"), dossier["configAndIntegrationSuggestions"]
    full, adv, ops = dossier.get("fullContentScan") or {}, dossier.get("modelAdvisor") or {}, dossier.get("liveOperationalEvidence") or {}
    ci_ops, base = ops.get("ciActions") or {}, dossier.get("prRegressionCheck") or {}

    tier_rows = "\n".join(f"| `{t}` | {tiers[t]['totalCriteria']} | **{tiers[t]['finalScore']:.2f} / 10** ({tiers[t]['tier']}) | `{tiers[t]['gateAction']}` | {tiers[t]['adversarialChallengesCount']} |" for t in ("lite", "standard", "comprehensive") if t in tiers)
    disc_rows = "\n".join(f"| `{d['id']}` | {d['title']} | **{d.get('presentScore', d['score']):.2f} / 10** | **{d.get('futureScore', d['score']):.2f} / 10** | `+{d.get('potentialDelta', 0.0):.2f}` |" for d in comp["disciplines"])
    gk_list = "\n".join(f"- {g}" for g in (comp["summary"].get("failedGatekeepers") or [])) or "- None (all gatekeepers passed)"
    line_rows = "\n".join(f"| `{v['file']}` | {v['lines']} | {v['limit']} |" for v in (lint["violations"].get("lineViolations") or [])) or "| *(none)* | — | — |"
    imp_rows = "\n".join(f"| **{it['itemId']}** | `{it['priority']}` | `{it['area']}` | {it['title']} | {it['recommendedAction']} |" for it in dossier["improvementItems"])
    ops_rows = "\n".join(f"- **[ ] {op['area']}** (`{op['status']}`): {op['recommendation']}" for op in sug["missingOperationalIntegrations"])
    pb_sec = render_playbooks_markdown_section(dossier["improvementItems"])
    comp_md = render_components_markdown_section(dossier.get("componentAudit") or {})
    trend_note = format_subtle_trend_note(base)
    trend_line = f"\n* *{trend_note}*" if trend_note else ""
    cfg_json = json.dumps(sug["suggestedConfig"], indent=2)

    if live:
        tel = live["llmHealthTelemetry"]
        sc = live["scores"]
        batch_rows = "\n".join(f"| `{b['batchId']}` | `{b['group']}` | {len(b['filesEvaluated'])} | **{b['calibratedBatchScore']:.2f}** | `{(b.get('adversarialProsecutor') or {}).get('verdict', 'CONFIRMED')}` | `{b['telemetry']['primaryDoneReason']}` / `{b['telemetry']['prosecutorDoneReason']}` | {b['telemetry']['primaryPromptTokens'] + b['telemetry']['prosecutorPromptTokens']} / {b['telemetry']['primaryOutputTokens'] + b['telemetry']['prosecutorOutputTokens']} | `{b['inferenceMs']} ms` |" for b in live["batchReviews"])
        live_sec = f"""## 4. Local LLM Execution & Limit Health Audit (`{tel['limitsCheckVerdict']}`)

* **Provider & Models:** `{live['provider']}` · Primary: `{live['primaryModel']}` · Adversarial: `{live['adversarialModel']}`
* **Hybrid Composite Score:** **{sc['hybridCompositeScore']:.2f} / 10.00 ({sc['tierLabel']})** (Static `{sc['staticBaselineScore']:.2f}` / Live Calibrated `{sc['liveOllamaCalibratedScore']:.2f}`)
* **Limit & Context Telemetry (`num_ctx={tel['configuredNumCtx']}`):**
  * Batches executed: `{tel['batchesExecuted']}` / `{live['batchPlanSummary']['totalBatchesAvailable']}` (`{tel['totalFilesSent']}` files fed; `{tel['fileExcerptTruncations']}` excerpts trimmed at head limit)
  * Total Tokens: `{tel['totalPromptTokens']}` prompt / `{tel['totalOutputTokens']}` output (max batch prompt: `{tel['maxPromptTokensInBatch']}`)
  * Context Limit Warnings (`>=85% num_ctx`): **`{tel['contextLimitWarnings']}`** · Output Length Truncations (`done_reason=length`): **`{tel['outputLimitHits']}`** · JSON Parse Failures: **`{tel['jsonParseFailures']}`** · Fallback Calls: **`{tel['adversarialFallbacks']}`**

| Batch | Layer | Files | Score | Adversarial Verdict | `done_reason` (P/A) | Tokens (In / Out) | Latency |
|:--- |:--- |:---: |:---: |:---: |:---: |:---: |:---: |
{batch_rows}"""
    else:
        live_sec = "## 4. Local LLM Execution & Limit Health Audit\n\n* *(Not run in static-only mode; pass `--llm-live` to execute batched local/remote LLM verification.)*"

    return f"""# Repository Governance & Improvement Feedback Report — `{dossier['repoName']}`

> **Target:** `{dossier['targetRepo']}` · **Archetypes:** `{', '.join(dossier.get('detectedArchetypes') or ['software-engineering'])}` · **Config Loaded:** `{dossier['configStatus']['configPath'] or 'None (defaults used)'}`
> **Framework Context:** [Agent Habits](https://agent-habits.github.io) · [7 Habits](https://agent-habits.github.io/habits/) · [Agentic Scorecard](https://agent-habits.github.io/agentic-scorecard/) · [Source](https://github.com/agent-habits/agentic-scorecard)
> **Comprehensive Score:** **{comp['summary']['finalScore']:.2f} / 10.00 ({comp['summary']['tierLabel']})** → **Future Target:** **{comp['summary'].get('projectedFutureScore', comp['summary']['finalScore']):.2f}** (**+{comp['summary'].get('potentialGain', 0.0):.2f}**) · **Adversarial Challenges:** `{comp['summary']['adversarialChallengesCount']}`

---

## 1. Multi-Tier Score Comparison

| Tier | Criteria | Final Score | Gatekeeper Status | Adversarial Challenges |
|:--- |:---: |:---: |:--- |:---: |
{tier_rows}

---

## 2. Comprehensive Discipline Scores & Failing Gatekeepers

| Discipline ID | Title | Present Score | Future Target | +Δ |
|:--- |:--- |:---: |:---: |:---: |
{disc_rows}

**Failing Gatekeepers:**
{gk_list}

---

## 3. Whole-Repo SRE Coverage & Configurable File-Size / SRP Audit

* **Authored Code/Doc Coverage:** **`{cov.get('authoredCoveragePercentage', cov['repoCoveragePercentage'])}%`** (`{cov.get('authoredEvaluatedFiles', cov['totalEvaluatedFiles'])} / {cov.get('authoredRepoFiles', cov['totalRepoFiles'])}` authored files; raw repo incl. data/reference: `{cov['repoCoveragePercentage']}%`, `{cov.get('excludedByConfigCount', 0)}` excluded by UI/vendor globs)
* **Full-Content Scan (`{full.get('strategy', 'dual-cross')}`):** `{full.get('totalFiles', 0)}` files, `{full.get('totalLinesScanned', 0)}` lines, `{full.get('totalChunks', 0)}` chunks (`0` lines dropped; cache reuse `{full.get('chunksCachedReused', 0)}` / fresh `{full.get('chunksFreshlyScanned', 0)}`)
* **SQLite Longitudinal DB:** Run `{dossier.get('sqliteRunId', 'N/A')}` · History runs stored `{len(dossier.get('historyRuns') or [])}` · Baseline status `{base.get('status', 'N/A')}` (Δ `{base.get('delta', 0.0):+.2f}`){trend_line}
* **Live Operational Telemetry (`{ops.get('githubRepo') or 'local-git'}`):** Connected=`{ops.get('connected')}` ({ops.get('authSource', 'local-git-only')}) · CI Pass Rate=`{ci_ops.get('passRatePct')}%` ({ci_ops.get('runsSampled', 0)} runs) · PRs Merged=`{(ops.get('pullRequests') or {}).get('mergedCount', 0)}` · Open Issues=`{(ops.get('issues') or {}).get('openIssuesCount', 0)}`
* **Ollama Model Roles:** `{json.dumps(adv.get('recommendedRoleAssignments') or {})}`
* **SRE Speed:** `{sre['latencyMetrics']['totalPipelineMs']} ms` total (`{sre['throughputMetrics']['avgMsPerFile']} ms/file`)
* **AST & JSON Lint:** Python AST issues=`{lint['summary']['astLintIssuesCount']}`, JSON errors=`{lint['summary']['jsonErrorsCount']}`, Max File=`{lint['summary']['maxSourceFile']}` (`{lint['summary']['maxSourceLines']}` lines)

| Oversized Source File (> Hard Limit) | Lines | Active Limit |
|:--- |:---: |:---: |
{line_rows}

{comp_md}
{render_content_roster_markdown(dossier.get("contentRoster"))}

---

{live_sec}

---

## 5. Actionable Improvement Backlog Items (Feed Back to `{dossier['repoName']}`)

| ID | Priority | Area | Improvement Item | Recommended Action |
|:--- |:---: |:--- |:--- |:--- |
{imp_rows}

{pb_sec}
---

## 6. Suggested `repo-score.config.json` (Copy to Target Repo Root)

```json
{cfg_json}
```

---

## 7. Missing Operational Data Integrations Checklist

{ops_rows}
"""


def write_feedback_report_bundle(dossier: Dict[str, Any], md_text: str, html_text: str, out_dir: str | Path | None = None) -> Dict[str, str]:
    """Persists `.json/.yaml/.md/.html`, agent brief `.md/.json/.yaml`, backlog `.md/.json`, and CSV scorecards."""
    dest = Path(out_dir).resolve() if out_dir else Path(dossier["workspacePaths"]["reportsDir"]).resolve()
    dest.mkdir(parents=True, exist_ok=True)
    slug = dossier["repoName"]
    jp, yp, mp, hp = dest / f"{slug}-feedback-report.json", dest / f"{slug}-feedback-report.yaml", dest / f"{slug}-feedback-report.md", dest / f"{slug}-feedback-report.html"
    bp, bjp, cp, scp = dest / f"{slug}-backlog-export.md", dest / f"{slug}-backlog-export.json", dest / f"{slug}-scorecard.csv", dest / f"{slug}-scores.csv"
    abp, abjp, abyp = dest / f"{slug}-agent-brief.md", dest / f"{slug}-agent-brief.json", dest / f"{slug}-agent-brief.yaml"
    r_root = Path(dossier["targetRepo"]) if dossier.get("targetRepo") and Path(str(dossier["targetRepo"])).is_dir() else None
    brief = build_coding_agent_brief_data(dossier, repo_root=r_root)
    files = (
        (jp, json.dumps(dossier, indent=2) + "\n"), (yp, render_yaml_document(dossier, header=f"Agentic Scorecard Feedback Dossier — {slug}")),
        (mp, md_text), (hp, html_text), (bp, render_portable_backlog_markdown(dossier)),
        (bjp, json.dumps(render_portable_backlog_json(dossier), indent=2) + "\n"),
        (cp, render_scorecard_csv(dossier).replace("\r\n", "\n")), (scp, render_pure_scores_csv(dossier, repo_name=slug)),
        (abp, render_coding_agent_brief_markdown(dossier, repo_root=r_root)),
        (abjp, json.dumps(brief, indent=2) + "\n"), (abyp, render_yaml_document(brief, header=f"Agentic Scorecard Coding-Agent Action Brief — {slug}")),
    )
    for p, txt in files:
        with p.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(txt)
    return {
        "reportsDir": str(dest).replace("\\", "/"), "jsonReport": str(jp).replace("\\", "/"), "yamlReport": str(yp).replace("\\", "/"),
        "mdReport": str(mp).replace("\\", "/"), "htmlReport": str(hp).replace("\\", "/"),
        "agentBriefReport": str(abp).replace("\\", "/"), "agentBriefJsonReport": str(abjp).replace("\\", "/"), "agentBriefYamlReport": str(abyp).replace("\\", "/"),
        "backlogMdReport": str(bp).replace("\\", "/"), "backlogJsonReport": str(bjp).replace("\\", "/"),
        "scorecardCsvReport": str(cp).replace("\\", "/"), "scoresCsvReport": str(scp).replace("\\", "/"),
    }
