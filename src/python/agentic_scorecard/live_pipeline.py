"""
Unified Live Model-Driven Scoring Pipeline & 3-Agent Debate Report.

Executes deterministic static probes + full-repo batched 3-agent adversarial debate
(Proposer Chair -> Adversarial Prosecutor -> Chief Arbiter) cached in `<repo>/.repo-scoring/scores.db`.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List

from .calibration import prepare_calibrated_evaluation
from .debate_engine import extract_model_json as _extract_model_json, post_json as _post_json, run_three_agent_debate_batch
from .engine import classify_tier, evaluate_and_rollup, filter_rubric_by_evidence_track, filter_rubric_by_scope_and_depth
from .llm import build_llm_config_from_env, load_dotenv
from .orchestrator import DEFAULT_ORCHESTRATION_KNOBS, plan_llm_context_batches
from .probes import run_all_probes
from .repo_config import ensure_repo_scoring_workspace, load_repo_config
from .score_store import SQLiteScoreStore


def _select_balanced_batches(batches: List[Dict[str, Any]], max_batches: int | str) -> List[Dict[str, Any]]:
    """Selects batches round-robin across all authored layers or all batches if requested."""
    if isinstance(max_batches, str) and max_batches.strip().lower() == "all":
        return list(batches)
    limit = int(max_batches)
    if limit <= 0 or limit >= len(batches):
        return list(batches)

    prio = ["backend", "python", "src", "frontend", "app", "wrappers", "src/scripts", "tests", "docs", "(root)"]
    by_grp: Dict[str, List[Dict[str, Any]]] = {}
    for b in batches:
        by_grp.setdefault(b["group"], []).append(b)
    ordered_grps = [g for g in prio if g in by_grp] + [g for g in sorted(by_grp) if g not in prio]

    selected: List[Dict[str, Any]] = []
    idx = 0
    while len(selected) < limit:
        added = False
        for g in ordered_grps:
            grp_list = by_grp[g]
            if idx < len(grp_list):
                selected.append(grp_list[idx])
                added = True
                if len(selected) >= limit:
                    break
        if not added:
            break
        idx += 1
    return selected


def run_unified_live_model_scoring(
    target_dir: str | Path,
    rubric_pack: Dict[str, Any],
    profile: str = "standard",
    max_batches: int | str = 3,
    write_report: bool = True,
    db_path: str | Path | None = None,
    arbiter_model: str | None = None,
    use_cache: bool = True,
    primary_model: str | None = None,
    adversarial_model: str | None = None,
    base_url: str | None = None,
    strictness: str = "enterprise-strict",
    include_paths: List[str] | None = None,
    only_uncovered: bool = False,
    merge_existing_reviews: List[Dict[str, Any]] | None = None,
    scan_scope: str = "full",
) -> Dict[str, Any]:
    """Runs Static + Cached 3-Agent Debate Live Model Scoring Pipeline."""
    root = Path(target_dir).resolve()
    pkg_root = Path(__file__).resolve().parents[3]
    cfg = build_llm_config_from_env(root, fallback_root=pkg_root)
    if primary_model:
        cfg["model"] = str(primary_model).strip()
    if adversarial_model:
        cfg["adversarialModel"] = str(adversarial_model).strip()
    if base_url:
        norm_url = str(base_url).strip().rstrip("/")
        cfg["baseUrl"] = norm_url if ("/api/" in norm_url or "/v1/" in norm_url) else f"{norm_url}/api/chat"
    env = load_dotenv(root, fallback_root=pkg_root)
    api_key = env.get("REPO_SCORE_LLM_API_KEY", "")
    arbiter = arbiter_model or env.get("REPO_SCORE_ARBITER_MODEL") or cfg["model"]
    repo_cfg = load_repo_config(root)
    llm_ovr = repo_cfg.get("llm") or {}
    num_ctx = int(llm_ovr.get("numCtx", DEFAULT_ORCHESTRATION_KNOBS["numCtx"]))
    max_chars = int(llm_ovr.get("maxBatchChars", DEFAULT_ORCHESTRATION_KNOBS["maxBatchChars"]))
    max_chunk = int(llm_ovr.get("maxChunkChars", DEFAULT_ORCHESTRATION_KNOBS["maxChunkChars"]))
    overlap = int(llm_ovr.get("chunkOverlapLines", DEFAULT_ORCHESTRATION_KNOBS["chunkOverlapLines"]))
    max_files = int(llm_ovr.get("maxFilesPerBatch", DEFAULT_ORCHESTRATION_KNOBS["maxFilesPerBatch"]))
    knobs = {**DEFAULT_ORCHESTRATION_KNOBS, "numCtx": num_ctx}

    store = None
    if use_cache:
        if db_path is None:
            ensure_repo_scoring_workspace(root)
        store = SQLiteScoreStore(db_path, target_dir=root)

    t_start = time.perf_counter()
    probes = run_all_probes(root)
    scoped = filter_rubric_by_evidence_track(filter_rubric_by_scope_and_depth(rubric_pack, depth=profile), "internal")
    cal_scoped, cal_probes = prepare_calibrated_evaluation(scoped, probes, strictness=strictness)
    static_report = evaluate_and_rollup(cal_scoped, cal_probes, {"targetRepo": {"name": root.name, "path": str(root).replace("\\", "/")}})
    t_static = time.perf_counter()

    batch_plan = plan_llm_context_batches(
        root,
        strategy=DEFAULT_ORCHESTRATION_KNOBS["batchStrategy"],
        max_batch_chars=max_chars,
        max_files_per_batch=max_files,
        max_chunk_chars=max_chunk,
        chunk_overlap_lines=overlap,
    )
    candidates = plan_llm_context_batches(
        root, strategy=DEFAULT_ORCHESTRATION_KNOBS["batchStrategy"], max_batch_chars=max_chars,
        max_files_per_batch=max_files, max_chunk_chars=max_chunk, chunk_overlap_lines=overlap, include_paths=include_paths,
    )["batches"] if include_paths else batch_plan["batches"]
    if only_uncovered and merge_existing_reviews:
        covered_fps = {str(fp).replace("\\", "/") for rev in merge_existing_reviews for fp in (rev.get("filesEvaluated") or [])}
        candidates = [b for b in candidates if any(str(fp).replace("\\", "/") not in covered_fps for fp in (b.get("filePaths") or []))]
    selected_batches = _select_balanced_batches(candidates, max_batches)
    new_reviews = [
        run_three_agent_debate_batch(
            root=root,
            batch=batch,
            cfg=cfg,
            knobs=knobs,
            api_key=api_key,
            excerpt_lines=0,
            static_fallback_score=static_report["summary"]["finalScore"],
            store=store,
            arbiter_model=arbiter,
        )
        for batch in selected_batches
    ]
    if scan_scope in ("gaps", "selective") and merge_existing_reviews:
        merged_map: Dict[tuple, Dict[str, Any]] = {}
        for rev in list(merge_existing_reviews) + new_reviews:
            key = (str(rev.get("group") or ""), tuple(sorted(str(fp).replace("\\", "/") for fp in (rev.get("filesEvaluated") or []))))
            merged_map[key] = rev
        batch_reviews = list(merged_map.values())
    else:
        batch_reviews = new_reviews

    t_end = time.perf_counter()
    avg_llm_score = round(sum(b["calibratedBatchScore"] for b in batch_reviews) / len(batch_reviews), 2) if batch_reviews else static_report["summary"]["finalScore"]
    hybrid_score = round(static_report["summary"]["finalScore"] * 0.65 + avg_llm_score * 0.35, 2)
    tier, tier_label, _ = classify_tier(hybrid_score)

    tels = [b["telemetry"] for b in batch_reviews if isinstance(b.get("telemetry"), dict)]
    ctx_warns = sum(1 for t in tels if t["contextLimitWarning"])
    out_hits = sum(1 for t in tels if t["outputLimitHit"])
    parse_fails = sum(1 for t in tels if not t["jsonParseOk"])
    fallbacks = sum(1 for t in tels if t["adversarialFallbackUsed"])
    cached_reused = sum(1 for t in tels if t.get("cacheHit"))
    verdict = "HEALTHY_NO_LIMIT_ISSUES" if (ctx_warns == 0 and out_hits == 0 and parse_fails == 0 and fallbacks == 0) else "LIMIT_OR_TRUNCATION_WARNINGS"

    report = {
        "reportId": "repo-scoring-unified-live-ollama-report",
        "targetRepo": str(root).replace("\\", "/"),
        "profile": profile,
        "scanScope": scan_scope,
        "includePaths": list(include_paths or []),
        "newBatchesExecuted": len(new_reviews),
        "debateMode": "3-agent-proposer-prosecutor-arbiter",
        "provider": cfg["provider"],
        "primaryModel": cfg["model"],
        "adversarialModel": cfg["adversarialModel"],
        "arbiterModel": arbiter,
        "timings": {
            "staticBaselineMs": round((t_static - t_start) * 1000.0, 2),
            "liveModelInferenceMs": round((t_end - t_static) * 1000.0, 2),
            "totalEndToEndMs": round((t_end - t_start) * 1000.0, 2),
        },
        "scores": {
            "staticBaselineScore": static_report["summary"]["finalScore"],
            "liveOllamaCalibratedScore": avg_llm_score,
            "hybridCompositeScore": hybrid_score,
            "tier": tier,
            "tierLabel": tier_label,
        },
        "batchPlanSummary": {
            "strategy": batch_plan["strategy"],
            "totalFilesQueued": batch_plan["totalFilesQueued"],
            "wholeFilesCount": batch_plan.get("wholeFilesCount", batch_plan["totalFilesQueued"]),
            "chunkedLargeFilesCount": batch_plan.get("chunkedLargeFilesCount", 0),
            "totalUnitsQueued": batch_plan.get("totalUnitsQueued", batch_plan["totalFilesQueued"]),
            "skippedExcludedCount": batch_plan.get("skippedExcludedCount", 0),
            "truncatedFilesPlanned": 0,
            "linesDroppedCount": 0,
            "totalBatchesAvailable": batch_plan["totalBatches"],
            "batchesExecutedLive": len(batch_reviews),
        },
        "llmHealthTelemetry": {
            "configuredNumCtx": num_ctx,
            "batchesExecuted": len(batch_reviews),
            "cachedBatchesReused": cached_reused,
            "totalFilesSent": sum(len(b["filesEvaluated"]) for b in batch_reviews),
            "fileExcerptTruncations": 0,
            "llmLinesDropped": 0,
            "totalPromptTokens": sum(t["primaryPromptTokens"] + t["prosecutorPromptTokens"] + t.get("arbiterPromptTokens", 0) for t in tels),
            "totalOutputTokens": sum(t["primaryOutputTokens"] + t["prosecutorOutputTokens"] + t.get("arbiterOutputTokens", 0) for t in tels),
            "maxPromptTokensInBatch": max((max(t["primaryPromptTokens"], t["prosecutorPromptTokens"], t.get("arbiterPromptTokens", 0)) for t in tels), default=0),
            "contextLimitWarnings": ctx_warns,
            "outputLimitHits": out_hits,
            "jsonParseFailures": parse_fails,
            "adversarialFallbacks": fallbacks,
            "limitsCheckVerdict": verdict,
        },
        "batchReviews": batch_reviews,
    }

    if write_report:
        out_dir = (root / "private" / "reports") if (root / "private").is_dir() else (root / ".repo-scoring" / "reports")
        md_dir = (root / "private") if (root / "private").is_dir() else out_dir
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "live-ollama-full-score.report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        (md_dir / "LIVE_OLLAMA_SCORING_REPORT.md").write_text(render_live_ollama_report_markdown(report), encoding="utf-8")

    return report


def render_live_ollama_report_markdown(report: Dict[str, Any]) -> str:
    """Renders `docs/LIVE_OLLAMA_SCORING_REPORT.md` showing live Primary + Adversarial Ollama reviews."""
    sc = report["scores"]
    tm = report["timings"]
    rows = "\n".join(
        f"| **`{b['batchId']}`** (`{b['group']}`) | {len(b['filesEvaluated'])} files | **{b['calibratedBatchScore']:.2f} / 10** | `{b['adversarialProsecutor'].get('verdict', 'CONFIRMED')}` | `{b['inferenceMs']} ms` | {b['primaryChair'].get('proposedChange', 'N/A')} |"
        for b in report["batchReviews"]
    )
    cards = "\n\n".join(
        f"### {b['batchId']} — Directory `{b['group']}` (Calibrated Score: **{b['calibratedBatchScore']:.2f} / 10**, `{b['inferenceMs']} ms`)\n\n"
        f"* **Files Fed in Batch**: `{'`, `'.join(b['filesEvaluated'])}`\n"
        f"* **Primary Chair (`{b['primaryModel']}`) Proposed Change**: {b['primaryChair'].get('proposedChange', 'None')}\n"
        f"* **Adversarial Prosecutor (`{b['adversarialModel']}`) Verdict (`{b['adversarialProsecutor'].get('verdict', 'CONFIRMED')}`)**: {b['adversarialProsecutor'].get('adversarialNote', 'Verified.')}"
        for b in report["batchReviews"]
    )
    return f"""# Live Model-Driven Scoring Report (Batched Context + Primary & Adversarial Chairs)

> **Provider & Models:** `{report['provider']}` · Primary Chair: **`{report['primaryModel']}`** · Adversarial Prosecutor: **`{report['adversarialModel']}`**
> **Static Baseline:** `{sc['staticBaselineScore']:.2f}/10` (`{tm['staticBaselineMs']} ms`) · **Live Ollama Chair:** `{sc['liveOllamaCalibratedScore']:.2f}/10` (`{tm['liveModelInferenceMs']} ms`) · **Hybrid Composite Score:** **`{sc['hybridCompositeScore']:.2f} / 10.00 ({sc['tierLabel']})`**

---

## 1. Batched Directory Evaluation Summary

| Batch | Scope | Calibrated Score | Adversarial Verdict | Inference Latency | Primary Chair Proposed Change |
|:--- |:---: |:---: |:---: |:---: |:--- |
{rows}

---

## 2. Detailed Live Model Reviews & Adversarial Cross-Examination

{cards}
"""
