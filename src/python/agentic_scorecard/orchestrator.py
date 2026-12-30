"""
Provider-Agnostic Token-Budgeted LLM Batch Orchestrator & Opinionated Configuration
Dials Engine.

Supports ANY local or remote model provider (`ollama-local`, `openai-compatible`
[OpenAI, vLLM, LM Studio, OpenRouter, Groq, Together, Azure], `anthropic`, `gemini`,
and `custom-http`) and treats model orchestration as an engineering art:
  - Groups files, scripts, and directories into token-budgeted batches
    (`by-directory`, `by-discipline`, or `by-criterion`) so models receive rich,
    focused code context rather than truncated dumps.
  - Exposes opinionated defaults (`DEFAULT_ORCHESTRATION_KNOBS`) that work with zero
    tuning while allowing full customization via `.env` and `repo-score.config.json`.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, List

from .probes import IGNORED_DIRS
from .repo_config import DEFAULT_DATA_DIRS, IGNORED_LOCKFILES, load_repo_config, should_exclude_relpath
from .scan_filters import SCANNABLE_EXACT_NAMES, SCANNABLE_TEXT_EXTS, path_matches_scope

SUPPORTED_PROVIDERS = (
    "ollama-local",
    "openai-compatible",
    "anthropic",
    "gemini",
    "custom-http",
)

_SYMBOL_RE = re.compile(r"^\s*(?:async\s+def|def|class|export\s+(?:default\s+)?(?:async\s+)?(?:function|const|class)|function)\s+[A-Za-z_]\w*")

DEFAULT_ORCHESTRATION_KNOBS: Dict[str, Any] = {
    "batchStrategy": "by-directory",       # by-directory | by-discipline | by-criterion
    "maxBatchChars": 16000,                # ~4,000 tokens per batch (safe for 8k-128k contexts)
    "maxChunkChars": 11000,                # Max chars per single whole-file or chunk unit (0 lines dropped!)
    "chunkOverlapLines": 20,               # Overlapping lines between consecutive chunks for continuity
    "maxFilesPerBatch": 8,                 # Max source units per model call
    "maxExcerptLinesPerFile": 0,           # 0 = zero-truncation full-file / overlapping chunking
    "temperature": 0.0,                    # Deterministic scoring (anti-drift)
    "maxTokens": 900,                      # Response token ceiling
    "numCtx": 8192,                        # Context window passed to local Ollama runners
    "timeoutSec": 45,                      # HTTP timeout per batch call
    "retryCount": 2,                       # Transient network retry budget
    "adversarialCrossCheck": True,         # Run secondary prosecutor check on < 9.5 scores
    "minimumPassScore": 9.0,               # S-Tier governance gate default
}


def _extract_symbol_outline(lines: List[str], limit: int = 24) -> List[str]:
    outline: List[str] = []
    for idx, line in enumerate(lines, start=1):
        if _SYMBOL_RE.match(line):
            outline.append(f"L{idx}: {line.strip()[:90]}")
            if len(outline) >= limit:
                break
    return outline


def _chunk_file_units(lines: List[str], rel: str, top_dir: str, max_chunk_chars: int, overlap: int) -> List[Dict[str, Any]]:
    """Splits a file into whole-file (if small) or overlapping contiguous line chunks (0 lines dropped)."""
    outline = _extract_symbol_outline(lines)
    full_txt = "\n".join(lines)
    if len(full_txt) <= max_chunk_chars or len(lines) <= 1:
        return [{"path": rel, "directory": top_dir, "totalLines": len(lines), "startLine": 1, "endLine": max(1, len(lines)), "chunkIndex": 0, "totalChunks": 1, "chunked": False, "headTruncated": False, "excerptChars": len(full_txt), "symbolOutline": outline, "content": full_txt}]

    raw_spans: List[tuple[int, int]] = []
    i, n = 0, len(lines)
    while i < n:
        cur: List[str] = []
        cur_chars = 0
        start = i
        while i < n:
            ln = lines[i]
            add = len(ln) + (1 if cur else 0)
            if cur and cur_chars + add > max_chunk_chars:
                break
            cur.append(ln)
            cur_chars += add
            i += 1
        end = i
        raw_spans.append((start, end))
        if end < n:
            next_i = max(start + 1, end - max(0, overlap))
            i = next_i

    tot = len(raw_spans)
    return [
        {
            "path": rel, "directory": top_dir, "totalLines": n, "startLine": s + 1, "endLine": e,
            "chunkIndex": idx, "totalChunks": tot, "chunked": True, "headTruncated": False,
            "excerptChars": len("\n".join(lines[s:e])), "symbolOutline": outline, "content": "\n".join(lines[s:e]),
        }
        for idx, (s, e) in enumerate(raw_spans)
    ]


def plan_llm_context_batches(
    target_dir: str | Path,
    strategy: str = "by-directory",
    max_batch_chars: int = 16000,
    max_files_per_batch: int = 8,
    max_excerpt_lines: int = 0,
    max_chunk_chars: int = 11000,
    chunk_overlap_lines: int = 20,
    include_paths: List[str] | None = None,
) -> Dict[str, Any]:
    """
    Groups 100% of repository source files into whole-file sibling batches or overlapping
    symbol-annotated chunks so ZERO lines are ever dropped (`linesDroppedCount == 0`).
    """
    root = Path(target_dir).resolve()
    cfg = load_repo_config(root)
    llm_cfg = cfg.get("llm") or {}
    if llm_cfg.get("maxChunkChars"):
        max_chunk_chars = int(llm_cfg["maxChunkChars"])
    if llm_cfg.get("chunkOverlapLines") is not None:
        chunk_overlap_lines = int(llm_cfg["chunkOverlapLines"])
    ignore_dirs = set(IGNORED_DIRS) | set(cfg["ignoreDirs"])
    exclude_paths = [] if cfg["isSelfRepo"] else cfg["excludePaths"]
    units: List[Dict[str, Any]] = []
    files_queued = 0
    chunked_large_files = 0
    skipped_excluded = 0

    for dirpath, dirs, filenames in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ignore_dirs and not d.endswith(".egg-info")]
        dpath = Path(dirpath)
        for fname in sorted(filenames):
            if fname in IGNORED_LOCKFILES or (fname not in SCANNABLE_EXACT_NAMES and not fname.lower().endswith(SCANNABLE_TEXT_EXTS)):
                continue
            fpath = dpath / fname
            rel = str(fpath.relative_to(root)).replace("\\", "/")
            if include_paths and not path_matches_scope(rel, include_paths):
                continue
            top_dir = rel.split("/")[0] if "/" in rel else "(root)"
            if rel.startswith(("reports/", "docs/site/")) or (not cfg["isSelfRepo"] and top_dir in DEFAULT_DATA_DIRS) or (exclude_paths and should_exclude_relpath(rel, exclude_paths)):
                skipped_excluded += 1
                continue
            lines = fpath.read_text(encoding="utf-8", errors="ignore").splitlines()
            files_queued += 1
            file_units = _chunk_file_units(lines, rel, top_dir, max_chunk_chars=max_chunk_chars, overlap=chunk_overlap_lines)
            if len(file_units) > 1:
                chunked_large_files += 1
            units.extend(file_units)

    batches: List[Dict[str, Any]] = []

    def _pack(group_name: str, items: List[Dict[str, Any]]) -> None:
        current: List[Dict[str, Any]] = []
        cur_chars = 0
        for it in items:
            if current and (len(current) >= max_files_per_batch or cur_chars + it["excerptChars"] > max_batch_chars):
                batches.append({"batchId": f"batch-{len(batches) + 1:02d}", "group": group_name, "files": current, "totalChars": cur_chars})
                current, cur_chars = [], 0
            current.append(it)
            cur_chars += it["excerptChars"]
        if current:
            batches.append({"batchId": f"batch-{len(batches) + 1:02d}", "group": group_name, "files": current, "totalChars": cur_chars})

    if strategy == "by-directory":
        grouped: Dict[str, List[Dict[str, Any]]] = {}
        for item in units:
            grouped.setdefault(item["directory"], []).append(item)
        for dname, items in sorted(grouped.items()):
            _pack(dname, items)
    else:
        _pack(strategy, units)

    return {
        "strategy": strategy,
        "maxBatchChars": max_batch_chars,
        "maxChunkChars": max_chunk_chars,
        "chunkOverlapLines": chunk_overlap_lines,
        "maxFilesPerBatch": max_files_per_batch,
        "maxExcerptLinesPerFile": max_excerpt_lines,
        "totalFilesQueued": files_queued,
        "wholeFilesCount": files_queued - chunked_large_files,
        "chunkedLargeFilesCount": chunked_large_files,
        "totalUnitsQueued": len(units),
        "skippedExcludedCount": skipped_excluded,
        "truncatedFilesCount": 0,
        "linesDroppedCount": 0,
        "totalBatches": len(batches),
        "batches": [
            {
                "batchId": b["batchId"],
                "group": b["group"],
                "fileCount": len(b["files"]),
                "totalChars": b["totalChars"],
                "truncatedFiles": 0,
                "filePaths": list(dict.fromkeys(f["path"] for f in b["files"])),
                "units": [
                    {
                        "file": f["path"],
                        "totalLines": f["totalLines"],
                        "startLine": f["startLine"],
                        "endLine": f["endLine"],
                        "chunkIndex": f["chunkIndex"],
                        "totalChunks": f["totalChunks"],
                        "chunked": f["chunked"],
                        "symbolOutline": f["symbolOutline"],
                        "content": f["content"],
                    }
                    for f in b["files"]
                ],
            }
            for b in batches
        ],
    }


def build_provider_envelope(
    provider: str,
    model: str,
    base_url: str,
    system_prompt: str,
    user_payload: str,
    knobs: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """
    Formats a provider-agnostic HTTP request envelope for local or remote model servers:
    `ollama-local`, `openai-compatible` (OpenAI/vLLM/LM Studio/OpenRouter/Groq), `anthropic`, `gemini`, `custom-http`.
    """
    cfg = {**DEFAULT_ORCHESTRATION_KNOBS, **(knobs or {})}
    if provider not in SUPPORTED_PROVIDERS:
        raise ValueError(f"Unsupported provider '{provider}'. Supported: {SUPPORTED_PROVIDERS}")

    if provider == "anthropic":
        return {
            "provider": provider,
            "url": base_url or "https://api.anthropic.com/v1/messages",
            "body": {"model": model, "max_tokens": cfg["maxTokens"], "temperature": cfg["temperature"], "system": system_prompt, "messages": [{"role": "user", "content": user_payload}]},
        }
    if provider == "gemini":
        return {
            "provider": provider,
            "url": base_url or f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            "body": {"contents": [{"parts": [{"text": f"{system_prompt}\n\n{user_payload}"}]}], "generationConfig": {"temperature": cfg["temperature"], "maxOutputTokens": cfg["maxTokens"], "responseMimeType": "application/json"}},
        }
    if provider == "ollama-local" and "/api/chat" in (base_url or ""):
        return {
            "provider": provider,
            "url": base_url,
            "body": {"model": model, "stream": False, "format": "json", "options": {"temperature": cfg["temperature"], "num_ctx": int(cfg.get("numCtx", 8192))}, "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_payload}]},
        }
    return {
        "provider": provider,
        "url": base_url or "https://api.openai.com/v1/chat/completions",
        "body": {"model": model, "temperature": cfg["temperature"], "max_tokens": cfg["maxTokens"], "response_format": {"type": "json_object"}, "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_payload}]},
    }
