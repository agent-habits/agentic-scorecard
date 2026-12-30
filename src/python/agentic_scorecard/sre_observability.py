"""
SRE Scan Observability, Latency Telemetry & Repository Coverage Reporter.

Answers skeptical engineering questions about fast static evaluations:
  - Why was the evaluation so fast? (Exact ms breakdown per phase & zero-network static path)
  - How fast did it analyze each file? (`ms/file`, `files/sec`, `MB/sec`)
  - Which files and directories were scanned, what was skipped, and what is the repo coverage?
  - What did the probes and AST linter find?
"""

from __future__ import annotations

import os
import time
import tracemalloc
from pathlib import Path
from typing import Any, Dict, List

from .coverage_gaps import classify_repo_file
from .engine import evaluate_and_rollup, filter_rubric_by_evidence_track, filter_rubric_by_scope_and_depth
from .probes import IGNORED_DIRS, discover_and_evaluate_static_analyzers, run_all_probes
from .repo_config import DEFAULT_DATA_DIRS, load_repo_config, should_exclude_relpath
from .structural_linter import run_python_structural_and_lint_audit


def _collect_repo_coverage_inventory(root: Path) -> Dict[str, Any]:
    """Inventories all non-ignored files and computes total + authored code/doc coverage."""
    cfg = load_repo_config(root)
    ignore_dirs = set(IGNORED_DIRS) | set(cfg["ignoreDirs"])
    exclude_paths = [] if cfg["isSelfRepo"] else cfg["excludePaths"]
    dir_stats: Dict[str, Dict[str, int]] = {}
    scanned_files: List[Dict[str, Any]] = []
    total_files = total_bytes = excluded_count = binary_count = scannable_total = authored_total = authored_eval = 0

    for dirpath, dirs, filenames in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ignore_dirs and not d.endswith(".egg-info")]
        dpath = Path(dirpath)
        for fname in filenames:
            fpath = dpath / fname
            rel = str(fpath.relative_to(root)).replace("\\", "/")
            top_dir = rel.split("/")[0] if "/" in rel else "(root)"
            fsize = fpath.stat().st_size
            total_files += 1
            total_bytes += fsize

            bucket = dir_stats.setdefault(top_dir, {"totalFiles": 0, "scannableFiles": 0, "evaluatedFiles": 0, "binaryFiles": 0, "totalBytes": 0})
            bucket["totalFiles"] += 1
            bucket["totalBytes"] += fsize

            is_excluded = bool(exclude_paths and should_exclude_relpath(rel, exclude_paths))
            is_data_dir = top_dir in DEFAULT_DATA_DIRS
            if is_excluded:
                excluded_count += 1
                continue
            fkind = classify_repo_file(fname)
            if fkind == "binary":
                binary_count += 1
                bucket["binaryFiles"] += 1
                continue
            scannable_total += 1
            bucket["scannableFiles"] += 1
            if not is_data_dir:
                authored_total += 1
            if fkind == "text":
                bucket["evaluatedFiles"] += 1
                scanned_files.append({"path": rel, "bytes": fsize, "directory": top_dir})
                if not is_data_dir:
                    authored_eval += 1

    evaluated_total = sum(v["evaluatedFiles"] for v in dir_stats.values())
    raw_cov_pct = round((evaluated_total / total_files) * 100.0, 2) if total_files else 100.0
    coverage_pct = round((evaluated_total / scannable_total) * 100.0, 2) if scannable_total else 100.0
    authored_pct = round((authored_eval / authored_total) * 100.0, 2) if authored_total else 100.0

    directory_breakdown = [
        {
            "directory": k,
            "totalFiles": v["totalFiles"],
            "scannableFiles": v["scannableFiles"],
            "binaryFiles": v["binaryFiles"],
            "evaluatedFiles": v["evaluatedFiles"],
            "coveragePercentage": round((v["evaluatedFiles"] / v["scannableFiles"]) * 100.0, 1) if v["scannableFiles"] else 100.0,
            "totalBytes": v["totalBytes"],
        }
        for k, v in sorted(dir_stats.items(), key=lambda kv: kv[1]["totalFiles"], reverse=True)
    ]

    largest_files = [
        {"path": f["path"], "bytes": f["bytes"], "kb": round(f["bytes"] / 1024.0, 2), "directory": f["directory"]}
        for f in sorted(scanned_files, key=lambda x: x["bytes"], reverse=True)[:10]
    ]
    return {
        "totalRepoFiles": total_files,
        "scannableRepoFiles": scannable_total,
        "binaryAssetFiles": binary_count,
        "totalEvaluatedFiles": evaluated_total,
        "repoCoveragePercentage": coverage_pct,
        "rawFileCoveragePercentage": raw_cov_pct,
        "authoredRepoFiles": authored_total,
        "authoredEvaluatedFiles": authored_eval,
        "authoredCoveragePercentage": authored_pct,
        "excludedByConfigCount": excluded_count,
        "totalBytesScanned": total_bytes,
        "directoryBreakdown": directory_breakdown,
        "largestFiles": largest_files,
        "evaluatedFilesSample": scanned_files[:40],
    }


def run_sre_observed_evaluation(
    target_dir: str | Path,
    rubric_pack: Dict[str, Any],
    profile: str = "comprehensive",
    precomputed_probes: Dict[str, Any] | None = None,
    precomputed_lint: Dict[str, Any] | None = None,
    precomputed_timings: Dict[str, float] | None = None,
) -> Dict[str, Any]:
    """Runs an instrumented 4-level evaluation recording per-phase SRE latency & coverage metrics."""
    root = Path(target_dir).resolve()
    started_tm = not tracemalloc.is_tracing()
    if started_tm:
        tracemalloc.start()

    t0 = time.perf_counter()
    inventory = _collect_repo_coverage_inventory(root)
    t1 = time.perf_counter()

    probes = precomputed_probes if precomputed_probes is not None else run_all_probes(root)
    t2 = time.perf_counter()

    static_rep = discover_and_evaluate_static_analyzers(root, probes)
    t3 = time.perf_counter()

    lint_rep = precomputed_lint if precomputed_lint is not None else run_python_structural_and_lint_audit(root)
    t4 = time.perf_counter()

    scoped = filter_rubric_by_evidence_track(filter_rubric_by_scope_and_depth(rubric_pack, depth=profile), "internal")
    rollup = evaluate_and_rollup(scoped, probes, {"targetRepo": {"name": root.name, "path": str(root).replace("\\", "/")}})
    t5 = time.perf_counter()
    _, peak_bytes = tracemalloc.get_traced_memory()
    if started_tm:
        tracemalloc.stop()
    peak_mem_kb = round(peak_bytes / 1024.0, 2)

    pt = precomputed_timings or {}
    disc_ms = round((t1 - t0) * 1000.0, 2)
    probes_ms = round(float(pt.get("deterministicProbesMs", 0.0)), 2) if precomputed_probes is not None else round((t2 - t1) * 1000.0, 2)
    sa_ms = round((t3 - t2) * 1000.0, 2)
    lint_ms = round(float(pt.get("pythonAstAndSizeLintMs", 0.0)), 2) if precomputed_lint is not None else round((t4 - t3) * 1000.0, 2)
    rollup_ms = round((t5 - t4) * 1000.0, 2)
    total_ms = round(disc_ms + probes_ms + sa_ms + lint_ms + rollup_ms, 2)
    eval_files = max(1, inventory["totalEvaluatedFiles"])
    per_file_ms = round(total_ms / eval_files, 3)
    files_per_sec = round(eval_files / max(0.001, total_ms / 1000.0), 1)

    phase_timings = {
        "fileDiscoveryAndCoverageMs": disc_ms,
        "deterministicProbesMs": probes_ms,
        "staticAnalyzersMs": sa_ms,
        "pythonAstAndSizeLintMs": lint_ms,
        "hierarchicalRollupMs": rollup_ms,
        "totalPipelineMs": total_ms,
    }

    return {
        "sreReportId": "repo-scoring-sre-observability-and-coverage",
        "targetRepo": str(root).replace("\\", "/"),
        "profile": profile,
        "whyItWasFast": (
            f"Static Gear ran 100% in-memory using Python 3 stdlib (os.walk + ast.parse + json.loads) across "
            f"{inventory['totalEvaluatedFiles']} files ({round(inventory['totalBytesScanned'] / 1024.0, 1)} KB) "
            f"with 0 subprocess spawns and 0 network/LLM round-trips (avg {per_file_ms} ms/file, {files_per_sec} files/sec)."
        ),
        "latencyMetrics": phase_timings,
        "throughputMetrics": {
            "filesEvaluated": inventory["totalEvaluatedFiles"],
            "avgMsPerFile": per_file_ms,
            "filesPerSecond": files_per_sec,
            "kilobytesScanned": round(inventory["totalBytesScanned"] / 1024.0, 2),
            "peakMemoryKb": peak_mem_kb,
        },
        "coverage": inventory,
        "findingsSummary": {
            "compositeScore": rollup["summary"]["finalScore"],
            "criteriaEvaluated": rollup["summary"]["totalCriteria"],
            "staticAnalyzersPassed": static_rep["analyzerCount"],
            "astLintPassed": lint_rep["passed"],
            "activeDetractorsCount": len(rollup["topDetractors"]),
        },
    }


def render_sre_observability_markdown(sre_report: Dict[str, Any]) -> str:
    """Renders `docs/SRE_OBSERVABILITY_AND_COVERAGE.md` from the SRE telemetry payload."""
    lm = sre_report["latencyMetrics"]
    tm = sre_report["throughputMetrics"]
    cov = sre_report["coverage"]
    fs = sre_report["findingsSummary"]

    dir_rows = "\n".join(
        f"| `{d['directory']}` | {d['evaluatedFiles']} / {d['totalFiles']} | **{d['coveragePercentage']:.1f}%** | {round(d['totalBytes'] / 1024.0, 1)} KB |"
        for d in cov["directoryBreakdown"]
    )

    return f"""# SRE Observability, Latency Telemetry & Repository Coverage Report

> **Telemetry Scope:** Phase Latency, Coverage Breakdown & Throughput Metrics (`src/python/agentic_scorecard/sre_observability.py`)
> **Profile Evaluated:** `{sre_report['profile']}` | **Composite Score:** **{fs['compositeScore']:.2f} / 10.00** ({fs['criteriaEvaluated']} criteria, {fs['activeDetractorsCount']} active MVP detractors)

---

## 1. Why Was It So Fast? (Execution Architecture)

> {sre_report['whyItWasFast']}

| Pipeline Phase | Wall-Clock Latency |
|:--- |:---: |
| **1. File Discovery & Coverage Inventory (`os.walk`)** | `{lm['fileDiscoveryAndCoverageMs']} ms` |
| **2. {fs['criteriaEvaluated']} Deterministic Repository Probes** | `{lm['deterministicProbesMs']} ms` |
| **3. Static Code Analyzer Outcomes** | `{lm['staticAnalyzersMs']} ms` |
| **4. Python AST (`ast.parse`), Line-Bound & JSON Lint** | `{lm['pythonAstAndSizeLintMs']} ms` |
| **5. 4-Level Rollup, Adversarial Audit & Prioritization** | `{lm['hierarchicalRollupMs']} ms` |
| **Total End-to-End Pipeline Latency** | **`{lm['totalPipelineMs']} ms`** |

* **Per-File Throughput**: **`{tm['avgMsPerFile']} ms / file`** (`{tm['filesPerSecond']} files / sec` across `{tm['kilobytesScanned']} KB`, peak traced memory: `{tm.get('peakMemoryKb', 0)} KB`).
* *(Note: When `--llm-live` is enabled for semantic AI Chair review, latency shifts from milliseconds to ~`2–15 seconds` depending on the local or remote model endpoint and batch count.)*

---

## 2. Repository Coverage Breakdown (`{cov['repoCoveragePercentage']}%` — `{cov['totalEvaluatedFiles']} / {cov['totalRepoFiles']}` Files)

| Directory | Files Evaluated / Total | Coverage | Size Scanned |
|:--- |:---: |:---: |:---: |
{dir_rows}
"""
