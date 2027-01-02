"""Repository Organization Hygiene & Markdown Lint Verifier."""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

_IGNORE_MD_DIRS = {
    ".git", "private", ".repo-scoring", ".tmp", "node_modules", ".venv", "venv",
    "__pycache__", "dist", "build", "playwright-report", "test-results",
}
_GEN_MD_PREFIXES = (".repo-scoring/", "docs/site/")
_PUBLIC_IGNORE_ORG = _IGNORE_MD_DIRS | {"tmp-ci-artifact", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
_ATX_RE = re.compile(r"^\s{0,3}#{1,6}(?:\s+.*)?$")
_FENCE_RE = re.compile(r"^(\s{0,3})(`{3,}|~{3,})(.*)$")
_LIST_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\S")
_LIST_CONT_RE = re.compile(r"^\s{2,}\S")
_SCRATCH_FILE_RE = re.compile(r"^(?:output\.txt|tmp[-_.].*|.*\.(?:log|tmp|bak|swp))$", re.I)
STATIC_WEB_ROOT_DIRS = {
    "css", "js", "assets", "images", "img", "fonts", "levels", "styles", "media", "static", "public",
}


def detect_static_web_root(target_dir: str | Path = ".") -> Dict[str, Any]:
    """Detects zero-build static web / GitHub Pages roots so asset/style/script dirs aren't flagged as clutter."""
    root = Path(target_dir).resolve()
    signals: List[str] = []
    if (root / "CNAME").is_file():
        signals.append("CNAME")
    if (root / "index.html").is_file():
        signals.append("index.html")
    matched_dirs = sorted(d for d in STATIC_WEB_ROOT_DIRS if (root / d).is_dir())
    is_static = bool(signals and len(matched_dirs) >= 2)
    return {"isStaticWebRoot": is_static, "signals": signals + [f"{d}/" for d in matched_dirs]}


def _is_list_or_cont(line: str) -> bool:
    return bool(_LIST_RE.match(line) or _LIST_CONT_RE.match(line))


def check_markdown_text(text: str, rel: str = "file.md", raw_bytes: Optional[bytes] = None) -> List[Dict[str, Any]]:
    """Checks a single Markdown document for CRLF, MD009/MD010/MD012/MD022/MD031/MD032/MD047 issues."""
    issues: List[Dict[str, Any]] = []
    if raw_bytes is not None and b"\r\n" in raw_bytes:
        issues.append({"file": rel, "line": 1, "rule": "LF", "detail": "File uses CRLF instead of LF line endings."})
    if not text or not text.endswith("\n"):
        issues.append({"file": rel, "line": max(1, len(text.splitlines())), "rule": "MD047", "detail": "Missing trailing newline at EOF."})

    lines = text.splitlines()
    fm_end = -1
    if lines and lines[0].strip() == "---":
        fm_end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), -1)
    in_fence, fence_ch, blank_run = False, "", 0
    for idx, line in enumerate(lines):
        lineno = idx + 1
        if line != line.rstrip(" \t"):
            issues.append({"file": rel, "line": lineno, "rule": "MD009", "detail": "Trailing whitespace."})
        if idx <= fm_end:
            continue
        fm = _FENCE_RE.match(line)
        if fm:
            marker = fm.group(2)
            if not in_fence:
                if idx > 0 and lines[idx - 1].strip() and not lines[idx - 1].lstrip().startswith(">") and not _LIST_RE.match(lines[idx - 1]):
                    issues.append({"file": rel, "line": lineno, "rule": "MD031", "detail": "Missing blank line before fenced code block."})
                in_fence, fence_ch = True, marker[0]
            elif marker[0] == fence_ch and fm.group(3).strip() == "":
                in_fence, fence_ch = False, ""
                if idx + 1 < len(lines) and lines[idx + 1].strip() and not lines[idx + 1].lstrip().startswith(">"):
                    issues.append({"file": rel, "line": lineno, "rule": "MD031", "detail": "Missing blank line after fenced code block."})
            blank_run = 0
            continue
        if in_fence:
            continue
        if "\t" in line:
            issues.append({"file": rel, "line": lineno, "rule": "MD010", "detail": "Hard tab outside fenced code block."})
        if not line.strip():
            blank_run += 1
            if blank_run == 2:
                issues.append({"file": rel, "line": lineno, "rule": "MD012", "detail": "Multiple consecutive blank lines."})
            continue
        blank_run = 0
        if _ATX_RE.match(line) and line.lstrip().startswith("#"):
            if idx > 0 and lines[idx - 1].strip() and not lines[idx - 1].lstrip().startswith(">"):
                issues.append({"file": rel, "line": lineno, "rule": "MD022", "detail": "Missing blank line before ATX heading."})
            if idx + 1 < len(lines) and lines[idx + 1].strip() and not _FENCE_RE.match(lines[idx + 1]):
                issues.append({"file": rel, "line": lineno, "rule": "MD022", "detail": "Missing blank line after ATX heading."})
        if _LIST_RE.match(line):
            prev = lines[idx - 1] if idx > 0 else ""
            if idx > 0 and prev.strip() and not _is_list_or_cont(prev) and not _ATX_RE.match(prev) and not prev.lstrip().startswith((">", "---")):
                issues.append({"file": rel, "line": lineno, "rule": "MD032", "detail": "Missing blank line before list."})
            if idx + 1 < len(lines) and lines[idx + 1].strip() and not _is_list_or_cont(lines[idx + 1]) and not lines[idx + 1].lstrip().startswith((">", "```", "~~~")):
                if not _ATX_RE.match(lines[idx + 1]):
                    issues.append({"file": rel, "line": lineno, "rule": "MD032", "detail": "Missing blank line after list."})
    return issues


def lint_markdown_files(target_dir: str | Path = ".", exclude_dirs: Optional[Iterable[str]] = None) -> Dict[str, Any]:
    """Scans all public Markdown files under `target_dir` and returns deterministic lint results."""
    root = Path(target_dir).resolve()
    ignore = set(_IGNORE_MD_DIRS) | set(exclude_dirs or [])
    files_scanned = 0
    violations: List[Dict[str, Any]] = []
    for dp, dirs, fns in os.walk(root):
        dirs[:] = [d for d in sorted(dirs) if d not in ignore and not d.endswith(".egg-info")]
        for fn in sorted(fns):
            if not fn.lower().endswith(".md"):
                continue
            fp = Path(dp) / fn
            rel = str(fp.relative_to(root)).replace("\\", "/")
            if rel.startswith(_GEN_MD_PREFIXES):
                continue
            files_scanned += 1
            raw = fp.read_bytes()
            txt = raw.decode("utf-8", errors="replace")
            violations.extend(check_markdown_text(txt, rel=rel, raw_bytes=raw))
    return {"passed": len(violations) == 0, "filesScanned": files_scanned, "violationCount": len(violations), "violations": violations}


def audit_repo_organization(target_dir: str | Path = ".") -> Dict[str, Any]:
    """Audits root directory compactness, single agent-kit location, stray files, and hygiene configs."""
    root = Path(target_dir).resolve()
    if not root.is_dir():
        return {"passed": False, "topLevelDirs": [], "violations": [{"code": "MISSING_ROOT", "detail": "Target directory does not exist."}]}
    top_dirs = sorted(p.name for p in root.iterdir() if p.is_dir() and p.name not in _PUBLIC_IGNORE_ORG and not p.name.endswith(".egg-info"))
    top_files = sorted(p.name for p in root.iterdir() if p.is_file())
    static_web = detect_static_web_root(root)
    effective_dirs = [d for d in top_dirs if not (static_web["isStaticWebRoot"] and d in STATIC_WEB_ROOT_DIRS)]
    violations: List[Dict[str, str]] = []
    if len(effective_dirs) > 12:
        violations.append({"code": "TOO_MANY_ROOT_DIRS", "detail": f"Found {len(effective_dirs)} non-static top-level dirs (> 12 limit): {', '.join(effective_dirs)}"})
    if (root / ".agents").is_dir():
        for dup in ("skills", "rules", "agents"):
            if (root / dup).is_dir():
                violations.append({"code": "DUPLICATE_AGENT_ROOT", "detail": f"Duplicate `{dup}/` coexists alongside `.agents/{dup}/`."})
    for fn in top_files:
        if _SCRATCH_FILE_RE.match(fn):
            violations.append({"code": "STRAY_ROOT_FILE", "detail": f"Stray scratch/log file in root: `{fn}`."})
    if not (root / ".gitignore").is_file():
        violations.append({"code": "MISSING_GITIGNORE", "detail": "Missing root `.gitignore`."})
    return {
        "passed": len(violations) == 0,
        "topLevelDirCount": len(top_dirs),
        "effectiveRootDirCount": len(effective_dirs),
        "isStaticWebRoot": static_web["isStaticWebRoot"],
        "topLevelDirs": top_dirs,
        "hasEditorConfig": (root / ".editorconfig").is_file(),
        "hasMarkdownLintConfig": (root / ".markdownlint.json").is_file(),
        "violationCount": len(violations),
        "violations": violations,
    }


def build_repo_org_probe(
    target_dir: str | Path,
    pre_org: Optional[Dict[str, Any]] = None,
    pre_md: Optional[Dict[str, Any]] = None,
    strict_markdown: bool = True,
) -> Dict[str, Any]:
    """Computes calibrated `eng.org.repo-organization-and-hygiene` probe result cleanly."""
    org = pre_org if pre_org is not None else audit_repo_organization(target_dir)
    md = pre_md if pre_md is not None else lint_markdown_files(target_dir)
    eff_cnt = int(org.get("effectiveRootDirCount", org["topLevelDirCount"]))
    is_static = bool(org.get("isStaticWebRoot"))
    score = 9.0
    detractors, next_steps = [], []
    if not org["passed"] or eff_cnt > 10:
        pen = round(min(3.5, 0.8 * max(1, org["violationCount"]) + (0.6 if eff_cnt > 12 else 0.0)), 2)
        score = max(3.0, round(score - pen, 2))
        issue = org["violations"][0]["detail"] if org["violations"] else f"Root directory has {eff_cnt} non-static top-level directories."
        detractors.append({"severity": "major" if org["violationCount"] else "minor", "issue": issue, "impactPoints": round(10.0 - score, 2)})
        next_steps.append({"action": "Consolidate non-static root layout <= 10 public dirs and remove duplicate agent-kit or scratch roots.", "expectedDelta": round(10.0 - score, 2), "targetScore": 9.5})
    if strict_markdown and not md["passed"]:
        md_pen = round(min(2.2, 0.15 * md["violationCount"] + 0.4), 2)
        score = max(3.5, round(score - md_pen, 2))
        sample = md["violations"][0]
        detractors.append({"severity": "minor", "issue": f"{md['violationCount']} Markdown lint issue(s) (e.g., {sample['file']}:{sample['line']} {sample['rule']}).", "impactPoints": md_pen})
        next_steps.append({"action": "Run `lint_markdown_files` / `.markdownlint.json` checks to normalize LF headings, fences, and blank lines.", "expectedDelta": md_pen, "targetScore": 9.5})
    if not detractors:
        note = "static web root layout" if is_static else "compact root layout"
        md_note = f"{md['violationCount']} lint violation(s)" if strict_markdown else f"strict markdownlint config absent ({md['violationCount']} advisory note(s))"
        detractors.append({"severity": "minor", "issue": f"Verified {note} ({eff_cnt} non-static / {org['topLevelDirCount']} total dirs) and {md['filesScanned']} Markdown file(s) ({md_note}); pre-commit automation remains optional.", "impactPoints": 1.0})
        next_steps.append({"action": "Enforce markdownlint & root hygiene automatically in pre-commit hooks.", "expectedDelta": 1.0, "targetScore": 10.0})
    return {
        "score": round(score, 2),
        "evidence": [f"Verified root layout ({eff_cnt} non-static / {org['topLevelDirCount']} total dirs, isStaticWebRoot={is_static}: {', '.join(org['topLevelDirs'][:8])}), .editorconfig={org['hasEditorConfig']}, and {md['filesScanned']} Markdown file(s) with {md['violationCount']} lint violation(s) (strict={strict_markdown})."],
        "detractors": detractors,
        "nextSteps": next_steps,
    }
