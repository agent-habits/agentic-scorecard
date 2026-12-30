"""Honest scannable-vs-binary coverage classification, gap inventory & selective scan scope.

Separates scannable source/text/config files from binary media assets (PNG, ICO, WebP,
fonts, archives) and config-excluded paths so full scans honestly report 100% scannable
coverage while exposing exact per-directory & per-component LLM coverage gaps.
"""

from __future__ import annotations

import json
import os
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .repo_config import DEFAULT_IGNORE_DIRS, load_repo_config, should_exclude_relpath
from .scan_filters import (
    BINARY_ASSET_EXTS,
    SCANNABLE_EXACT_NAMES,
    SCANNABLE_TEXT_EXTS,
    classify_repo_file,
    path_matches_scope,
)


def _pct(part: int, total: int) -> float:
    return round((float(part) / float(total)) * 100.0, 1) if total > 0 else 100.0


def _pct_zero(part: int, total: int) -> float:
    return round((float(part) / float(total)) * 100.0, 1) if total > 0 else 0.0


def compute_repo_coverage_gaps(repo_root: Path, dossier: Dict[str, Any]) -> Dict[str, Any]:
    """Computes static scannable-vs-binary coverage and per-dir / per-component LLM batch gaps."""
    from .orchestrator import plan_llm_context_batches

    root = Path(repo_root).resolve()
    cfg = load_repo_config(root)
    ignore_dirs = set(DEFAULT_IGNORE_DIRS) | set(cfg["ignoreDirs"])
    exclude_paths = [] if cfg["isSelfRepo"] else cfg["excludePaths"]

    dir_map: Dict[str, Dict[str, int]] = {}
    bin_exts: Counter = Counter()
    unscanned_sample: List[str] = []
    tot = scannable = evaluated = binary = excluded = unscanned_text = 0

    for dirpath, dirs, filenames in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ignore_dirs and not d.endswith(".egg-info")]
        for fname in filenames:
            fpath = Path(dirpath) / fname
            rel = str(fpath.relative_to(root)).replace("\\", "/")
            top = rel.split("/")[0] if "/" in rel else "(root)"
            fsize = fpath.stat().st_size
            tot += 1
            b = dir_map.setdefault(top, {"totalFiles": 0, "scannableFiles": 0, "evaluatedFiles": 0, "binaryFiles": 0, "excludedFiles": 0, "totalBytes": 0})
            b["totalFiles"] += 1
            b["totalBytes"] += fsize
            if exclude_paths and should_exclude_relpath(rel, exclude_paths):
                excluded += 1
                b["excludedFiles"] += 1
                continue
            kind = classify_repo_file(fname)
            if kind == "binary":
                binary += 1
                b["binaryFiles"] += 1
                bin_exts[fpath.suffix.lower() or "(no-ext)"] += 1
            elif kind == "text":
                scannable += 1
                evaluated += 1
                b["scannableFiles"] += 1
                b["evaluatedFiles"] += 1
            else:
                unscanned_text += 1
                scannable += 1
                b["scannableFiles"] += 1
                if len(unscanned_sample) < 12:
                    unscanned_sample.append(rel)

    plan = plan_llm_context_batches(root)
    live = dossier.get("liveLlmEvaluation") if isinstance(dossier.get("liveLlmEvaluation"), dict) else {}
    covered_files = {str(fp).replace("\\", "/") for rev in (live.get("batchReviews") or []) if isinstance(rev, dict) for fp in (rev.get("filesEvaluated") or [])}
    batches = plan.get("batches") or []

    dir_llm: Dict[str, List[int]] = {}  # [total, covered]
    comp_defs = list((dossier.get("componentAudit") or {}).get("components") or [])
    comp_llm: Dict[str, List[int]] = {str(c.get("id") or c.get("path")): [0, 0] for c in comp_defs}
    llm_cov_batches = 0
    queued_files: set = set()
    for bt in batches:
        bt_files = [str(fp).replace("\\", "/") for fp in (bt.get("filePaths") or []) if fp]
        bt_set = set(bt_files)
        queued_files.update(bt_set)
        is_cov = bool(bt_set and bt_set.issubset(covered_files))
        if is_cov:
            llm_cov_batches += 1
        grp = str(bt.get("group") or "(root)")
        dl = dir_llm.setdefault(grp, [0, 0])
        dl[0] += 1
        if is_cov:
            dl[1] += 1
        for c in comp_defs:
            cid = str(c.get("id") or c.get("path"))
            cpath = str(c.get("path") or "")
            if cpath and any(path_matches_scope(fp, [cpath]) for fp in bt_set):
                comp_llm[cid][0] += 1
                if is_cov:
                    comp_llm[cid][1] += 1

    cov_q_files = len(queued_files & covered_files)
    directories = []
    for name, b in sorted(dir_map.items(), key=lambda kv: (-kv[1]["totalFiles"], kv[0])):
        lt, lc = dir_llm.get(name, [0, 0])
        directories.append({
            "directory": name, **b,
            "scannableCoveragePct": _pct(b["evaluatedFiles"], b["scannableFiles"]),
            "llmBatchesTotal": lt, "llmBatchesCovered": lc,
            "llmUncoveredBatches": max(0, lt - lc),
            "llmCoveragePct": _pct_zero(lc, lt),
        })

    components = []
    for c in comp_defs:
        cid = str(c.get("id") or c.get("path"))
        lt, lc = comp_llm.get(cid, [0, 0])
        components.append({
            "id": cid, "path": str(c.get("path") or ""), "maturity": str(c.get("maturity") or "unknown"),
            "score": c.get("score"), "llmBatchesTotal": lt, "llmBatchesCovered": lc,
            "llmUncoveredBatches": max(0, lt - lc), "llmCoveragePct": _pct_zero(lc, lt),
        })

    return {
        "repoName": root.name,
        "staticSummary": {
            "totalFiles": tot, "scannableFiles": scannable, "evaluatedFiles": evaluated,
            "binaryFiles": binary, "excludedFiles": excluded, "unscannedTextFiles": unscanned_text,
            "scannableCoveragePct": _pct(evaluated, scannable),
            "rawCoveragePct": _pct(evaluated, tot),
            "binaryBreakdown": dict(bin_exts.most_common(12)),
            "unscannedTextSample": unscanned_sample,
        },
        "llmSummary": {
            "totalBatches": len(batches), "coveredBatches": llm_cov_batches,
            "uncoveredBatches": max(0, len(batches) - llm_cov_batches),
            "llmBatchCoveragePct": _pct_zero(llm_cov_batches, len(batches)),
            "totalFilesQueued": len(queued_files), "coveredFiles": cov_q_files,
            "uncoveredFiles": max(0, len(queued_files) - cov_q_files),
            "llmFileCoveragePct": _pct_zero(cov_q_files, len(queued_files)),
        },
        "directories": directories,
        "components": components,
    }


def prepare_scoped_scan_overrides(target_root: Path, payload: Dict[str, Any], llm_ovr: Dict[str, Any]) -> Tuple[str, int | str, Dict[str, Any]]:
    """Resolves `scanScope`, `includePaths`, `maxBatches` (default `all`), and prior cached reviews."""
    scope = str(payload.get("scanScope") or "full").strip().lower()
    if scope not in ("full", "gaps", "selective"):
        scope = "full"
    raw_paths = payload.get("includePaths")
    if isinstance(raw_paths, str):
        inc = [p.strip() for p in raw_paths.split(",") if p.strip()]
    elif isinstance(raw_paths, list):
        inc = [str(p).strip() for p in raw_paths if str(p).strip()]
    else:
        inc = []
    raw_mb = payload.get("maxBatches")
    if raw_mb is None or str(raw_mb).strip() == "" or str(raw_mb).strip().lower() == "all":
        max_batches: int | str = "all"
    else:
        max_batches = max(1, int(raw_mb))
    out = dict(llm_ovr)
    out["scanScope"] = scope
    out["includePaths"] = inc
    out["onlyUncovered"] = (scope == "gaps")
    if scope in ("gaps", "selective"):
        rep = target_root / ".repo-scoring" / "reports" / f"{target_root.name}-feedback-report.json"
        if rep.is_file():
            try:
                prev = json.loads(rep.read_text(encoding="utf-8"))
                revs = ((prev.get("liveLlmEvaluation") or {}).get("batchReviews")) or []
                out["priorBatchReviews"] = [r for r in revs if isinstance(r, dict)]
            except (OSError, json.JSONDecodeError):
                out["priorBatchReviews"] = []
    return scope, max_batches, out


__all__ = [
    "BINARY_ASSET_EXTS", "SCANNABLE_EXACT_NAMES", "SCANNABLE_TEXT_EXTS",
    "classify_repo_file", "compute_repo_coverage_gaps", "path_matches_scope",
    "prepare_scoped_scan_overrides",
]
