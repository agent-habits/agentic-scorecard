"""
Native Pure-Python Repository Structure, File-Size & AST Linting Validator.

Evaluates deterministic repository-structure and static-linting criteria in pure Python 3.9+ stdlib:
  1. Expected Repository Structure & Governance Artifacts (directories and files)
  2. File Line-Count Bounds (<= 320 core Python/JS modules, <= 350 general modules, <= 600 ceiling)
  3. File Byte-Size Bounds (<= 45 KB source/test files, <= 350 KB JSON artifacts)
  4. Python AST & Syntax Linting (`ast.parse`, no bare `except:`, no `eval()`/`exec()`, module docstrings)
  5. JSON Config/Schema/Preset Integrity & Git-Ignored `.env` Secret Hygiene
"""

from __future__ import annotations

import ast
import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List

from .repo_config import DEFAULT_IGNORE_DIRS, is_self_repo, load_repo_config, resolve_effective_project_root, resolve_line_limits_for_file, should_exclude_relpath
from .repo_hygiene import audit_repo_organization, lint_markdown_files

IGNORED_DIRS = DEFAULT_IGNORE_DIRS

_JSONC_RE = re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*[\s\S]*?\*/')


def _strip_jsonc(raw: str) -> str:
    """Strips JS-style `//` and `/* */` comments and trailing commas from JSONC configs."""
    no_comments = _JSONC_RE.sub(lambda m: m.group(0) if m.group(0).startswith('"') else "", raw)
    return re.sub(r",(\s*[}\]])", r"\1", no_comments)

EXPECTED_PUBLIC_REQUIRED_PATHS = [
    "README.md",
    "AGENTS.md",
    "pyproject.toml",
    "package.json",
    "plugin.json",
    "action.yml",
    "LICENSE",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".gitignore",
    ".env.example",
    "docs/FRAMEWORK_ARCHITECTURE.md",
    "docs/wiki/Home.md",
    "src/python/agentic_scorecard/__init__.py",
    "src/python/agentic_scorecard/engine.py",
    "src/python/agentic_scorecard/probes.py",
    "tests/python/test_repo_scoring.py",
    "rubrics/registry.yaml",
    "rubrics/tiers/comprehensive.manifest.yaml",
    "rubrics/source/RUBRIC_FORMAT_SPEC.md",
    "docs/site/index.html",
    "docs/assets/badges/practices-agent-habits.svg",
]
EXPECTED_REQUIRED_PATHS = EXPECTED_PUBLIC_REQUIRED_PATHS


def _lint_python_ast(py_file: Path, rel_path: str, require_docstring: bool = True) -> List[Dict[str, Any]]:
    """Runs pure-Python AST & syntax linting on a single `.py` file."""
    issues: List[Dict[str, Any]] = []
    source = py_file.read_text(encoding="utf-8", errors="ignore")
    try:
        tree = ast.parse(source, filename=rel_path)
    except SyntaxError as exc:
        issues.append({"file": rel_path, "rule": "py-syntax-error", "detail": f"Line {exc.lineno}: {exc.msg}"})
        return issues

    if require_docstring and not ast.get_docstring(tree):
        issues.append({"file": rel_path, "rule": "py-missing-module-docstring", "detail": "Module lacks a top-level docstring."})

    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            issues.append({"file": rel_path, "rule": "py-no-bare-except", "detail": f"Line {node.lineno}: Bare `except:` clause is forbidden."})
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("eval", "exec"):
            issues.append({"file": rel_path, "rule": "py-no-eval-exec", "detail": f"Line {node.lineno}: Dynamic `{node.func.id}()` call is forbidden."})

    return issues


def run_python_structural_and_lint_audit(target_dir: str | Path = ".") -> Dict[str, Any]:
    """
    Executes structural, configurable file-length/byte-size, JSON-validity, and Python AST
    lint audit against `target_dir`.
    """
    root = Path(target_dir).resolve()
    self_repo = is_self_repo(root)
    cfg = load_repo_config(root)
    ignore_dirs = set(IGNORED_DIRS) | set(cfg["ignoreDirs"])
    exclude_paths = [] if self_repo else cfg["excludePaths"]
    eff = root if self_repo else resolve_effective_project_root(root)
    req_paths = list(EXPECTED_PUBLIC_REQUIRED_PATHS) if self_repo else ["README.md", ".gitignore"]
    max_source_bytes = 45 * 1024 if self_repo else int(cfg["standards"].get("maxSourceFileBytes", 120 * 1024))

    # 1. Expected Structure & Required Artifacts
    missing_paths = [rel for rel in req_paths if not (root / rel).exists() and not (eff / rel).exists()]

    # 2. Walk source, test, and JSON files for line-count, byte-size, AST lint, and JSON validity
    line_violations: List[Dict[str, Any]] = []
    size_violations: List[Dict[str, Any]] = []
    ast_lint_issues: List[Dict[str, Any]] = []
    json_errors: List[Dict[str, Any]] = []

    py_files_checked = 0
    js_files_checked = 0
    json_files_checked = 0
    excluded_files = 0
    max_source_lines = 0
    max_source_file = "none"

    for dirpath, dirs, filenames in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ignore_dirs and not d.endswith(".egg-info")]
        dpath = Path(dirpath)
        for fname in filenames:
            fpath = dpath / fname
            rel = str(fpath.relative_to(root)).replace("\\", "/")
            if exclude_paths and should_exclude_relpath(rel, exclude_paths):
                excluded_files += 1
                continue
            byte_size = fpath.stat().st_size

            if fname.endswith(".py"):
                py_files_checked += 1
                lines = len(fpath.read_text(encoding="utf-8", errors="ignore").splitlines())
                if lines > max_source_lines:
                    max_source_lines, max_source_file = lines, rel
                limit = (320 if rel.startswith("src/python/agentic_scorecard/") else 350) if self_repo else resolve_line_limits_for_file(rel, cfg)[1]
                if lines > limit:
                    line_violations.append({"file": rel, "lines": lines, "limit": limit})
                if byte_size > max_source_bytes:
                    size_violations.append({"file": rel, "bytes": byte_size, "limitBytes": max_source_bytes})
                ast_lint_issues.extend(_lint_python_ast(fpath, rel, require_docstring=self_repo))

            elif fname.endswith((".mjs", ".js", ".jsx", ".ts", ".tsx")):
                js_files_checked += 1
                lines = len(fpath.read_text(encoding="utf-8", errors="ignore").splitlines())
                if lines > max_source_lines:
                    max_source_lines, max_source_file = lines, rel
                limit = (320 if rel.startswith("src/node/core/") else 350) if self_repo else resolve_line_limits_for_file(rel, cfg)[1]
                if lines > limit:
                    line_violations.append({"file": rel, "lines": lines, "limit": limit})
                if byte_size > max_source_bytes:
                    size_violations.append({"file": rel, "bytes": byte_size, "limitBytes": max_source_bytes})

            elif fname.endswith(".json"):
                json_files_checked += 1
                json_limit = int(cfg["standards"].get("maxJsonBytes", 350 * 1024))
                if fname != "package-lock.json" and byte_size > json_limit:
                    size_violations.append({"file": rel, "bytes": byte_size, "limitBytes": json_limit})
                try:
                    raw_txt = fpath.read_text(encoding="utf-8-sig")
                    is_jsonc = fname.startswith(("tsconfig", "jsconfig")) or "/.vscode/" in f"/{rel}"
                    json.loads(_strip_jsonc(raw_txt) if is_jsonc else raw_txt)
                except json.JSONDecodeError as exc:
                    json_errors.append({"file": rel, "error": str(exc)})

    doc_violations: List[Dict[str, Any]] = []
    md_audit = lint_markdown_files(root) if self_repo else {"passed": True, "violationCount": 0, "violations": []}
    org_audit = audit_repo_organization(root) if self_repo else {"passed": True, "violationCount": 0, "violations": []}
    from .rubric_linter import lint_rubric_corpus
    rub_audit = lint_rubric_corpus(root) if (self_repo and (root / "rubrics" / "registry.yaml").is_file()) else {"passed": True, "summary": {"totalViolations": 0}, "violations": {}}

    passed = (
        len(missing_paths) == 0
        and len(line_violations) == 0
        and len(size_violations) == 0
        and len(ast_lint_issues) == 0
        and len(json_errors) == 0
        and len(doc_violations) == 0
        and bool(md_audit["passed"])
        and bool(org_audit["passed"])
        and bool(rub_audit["passed"])
    )

    return {
        "auditId": "python-structural-size-and-ast-lint-audit",
        "targetDir": str(root).replace("\\", "/"),
        "passed": passed,
        "summary": {
            "expectedPathsChecked": len(req_paths),
            "missingPathsCount": len(missing_paths),
            "pythonFilesLinted": py_files_checked,
            "jsFilesChecked": js_files_checked,
            "jsonFilesValidated": json_files_checked,
            "excludedByConfigCount": excluded_files,
            "maxSourceLines": max_source_lines,
            "maxSourceFile": max_source_file,
            "lineViolationsCount": len(line_violations),
            "sizeViolationsCount": len(size_violations),
            "astLintIssuesCount": len(ast_lint_issues),
            "jsonErrorsCount": len(json_errors),
            "docScalabilityViolationsCount": len(doc_violations),
            "markdownLintViolationsCount": md_audit["violationCount"],
            "repoOrgViolationsCount": org_audit["violationCount"],
        },
        "violations": {
            "missingPaths": missing_paths,
            "lineViolations": line_violations,
            "sizeViolations": size_violations,
            "astLintIssues": ast_lint_issues,
            "jsonErrors": json_errors,
            "docScalabilityViolations": doc_violations,
            "markdownLintViolations": md_audit["violations"],
            "repoOrgViolations": org_audit["violations"],
        },
    }


def _cyclomatic_complexity(func_node: ast.AST) -> int:
    """Computes McCabe cyclomatic complexity for a Python AST function node."""
    branches = 1
    for node in ast.walk(func_node):
        if isinstance(node, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.With, ast.AsyncWith, ast.Assert, ast.IfExp)):
            branches += 1
        elif isinstance(node, ast.comprehension):
            branches += 1 + len(node.ifs)
        elif isinstance(node, ast.BoolOp):
            branches += max(0, len(node.values) - 1)
    return branches


def analyze_python_complexity_and_cycles(target_dir: str | Path = ".", max_complexity: int = 20) -> Dict[str, Any]:
    """Pure-Python AST cyclomatic complexity and module import-cycle analyzer (self & external repos)."""
    root = Path(target_dir).resolve()
    pkg_dir = root / "src" / "python" / "agentic_scorecard"
    if pkg_dir.exists():
        py_files = sorted(pkg_dir.glob("*.py"))
        base_dir = pkg_dir
    else:
        cfg = load_repo_config(root)
        ign = set(IGNORED_DIRS) | set(cfg.get("ignoreDirs") or [])
        excl = list(cfg.get("excludePaths") or [])
        py_files = []
        for dp, dns, fns in os.walk(root):
            dns[:] = sorted(d for d in dns if d not in ign and not d.endswith(".egg-info"))
            for fn in sorted(fns):
                if not fn.endswith(".py"):
                    continue
                fp = Path(dp) / fn
                rel = str(fp.relative_to(root)).replace("\\", "/")
                if "/tests/" in f"/{rel.lower()}" or "/test/" in f"/{rel.lower()}" or fn.startswith("test_") or fn.endswith("_test.py"):
                    continue
                if excl and should_exclude_relpath(rel, excl):
                    continue
                py_files.append(fp)
        base_dir = root
    if not py_files:
        return {"passed": True, "modulesAnalyzed": 0, "maxFunctionComplexity": 0, "maxFunctionName": "none", "highComplexityFunctions": [], "importCycles": []}

    graph: Dict[str, List[str]] = {}
    high_complexity: List[Dict[str, Any]] = []
    max_cc, max_fn = 0, "none"
    for py_file in py_files:
        label = str(py_file.relative_to(base_dir)).replace("\\", "/")
        mod_name = py_file.stem if base_dir == pkg_dir else label.replace("/", ".")[:-3]
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8", errors="ignore"), filename=label)
        except SyntaxError:
            continue
        deps: List[str] = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                cc = _cyclomatic_complexity(node)
                if cc > max_cc:
                    max_cc, max_fn = cc, f"{label}:{node.name}"
                if cc > max_complexity:
                    high_complexity.append({"file": label, "function": node.name, "complexity": cc, "limit": max_complexity})
            elif isinstance(node, ast.ImportFrom) and node.level >= 1 and node.module:
                deps.append(node.module.split(".")[0])
        graph[mod_name] = sorted(set(d for d in deps if d != mod_name))

    cycles: List[List[str]] = []
    state: Dict[str, int] = {}
    stack: List[str] = []
    def _dfs(u: str) -> None:
        state[u] = 1; stack.append(u)
        for v in graph.get(u, []):
            if state.get(v, 0) == 1:
                cycles.append(stack[stack.index(v):] + [v])
            elif state.get(v, 0) == 0 and v in graph:
                _dfs(v)
        stack.pop(); state[u] = 2
    for mod in graph:
        if state.get(mod, 0) == 0:
            _dfs(mod)
    return {"passed": not high_complexity and not cycles, "modulesAnalyzed": len(graph), "maxFunctionComplexity": max_cc, "maxFunctionName": max_fn, "highComplexityFunctions": high_complexity, "importCycles": cycles}


def analyze_polyglot_complexity_and_cycles(target_dir: str | Path = ".", cfg: Dict[str, Any] | None = None, max_complexity: int = 20) -> Dict[str, Any]:
    """Combines Python AST and JS/TS ESM complexity & import-cycle analysis into one unified payload."""
    from .js_static_analyzer import analyze_js_esm_complexity_and_cycles
    py_res = analyze_python_complexity_and_cycles(target_dir, max_complexity=max_complexity)
    js_res = analyze_js_esm_complexity_and_cycles(target_dir, cfg=cfg, max_complexity=max_complexity)
    max_src = py_res if py_res["maxFunctionComplexity"] >= js_res["maxFunctionComplexity"] else js_res
    high_cc = py_res["highComplexityFunctions"] + js_res["highComplexityFunctions"]
    cycles = py_res["importCycles"] + js_res["importCycles"]
    return {
        "passed": (not high_cc) and (not cycles),
        "modulesAnalyzed": py_res["modulesAnalyzed"] + js_res["modulesAnalyzed"],
        "pythonModules": py_res["modulesAnalyzed"],
        "jsModules": js_res["modulesAnalyzed"],
        "maxFunctionComplexity": max_src["maxFunctionComplexity"],
        "maxFunctionName": max_src["maxFunctionName"],
        "highComplexityFunctions": high_cc,
        "importCycles": cycles,
    }
