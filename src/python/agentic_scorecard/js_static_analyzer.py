"""
Pure-Python JS/TS ESM Complexity, Import-Cycle & Zero-CDN Purity Analyzer.

Provides zero-dependency static analysis complementing Python AST checks:
  1. `analyze_js_esm_complexity_and_cycles` — scans `.js/.mjs/.ts/.tsx` modules for
     relative ESM import cycles (DFS) and estimated per-function McCabe complexity.
  2. `scan_static_external_cdn_links` — scans `.html/.css` runtime tags (`<script src>`,
     stylesheet/preload/icon/preconnect `<link href>`, CSS `@import`/`url()`) for
     external HTTP(S) CDN dependencies while ignoring `<a href>`, `<meta>`, and comments.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from .repo_config import DEFAULT_IGNORE_DIRS, is_self_repo, load_repo_config, should_exclude_relpath

_JS_EXTS = (".js", ".mjs", ".ts", ".tsx")
_TEST_TOKENS = ("/tests/", "/test/", "/spec/", "/__tests__/")
_TEST_SUFFIXES = (".test.js", ".test.mjs", ".test.ts", ".test.tsx", ".spec.js", ".spec.ts", ".spec.tsx")

_JS_COMMENT_RE = re.compile(r"//[^\n]*|/\*[\s\S]*?\*/")
_STR_LITERAL_RE = re.compile(r"""'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*"|`(?:\\.|[^`\\])*`""")
_ESM_IMPORT_RE = re.compile(
    r"""(?:^|[\s;])(?:import|export)\s+(?:[\s\S]*?\s+from\s+)?['"](\.{1,2}/[^'"]+)['"]""",
    re.MULTILINE,
)
_FN_DECL_RE = re.compile(
    r"""(?:\basync\s+)?function\s+([A-Za-z_$][\w$]*)\s*\([^)]*\)\s*\{|"""
    r"""(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*=>\s*\{""",
)
_BRANCH_RE = re.compile(r"\b(?:if|for|while|case|catch)\b|&&|\|\||\?\?|\?(?![.?])")

_HTML_COMMENT_RE = re.compile(r"<!--[\s\S]*?-->")
_CSS_COMMENT_RE = re.compile(r"/\*[\s\S]*?\*/")
_SCRIPT_EXT_RE = re.compile(r"""<script\b[^>]*\bsrc\s*=\s*['"](https?://[^'"]+)['"]""", re.I)
_LINK_TAG_RE = re.compile(r"""<link\b([^>]*)>""", re.I)
_REL_ATTR_RE = re.compile(r"""\brel\s*=\s*['"]([^'"]+)['"]""", re.I)
_HREF_EXT_RE = re.compile(r"""\bhref\s*=\s*['"](https?://[^'"]+)['"]""", re.I)
_CSS_IMPORT_RE = re.compile(r"""@import\s+(?:url\(\s*)?['"]?(https?://[^'")\s]+)""", re.I)
_CSS_URL_RE = re.compile(r"""url\(\s*['"]?(https?://[^'")\s]+)""", re.I)
_RUNTIME_RELS = {"stylesheet", "preload", "modulepreload", "icon", "shortcut icon", "preconnect", "dns-prefetch"}


def _strip_js_comments(src: str) -> str:
    return _JS_COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), src)


def _strip_js_comments_and_strings(src: str) -> str:
    cleaned = _strip_js_comments(src)
    return _STR_LITERAL_RE.sub(lambda m: '""' + ("\n" * m.group(0).count("\n")), cleaned)


def _is_test_rel(rel: str) -> bool:
    low = f"/{rel.lower()}"
    return any(t in low for t in _TEST_TOKENS) or low.endswith(_TEST_SUFFIXES)


def _resolve_esm_target(src_file: Path, spec: str, known: Set[Path]) -> Optional[Path]:
    base = (src_file.parent / spec).resolve()
    candidates = [base] + [base.with_suffix(ext) for ext in _JS_EXTS] + [base / f"index{ext}" for ext in _JS_EXTS]
    for cand in candidates:
        if cand in known:
            return cand
    return None


def _extract_brace_block(text: str, open_brace_idx: int) -> str:
    depth = 0
    for i in range(open_brace_idx, len(text)):
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[open_brace_idx:i + 1]
    return text[open_brace_idx:]


def _estimate_js_functions(raw_src: str) -> List[Tuple[str, int]]:
    cleaned = _strip_js_comments_and_strings(raw_src)
    out: List[Tuple[str, int]] = []
    for m in _FN_DECL_RE.finditer(cleaned):
        name = m.group(1) or m.group(2) or "anonymous"
        brace_idx = m.end() - 1
        body = _extract_brace_block(cleaned, brace_idx)
        cc = 1 + len(_BRANCH_RE.findall(body))
        out.append((name, cc))
    return out


def analyze_js_esm_complexity_and_cycles(
    target_dir: str | Path = ".",
    cfg: Optional[Dict[str, Any]] = None,
    max_complexity: int = 20,
) -> Dict[str, Any]:
    """Analyzes relative ESM import cycles and function cyclomatic complexity across JS/TS files."""
    root = Path(target_dir).resolve()
    active_cfg = cfg if cfg is not None else load_repo_config(root)
    ignore_dirs = set(DEFAULT_IGNORE_DIRS) | set(active_cfg.get("ignoreDirs") or [])
    exclude_paths = [] if is_self_repo(root) else list(active_cfg.get("excludePaths") or [])

    files: List[Tuple[Path, str]] = []
    for dp, dirs, fns in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in ignore_dirs and not d.endswith(".egg-info"))
        for fn in sorted(fns):
            if not fn.endswith(_JS_EXTS) or fn.endswith(".min.js"):
                continue
            fp = (Path(dp) / fn).resolve()
            rel = str(fp.relative_to(root)).replace("\\", "/")
            if _is_test_rel(rel) or (exclude_paths and should_exclude_relpath(rel, exclude_paths)):
                continue
            files.append((fp, rel))

    if not files:
        return {"passed": True, "modulesAnalyzed": 0, "maxFunctionComplexity": 0, "maxFunctionName": "none", "highComplexityFunctions": [], "importCycles": []}

    known = {fp for fp, _ in files}
    rel_map = {fp: rel for fp, rel in files}
    graph: Dict[str, List[str]] = {}
    high_cc: List[Dict[str, Any]] = []
    max_cc, max_fn = 0, "none"

    for fp, rel in files:
        raw = fp.read_text(encoding="utf-8", errors="ignore")
        no_comments = _strip_js_comments(raw)
        deps: List[str] = []
        for spec in _ESM_IMPORT_RE.findall(no_comments):
            tgt = _resolve_esm_target(fp, spec, known)
            if tgt is not None and tgt != fp:
                deps.append(rel_map[tgt])
        graph[rel] = sorted(set(deps))

        for fn_name, cc in _estimate_js_functions(raw):
            if cc > max_cc:
                max_cc, max_fn = cc, f"{rel}:{fn_name}"
            if cc > max_complexity:
                high_cc.append({"file": rel, "function": fn_name, "complexity": cc, "limit": max_complexity})

    cycles: List[List[str]] = []
    state: Dict[str, int] = {}
    stack: List[str] = []

    def _dfs(u: str) -> None:
        state[u] = 1
        stack.append(u)
        for v in graph.get(u, []):
            if state.get(v, 0) == 1:
                idx = stack.index(v)
                cycles.append(stack[idx:] + [v])
            elif state.get(v, 0) == 0 and v in graph:
                _dfs(v)
        stack.pop()
        state[u] = 2

    for mod in graph:
        if state.get(mod, 0) == 0:
            _dfs(mod)

    return {
        "passed": len(high_cc) == 0 and len(cycles) == 0,
        "modulesAnalyzed": len(graph),
        "maxFunctionComplexity": max_cc,
        "maxFunctionName": max_fn,
        "highComplexityFunctions": high_cc,
        "importCycles": cycles,
    }


def scan_static_external_cdn_links(
    target_dir: str | Path = ".",
    cfg: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Detects external HTTP(S) runtime dependencies in static HTML and CSS files."""
    root = Path(target_dir).resolve()
    active_cfg = cfg if cfg is not None else load_repo_config(root)
    self_repo = is_self_repo(root)
    ignore_dirs = set(DEFAULT_IGNORE_DIRS) | set(active_cfg.get("ignoreDirs") or [])
    exclude_paths = [] if self_repo else list(active_cfg.get("excludePaths") or [])

    findings: List[Dict[str, str]] = []
    scanned = 0
    for dp, dirs, fns in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in ignore_dirs and not d.endswith(".egg-info"))
        for fn in sorted(fns):
            low_fn = fn.lower()
            if not low_fn.endswith((".html", ".htm", ".css")):
                continue
            fp = (Path(dp) / fn).resolve()
            rel = str(fp.relative_to(root)).replace("\\", "/")
            if _is_test_rel(rel) or (exclude_paths and should_exclude_relpath(rel, exclude_paths)):
                continue
            if self_repo and rel.startswith("docs/site/"):
                continue
            scanned += 1
            raw = fp.read_text(encoding="utf-8", errors="ignore")
            if low_fn.endswith((".html", ".htm")):
                clean = _HTML_COMMENT_RE.sub("", raw)
                for url in _SCRIPT_EXT_RE.findall(clean):
                    findings.append({"file": rel, "kind": "script-src", "url": url})
                for attrs in _LINK_TAG_RE.findall(clean):
                    rel_m = _REL_ATTR_RE.search(attrs)
                    href_m = _HREF_EXT_RE.search(attrs)
                    if not rel_m or not href_m:
                        continue
                    rel_tokens = {t.strip().lower() for t in rel_m.group(1).split()}
                    if rel_tokens & _RUNTIME_RELS or ("shortcut" in rel_tokens and "icon" in rel_tokens):
                        findings.append({"file": rel, "kind": f"link-{rel_m.group(1).lower()}", "url": href_m.group(1)})
            else:
                clean = _CSS_COMMENT_RE.sub("", raw)
                seen_urls: Set[str] = set()
                for url in _CSS_IMPORT_RE.findall(clean):
                    findings.append({"file": rel, "kind": "css-import", "url": url})
                    seen_urls.add(url)
                for url in _CSS_URL_RE.findall(clean):
                    if url not in seen_urls:
                        findings.append({"file": rel, "kind": "css-url", "url": url})

    return {
        "passed": len(findings) == 0,
        "filesScanned": scanned,
        "externalLinksCount": len(findings),
        "findings": findings,
    }
