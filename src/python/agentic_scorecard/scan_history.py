"""Scan history aggregator & 3-tier progressive telemetry extractor for Portal API v1.

Persists compact run telemetry (phase timings, models, iterations, tokenomics, and top
findings) into SQLite `runs.summary_json` and aggregates longitudinal cross-repo scan
history with run-over-run score/discipline/criterion deltas.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .finding_explainer import CLEAN_CRITERION_TITLES
from .findings import normalize_repo_findings
from .findings_query import select_top_next_actions
from .portal_telemetry import extract_scan_telemetry
from .repo_config import ensure_repo_scoring_workspace


def _round_delta(curr: Optional[float], prev: Optional[float]) -> Optional[float]:
    return round(float(curr) - float(prev), 2) if (curr is not None and prev is not None) else None


def _eff_score(row: Dict[str, Any]) -> Optional[float]:
    val = row.get("hybridScore") if row.get("hybridScore") is not None else row.get("staticScore")
    return round(float(val), 2) if val is not None else None


def _compact_finding(f: Dict[str, Any]) -> Dict[str, Any]:
    ps = f.get("plainSummary") if isinstance(f.get("plainSummary"), dict) else {}
    return {
        "id": f.get("id"), "title": ps.get("headline") or f.get("title") or f.get("ruleId"),
        "severity": f.get("severity"), "valueBand": f.get("valueBand"), "valueLabel": f.get("valueLabel"),
        "effortLabel": f.get("effortLabel"), "scoreDelta": f.get("scoreDelta"),
        "estimatedGain": f.get("estimatedGain"), "roiScore": f.get("roiScore"),
    }


def _top_findings_from_dossier(slug: str, dossier: Dict[str, Any], limit: int = 5) -> List[Dict[str, Any]]:
    return [_compact_finding(f) for f in select_top_next_actions(normalize_repo_findings(slug, dossier), limit=limit)["items"]]


def build_run_telemetry_summary(dossier: Dict[str, Any]) -> Dict[str, Any]:
    """Builds a compact JSON-safe telemetry snapshot stored in `runs.summary_json`."""
    comp_sum = ((dossier.get("comprehensiveReport") or dossier).get("summary") or {})
    live = dossier.get("liveLlmEvaluation") if isinstance(dossier.get("liveLlmEvaluation"), dict) else {}
    lht, lsc = live.get("llmHealthTelemetry") or {}, live.get("scores") or {}
    tel = extract_scan_telemetry(dossier)
    files, timings, llm, rub = tel["files"], tel["timings"], tel["llmCoverage"], tel["rubricCoverage"]
    static_sc = float(comp_sum["finalScore"]) if comp_sum.get("finalScore") is not None else None
    live_sc = float(lsc["liveOllamaCalibratedScore"]) if lsc.get("liveOllamaCalibratedScore") is not None else None
    hybrid_sc = float(lsc["hybridCompositeScore"]) if lsc.get("hybridCompositeScore") is not None else static_sc
    has_ai = bool(llm["enabled"])
    p_tok, o_tok = int(llm["promptTokens"] or 0), int(llm["outputTokens"] or 0)
    slug = str(dossier.get("repoName") or Path(str(dossier.get("targetRepo") or ".")).name)
    reviews = [
        {
            "batchId": b.get("batchId"), "group": b.get("group"), "score": b.get("calibratedBatchScore"),
            "verdict": (b.get("adversarialProsecutor") or {}).get("verdict") or (b.get("arbiter") or {}).get("verdict"),
            "filesCount": len(b.get("filesEvaluated") or []), "inferenceMs": b.get("inferenceMs"),
            "proposedChange": (b.get("primaryChair") or {}).get("proposedChange"),
        }
        for b in (live.get("batchReviews") or [])[:6] if isinstance(b, dict)
    ]
    return {
        "static": static_sc, "live": live_sc, "hybrid": hybrid_sc,
        "verdict": str(comp_sum.get("gateAction") or comp_sum.get("tierLabel") or "EVALUATED"),
        "mode": "live-ollama" if has_ai else "static",
        "durationMs": timings["totalEndToEndMs"], "staticPipelineMs": timings["staticPipelineMs"], "liveLlmMs": timings["liveLlmMs"],
        "timings": {k: timings[k] for k in ("fileDiscoveryMs", "probesMs", "staticAnalyzersMs", "astLintMs", "rollupMs", "staticPipelineMs", "liveLlmMs", "totalEndToEndMs", "filesPerSec", "peakMemoryKb")},
        "models": {
            "provider": llm["provider"] if has_ai else None, "primaryModel": llm["primaryModel"] if has_ai else None,
            "adversarialModel": llm["adversarialModel"] if has_ai else None, "arbiterModel": llm["arbiterModel"] if has_ai else None,
            "debateMode": live.get("debateMode") if has_ai else None,
        },
        "iterations": {
            "batchesExecuted": int(llm["batchesExecuted"] or 0), "totalBatchesAvailable": int(llm["totalBatchesAvailable"] or 0),
            "filesSentToLlm": int(llm["filesSentToLlm"] or 0), "totalFilesQueued": int(llm["totalFilesQueued"] or 0),
            "filesScanned": int(files["evaluatedFiles"] or 0), "totalRepoFiles": int(files["totalRepoFiles"] or 0),
            "staticCoveragePct": float(files["staticCoveragePct"] or 0.0), "linesScanned": int(files["totalLinesScanned"] or 0),
            "chunksScanned": int(files["totalChunks"] or 0), "chunksCached": int(files["chunksCached"] or 0),
            "chunksFresh": int(files["chunksFresh"] or 0), "criteriaEvaluated": int(rub["criteriaEvaluated"] or 0),
            "disciplinesCount": int(rub["disciplinesCount"] or 0), "gatekeepersFailed": int(rub["gatekeepersFailed"] or 0),
        },
        "tokenomics": {
            "promptTokens": p_tok, "outputTokens": o_tok, "totalTokens": p_tok + o_tok,
            "maxPromptTokensInBatch": int(lht.get("maxPromptTokensInBatch") or 0),
            "configuredNumCtx": int(lht.get("configuredNumCtx") or 0),
            "limitsCheckVerdict": lht.get("limitsCheckVerdict"), "estimatedCostUsd": 0.0,
        },
        "topFindings": _top_findings_from_dossier(slug, dossier, limit=5),
        "batchReviews": reviews,
    }


def _parse_summary(raw: Any) -> Dict[str, Any]:
    if isinstance(raw, dict): return raw
    if not raw: return {}
    try:
        parsed = json.loads(str(raw))
        return parsed if isinstance(parsed, dict) else {}
    except (TypeError, ValueError, json.JSONDecodeError):
        return {}


def _open_ro_runs(db_path: Path) -> Tuple[List[Dict[str, Any]], Dict[str, Dict[str, float]]]:
    if not db_path.is_file():
        return [], {}
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute("SELECT rowid AS _rid, * FROM runs WHERE status = 'COMPLETED' ORDER BY rowid ASC").fetchall()
        d_rows = conn.execute("SELECT run_id, discipline_id, score FROM discipline_scores").fetchall()
    except sqlite3.Error:
        return [], {}
    finally:
        conn.close()
    disc_map: Dict[str, Dict[str, float]] = {}
    for dr in d_rows:
        disc_map.setdefault(str(dr["run_id"]), {})[str(dr["discipline_id"])] = float(dr["score"])
    out: List[Dict[str, Any]] = []
    for r in rows:
        keys = set(r.keys())
        out.append({
            "rowid": int(r["_rid"]), "runId": str(r["run_id"]), "branch": r["branch"], "commitSha": r["commit_sha"],
            "profile": r["profile"], "scanStrategy": r["scan_strategy"], "staticScore": r["static_score"],
            "liveScore": r["live_score"], "hybridScore": r["hybrid_score"], "tier": r["tier"], "verdict": r["verdict"],
            "filesScanned": int(r["files_scanned"] or 0), "chunksScanned": int(r["chunks_scanned"] or 0),
            "createdAt": str(r["created_at"] or ""),
            "rubricVersion": r["rubric_version"] if "rubric_version" in keys else None,
            "summary": _parse_summary(r["summary_json"] if "summary_json" in keys else None),
        })
    return out, disc_map


def _discipline_deltas(curr: Dict[str, float], prev: Dict[str, float]) -> List[Dict[str, Any]]:
    items = [
        {"disciplineId": did, "prev": round(prev[did], 2), "curr": round(curr[did], 2), "delta": round(curr[did] - prev[did], 2)}
        for did in sorted(set(curr) & set(prev)) if abs(curr[did] - prev[did]) >= 0.01
    ]
    items.sort(key=lambda x: (-abs(x["delta"]), x["disciplineId"]))
    return items


def _enrich_run_row(slug: str, r: Dict[str, Any], prev: Optional[Dict[str, Any]], curr_d: Dict[str, float], prev_d: Dict[str, float], dossier: Dict[str, Any]) -> Dict[str, Any]:
    s = dict(r["summary"])
    if not s.get("timings") and dossier.get("sqliteRunId") == r["runId"]:
        s = {**s, **build_run_telemetry_summary(dossier)}
    mode = "live-ollama" if (r["liveScore"] is not None or s.get("mode") == "live-ollama") else "static"
    eff, prev_eff = _eff_score(r), (_eff_score(prev) if prev else None)
    d_deltas = _discipline_deltas(curr_d, prev_d) if prev else []
    models, tok, iters = s.get("models") or {}, s.get("tokenomics") or {}, s.get("iterations") or {}
    return {
        "_rowid": r["rowid"], "runId": r["runId"], "repo": slug, "branch": r["branch"], "commitSha": r["commitSha"],
        "profile": r["profile"] or "comprehensive", "scanStrategy": r["scanStrategy"], "mode": mode,
        "tier": r["tier"], "verdict": r["verdict"], "createdAt": r["createdAt"], "rubricVersion": r["rubricVersion"],
        "staticScore": round(float(r["staticScore"]), 2) if r["staticScore"] is not None else None,
        "liveScore": round(float(r["liveScore"]), 2) if r["liveScore"] is not None else None,
        "hybridScore": eff, "prevRunId": prev["runId"] if prev else None, "prevScore": prev_eff,
        "scoreDelta": _round_delta(eff, prev_eff),
        "staticDelta": _round_delta(r["staticScore"], prev["staticScore"]) if prev else None,
        "liveDelta": _round_delta(r["liveScore"], prev["liveScore"]) if prev else None,
        "disciplineDeltas": d_deltas[:8],
        "improvedDisciplinesCount": sum(1 for x in d_deltas if x["delta"] > 0),
        "regressedDisciplinesCount": sum(1 for x in d_deltas if x["delta"] < 0),
        "durationMs": float(s["durationMs"]) if s.get("durationMs") is not None else None,
        "staticPipelineMs": float(s["staticPipelineMs"]) if s.get("staticPipelineMs") is not None else None,
        "liveLlmMs": float(s["liveLlmMs"]) if s.get("liveLlmMs") is not None else None,
        "hasRichTelemetry": bool(s.get("timings")), "models": models,
        "iterations": {
            "batchesExecuted": int(iters.get("batchesExecuted") or 0), "totalBatchesAvailable": int(iters.get("totalBatchesAvailable") or 0),
            "filesSentToLlm": int(iters.get("filesSentToLlm") or 0), "totalFilesQueued": int(iters.get("totalFilesQueued") or 0),
            "filesScanned": int(iters.get("filesScanned") or r["filesScanned"]), "totalRepoFiles": int(iters.get("totalRepoFiles") or 0),
            "staticCoveragePct": float(iters.get("staticCoveragePct") or 0.0), "linesScanned": int(iters.get("linesScanned") or 0),
            "chunksScanned": int(iters.get("chunksScanned") or r["chunksScanned"]), "chunksCached": int(iters.get("chunksCached") or 0),
            "chunksFresh": int(iters.get("chunksFresh") or 0), "criteriaEvaluated": int(iters.get("criteriaEvaluated") or 0),
            "disciplinesCount": int(iters.get("disciplinesCount") or len(curr_d)), "gatekeepersFailed": int(iters.get("gatekeepersFailed") or 0),
        },
        "tokenomics": {
            "promptTokens": int(tok.get("promptTokens") or 0), "outputTokens": int(tok.get("outputTokens") or 0),
            "totalTokens": int(tok.get("totalTokens") or 0), "maxPromptTokensInBatch": int(tok.get("maxPromptTokensInBatch") or 0),
            "configuredNumCtx": int(tok.get("configuredNumCtx") or 0), "limitsCheckVerdict": tok.get("limitsCheckVerdict"),
            "estimatedCostUsd": float(tok.get("estimatedCostUsd") or 0.0),
        },
        "topFindings": list(s.get("topFindings") or [])[:5], "_summary": s,
    }


def collect_scan_history(entries: List[Dict[str, Any]], *, repo: Optional[str] = None, mode: Optional[str] = None, limit: int = 60) -> Dict[str, Any]:
    """Aggregates chronological run history across tracked repos with per-run deltas & KPIs."""
    runs: List[Dict[str, Any]] = []
    for entry in entries:
        dossier = entry["dossier"]
        slug = str(entry.get("slug") or dossier.get("repoName") or entry["root"].name)
        if repo and slug != repo:
            continue
        raw_runs, disc_map = _open_ro_runs(Path(ensure_repo_scoring_workspace(entry["root"])["dbPath"]))
        for i, r in enumerate(raw_runs):
            prev = raw_runs[i - 1] if i > 0 else None
            enriched = _enrich_run_row(slug, r, prev, disc_map.get(r["runId"], {}), disc_map.get(prev["runId"], {}) if prev else {}, dossier)
            enriched.pop("_summary", None)
            if not mode or enriched["mode"] == mode:
                runs.append(enriched)
    runs.sort(key=lambda x: (x["createdAt"], x["_rowid"]), reverse=True)
    for r in runs:
        r.pop("_rowid", None)
    durs = [r["durationMs"] for r in runs if r["durationMs"] is not None]
    models_seen = sorted({str(m) for r in runs for m in (r["models"].get("primaryModel"), r["models"].get("adversarialModel"), r["models"].get("arbiterModel")) if m})
    p_tok = sum(r["tokenomics"]["promptTokens"] for r in runs)
    o_tok = sum(r["tokenomics"]["outputTokens"] for r in runs)
    return {
        "summary": {
            "totalRuns": len(runs), "aiRunsCount": sum(1 for r in runs if r["mode"] == "live-ollama"),
            "staticRunsCount": sum(1 for r in runs if r["mode"] == "static"),
            "totalPromptTokens": p_tok, "totalOutputTokens": o_tok, "totalTokens": p_tok + o_tok,
            "avgDurationMs": round(sum(durs) / len(durs), 1) if durs else None, "modelsObserved": models_seen,
        },
        "total": len(runs), "runs": runs[:max(1, min(200, int(limit)))],
    }


def get_scan_run_detail(entry: Dict[str, Any], run_id: str) -> Optional[Dict[str, Any]]:
    """Returns 3-tier progressive detail (`overview`, `changes`, `topFindings`, `telemetry`)."""
    dossier = entry["dossier"]
    slug = str(entry.get("slug") or dossier.get("repoName") or entry["root"].name)
    db_path = Path(ensure_repo_scoring_workspace(entry["root"])["dbPath"])
    raw_runs, disc_map = _open_ro_runs(db_path)
    idx = next((i for i, r in enumerate(raw_runs) if r["runId"] == run_id), None)
    if idx is None:
        return None
    r, prev = raw_runs[idx], (raw_runs[idx - 1] if idx > 0 else None)
    enriched = _enrich_run_row(slug, r, prev, disc_map.get(r["runId"], {}), disc_map.get(prev["runId"], {}) if prev else {}, dossier)
    s = enriched.pop("_summary", {})
    enriched.pop("_rowid", None)
    improved, regressed = [], []
    if prev and db_path.is_file():
        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        try:
            cur_c = {str(x["criterion_id"]): (float(x["score"]), str(x["discipline_id"] or "")) for x in conn.execute("SELECT criterion_id, discipline_id, score FROM criterion_scores WHERE run_id = ?", (r["runId"],)).fetchall()}
            prv_c = {str(x["criterion_id"]): float(x["score"]) for x in conn.execute("SELECT criterion_id, score FROM criterion_scores WHERE run_id = ?", (prev["runId"],)).fetchall()}
        finally:
            conn.close()
        for cid, (sc, did) in cur_c.items():
            if cid in prv_c and abs(sc - prv_c[cid]) >= 0.01:
                delta = round(sc - prv_c[cid], 2)
                (improved if delta > 0 else regressed).append({"criterionId": cid, "title": CLEAN_CRITERION_TITLES.get(cid, cid), "disciplineId": did, "prev": round(prv_c[cid], 2), "curr": round(sc, 2), "delta": delta})
        improved.sort(key=lambda x: (-x["delta"], x["criterionId"]))
        regressed.sort(key=lambda x: (x["delta"], x["criterionId"]))
    top_fnds = enriched["topFindings"]
    src = "run-snapshot" if top_fnds else "none"
    if not top_fnds and idx == len(raw_runs) - 1:
        top_fnds = _top_findings_from_dossier(slug, dossier, limit=5)
        src = "latest-dossier" if top_fnds else "none"
    return {
        "overview": enriched,
        "changes": {
            "prevRunId": enriched["prevRunId"], "prevScore": enriched["prevScore"], "scoreDelta": enriched["scoreDelta"],
            "staticDelta": enriched["staticDelta"], "liveDelta": enriched["liveDelta"], "disciplineDeltas": enriched["disciplineDeltas"],
            "improvedCriteria": improved[:15], "regressedCriteria": regressed[:15],
        },
        "topFindings": top_fnds, "findingsSource": src,
        "telemetry": {
            "timings": s.get("timings") or {}, "iterations": enriched["iterations"], "tokenomics": enriched["tokenomics"],
            "models": enriched["models"], "batchReviews": list(s.get("batchReviews") or [])[:8], "hasRichTelemetry": enriched["hasRichTelemetry"],
        },
    }


__all__ = ["build_run_telemetry_summary", "collect_scan_history", "get_scan_run_detail"]
