"""Structured Scan Telemetry & Coverage Transparency Extractor for Portal API v1.

Aggregates deterministic file/byte/line/chunk coverage, true phase-by-phase latency,
live Ollama LLM batch/token coverage, and 4-level rubric coverage counts
(`disciplines -> domains -> categories -> criteria -> gatekeepers`).
"""

from __future__ import annotations

from typing import Any, Dict, List


def _pct(part: int | float, total: int | float) -> float:
    return round((float(part) / float(total)) * 100.0, 2) if total else 0.0


def _compute_rubric_coverage(dossier: Dict[str, Any]) -> Dict[str, Any]:
    comp = dossier.get("comprehensiveReport") or {}
    discs = comp.get("disciplines") or []
    disc_setup = dossier.get("discoverySetup") or {}
    total_dom = total_cat = total_crit = total_gk = failed_gk = 0
    per_disc: List[Dict[str, Any]] = []
    for d in discs:
        if not isinstance(d, dict):
            continue
        doms = d.get("domains") or []
        d_dom = len(doms)
        d_cat = d_crit = d_gk_fail = 0
        for dom in doms:
            cats = dom.get("categories") or []
            d_cat += len(cats)
            for cat in cats:
                for cr in cat.get("criteria") or []:
                    d_crit += 1
                    if cr.get("isGatekeeper"):
                        total_gk += 1
                        if cr.get("passedGatekeeper") is False or (
                            cr.get("gatekeeperThreshold") is not None
                            and float(cr.get("score") or 0.0) < float(cr["gatekeeperThreshold"])
                        ):
                            d_gk_fail += 1
                            failed_gk += 1
        total_dom += d_dom
        total_cat += d_cat
        total_crit += d_crit
        per_disc.append({
            "id": d.get("id"),
            "title": d.get("title"),
            "score": d.get("score"),
            "domainsCount": d_dom,
            "categoriesCount": d_cat,
            "criteriaCount": d_crit,
            "gatekeepersFailed": d_gk_fail,
        })
    summary_failed = len((comp.get("summary") or {}).get("failedGatekeepers") or [])
    return {
        "disciplinesCount": len(per_disc),
        "domainsCount": total_dom,
        "categoriesCount": total_cat,
        "criteriaEvaluated": total_crit,
        "gatekeepersTotal": total_gk,
        "gatekeepersFailed": max(failed_gk, summary_failed),
        "excludedDisciplinesCount": len(disc_setup.get("excludedDisciplines") or []),
        "perDiscipline": per_disc,
    }


def extract_scan_telemetry(dossier: Dict[str, Any]) -> Dict[str, Any]:
    """Extracts complete, honest telemetry & coverage metrics from a report dossier."""
    sre = dossier.get("sreObservability") or {}
    cov = sre.get("coverage") or {}
    thr = sre.get("throughputMetrics") or {}
    lat = sre.get("latencyMetrics") or {}
    fc = dossier.get("fullContentScan") or {}
    live = dossier.get("liveLlmEvaluation") or {}
    ltm = live.get("timings") or {}
    lbp = live.get("batchPlanSummary") or {}
    lht = live.get("llmHealthTelemetry") or {}
    lsc = live.get("scores") or {}

    total_bytes = int(cov.get("totalBytesScanned") or 0)
    total_repo_files = int(cov.get("totalRepoFiles") or 0)
    eval_files = int(cov.get("totalEvaluatedFiles") or fc.get("totalFiles") or 0)
    authored_files = int(cov.get("authoredRepoFiles") or total_repo_files)
    authored_eval = int(cov.get("authoredEvaluatedFiles") or eval_files)
    static_ms = float(lat.get("totalPipelineMs") or ltm.get("staticBaselineMs") or 0.0)
    live_ms = float(ltm.get("liveModelInferenceMs") or 0.0)
    total_e2e_ms = round(static_ms + live_ms, 2)

    llm_enabled = isinstance(live, dict) and bool(live)
    queued_files = int(lbp.get("totalFilesQueued") or 0)
    files_sent = int(lht.get("totalFilesSent") or 0)
    batches_exec = int(lht.get("batchesExecuted") or lbp.get("batchesExecutedLive") or 0)
    batches_avail = int(lbp.get("totalBatchesAvailable") or 0)

    return {
        "whyItWasFast": sre.get("whyItWasFast") or "",
        "files": {
            "totalRepoFiles": total_repo_files,
            "evaluatedFiles": eval_files,
            "excludedByConfigCount": int(cov.get("excludedByConfigCount") or 0),
            "staticCoveragePct": float(cov.get("repoCoveragePercentage") or _pct(eval_files, total_repo_files)),
            "authoredFiles": authored_files,
            "authoredEvaluated": authored_eval,
            "authoredCoveragePct": float(cov.get("authoredCoveragePercentage") or _pct(authored_eval, authored_files)),
            "totalBytes": total_bytes,
            "totalKb": round(total_bytes / 1024.0, 2),
            "totalLinesScanned": int(fc.get("totalLinesScanned") or 0),
            "totalChunks": int(fc.get("totalChunks") or 0),
            "chunksCached": int(fc.get("chunksCachedReused") or 0),
            "chunksFresh": int(fc.get("chunksFreshlyScanned") or 0),
            "linesDropped": int(fc.get("linesDroppedCount") or 0),
            "largestFiles": list(cov.get("largestFiles") or [])[:10],
        },
        "timings": {
            "fileDiscoveryMs": float(lat.get("fileDiscoveryAndCoverageMs") or 0.0),
            "probesMs": float(lat.get("deterministicProbesMs") or 0.0),
            "staticAnalyzersMs": float(lat.get("staticAnalyzersMs") or 0.0),
            "astLintMs": float(lat.get("pythonAstAndSizeLintMs") or 0.0),
            "rollupMs": float(lat.get("hierarchicalRollupMs") or 0.0),
            "staticPipelineMs": round(static_ms, 2),
            "liveLlmMs": round(live_ms, 2),
            "totalEndToEndMs": total_e2e_ms,
            "avgMsPerFile": float(thr.get("avgMsPerFile") or round(static_ms / max(1, eval_files), 3)),
            "filesPerSec": float(thr.get("filesPerSecond") or round(eval_files / max(0.001, static_ms / 1000.0), 1)),
            "peakMemoryKb": float(thr.get("peakMemoryKb") or 0.0),
        },
        "llmCoverage": {
            "enabled": llm_enabled,
            "provider": live.get("provider"),
            "primaryModel": live.get("primaryModel"),
            "adversarialModel": live.get("adversarialModel"),
            "arbiterModel": live.get("arbiterModel"),
            "totalFilesQueued": queued_files,
            "filesSentToLlm": files_sent,
            "llmFileCoveragePct": _pct(files_sent, queued_files) if llm_enabled else 0.0,
            "batchesExecuted": batches_exec,
            "totalBatchesAvailable": batches_avail,
            "llmBatchCoveragePct": _pct(batches_exec, batches_avail) if llm_enabled else 0.0,
            "promptTokens": int(lht.get("totalPromptTokens") or 0),
            "outputTokens": int(lht.get("totalOutputTokens") or 0),
            "verdict": lht.get("limitsCheckVerdict"),
            "staticBaselineScore": lsc.get("staticBaselineScore"),
            "liveModelScore": lsc.get("liveOllamaCalibratedScore"),
            "hybridScore": lsc.get("hybridCompositeScore"),
        },
        "rubricCoverage": _compute_rubric_coverage(dossier),
        "directoryBreakdown": list(cov.get("directoryBreakdown") or [])[:15],
    }


def extract_telemetry_brief(dossier: Dict[str, Any]) -> Dict[str, Any]:
    """Returns a compact per-repo telemetry summary for portfolio tables."""
    t = extract_scan_telemetry(dossier)
    f, tm, lc = t["files"], t["timings"], t["llmCoverage"]
    return {
        "evaluatedFiles": f["evaluatedFiles"],
        "totalRepoFiles": f["totalRepoFiles"],
        "staticCoveragePct": f["staticCoveragePct"],
        "totalKb": f["totalKb"],
        "totalLines": f["totalLinesScanned"],
        "llmFilesSent": lc["filesSentToLlm"],
        "llmBatchesExecuted": lc["batchesExecuted"],
        "llmTotalBatches": lc["totalBatchesAvailable"],
        "totalEndToEndMs": tm["totalEndToEndMs"],
    }


__all__ = ["extract_scan_telemetry", "extract_telemetry_brief"]
