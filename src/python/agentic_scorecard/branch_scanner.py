"""Local Git Branch Discovery & Non-Destructive Branch-Delta Scanner.

Lists local branches with ahead/behind counts and changed-file deltas relative to
the configured base branch (`main` by default). Non-current branches are scored
inside an isolated temporary `git worktree --detach` so the user's checkout and
uncommitted changes are never touched.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .feedback_report import generate_target_repo_feedback_report
from .findings import normalize_repo_findings
from .ops_connectors import _git_root_for
from .repo_config import ensure_repo_scoring_workspace
from .service_api import evaluate_pr_non_regression_gate

_MAX_BATCH_BRANCHES = 8


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _git(args: List[str], cwd: Path, timeout: int = 12) -> Optional[str]:
    try:
        proc = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, check=False)
        return proc.stdout.strip() if proc.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def _norm_rel(path_str: str) -> str:
    return str(path_str or "").replace("\\", "/").lstrip("./").strip()


def _parse_dirty_paths(status_out: Optional[str]) -> List[str]:
    paths: List[str] = []
    for line in (status_out or "").splitlines():
        if len(line) < 4:
            continue
        raw = line[3:].strip()
        if " -> " in raw:
            raw = raw.split(" -> ", 1)[1].strip()
        norm = _norm_rel(raw.strip('"'))
        if norm and norm not in paths:
            paths.append(norm)
    return paths


def _local_branch_names(git_dir: Path) -> List[str]:
    out = _git(["for-each-ref", "--format=%(refname:short)", "refs/heads"], git_dir) or ""
    return [ln.strip() for ln in out.splitlines() if ln.strip()]


def _remote_branch_exists(git_dir: Path, name: str) -> bool:
    return _git(["show-ref", "--verify", "--quiet", f"refs/remotes/origin/{name}"], git_dir) is not None


def resolve_base_branch(repo_root: Path, preferred: Optional[str] = None) -> str:
    """Resolves the base branch: preferred (local or origin) -> main -> master -> HEAD."""
    git_dir = _git_root_for(repo_root)
    locals_set = set(_local_branch_names(git_dir))
    pref = str(preferred or "").strip()
    if pref and (pref in locals_set or _remote_branch_exists(git_dir, pref)):
        return pref
    for cand in ("main", "master"):
        if cand in locals_set or _remote_branch_exists(git_dir, cand):
            return cand
    head = _git(["rev-parse", "--abbrev-ref", "HEAD"], git_dir)
    return head if (head and head != "HEAD") else "main"


def _diff_ref(git_dir: Path, base: str) -> str:
    if base in set(_local_branch_names(git_dir)):
        return base
    return f"origin/{base}" if _remote_branch_exists(git_dir, base) else base


def _ahead_behind(git_dir: Path, base_ref: str, branch: str) -> tuple[int, int]:
    raw = _git(["rev-list", "--left-right", "--count", f"{base_ref}...{branch}"], git_dir)
    parts = raw.split() if raw else []
    if len(parts) != 2 or not parts[0].isdigit() or not parts[1].isdigit():
        return 0, 0
    return int(parts[1]), int(parts[0])  # ahead, behind


def _changed_files_for(git_dir: Path, base_ref: str, branch: str) -> List[str]:
    out = _git(["diff", "--name-only", f"{base_ref}...{branch}"], git_dir) or ""
    files: List[str] = []
    for ln in out.splitlines():
        norm = _norm_rel(ln)
        if norm and norm not in files:
            files.append(norm)
    return files


def list_repo_branches(repo_root: str | Path, default_base: Optional[str] = None) -> Dict[str, Any]:
    """Lists all local branches with ahead/behind counts and changed-file deltas vs base."""
    root = Path(repo_root).resolve()
    git_dir = _git_root_for(root)
    current = _git(["rev-parse", "--abbrev-ref", "HEAD"], git_dir) or "HEAD"
    dirty_paths = _parse_dirty_paths(_git(["status", "--porcelain"], git_dir))
    base = resolve_base_branch(git_dir, default_base)
    base_ref = _diff_ref(git_dir, base)
    fmt = "%(refname:short)\t%(objectname:short)\t%(committerdate:iso-strict)\t%(subject)"
    raw = _git(["for-each-ref", "--sort=-committerdate", f"--format={fmt}", "refs/heads"], git_dir) or ""
    branches: List[Dict[str, Any]] = []
    for line in raw.splitlines():
        cols = line.split("\t", 3)
        if not cols or not cols[0].strip():
            continue
        name = cols[0].strip()
        is_current, is_base = (name == current), (name == base)
        ahead, behind = (0, 0) if is_base else _ahead_behind(git_dir, base_ref, name)
        changed = [] if is_base else _changed_files_for(git_dir, base_ref, name)
        dirty_count = len(dirty_paths) if is_current else 0
        if is_current and dirty_paths:
            changed.extend(dp for dp in dirty_paths if dp not in changed)
        branches.append({
            "name": name, "isCurrent": is_current, "isBase": is_base,
            "commitSha": cols[1].strip() if len(cols) > 1 else "",
            "committedAt": cols[2].strip() if len(cols) > 2 else "",
            "subject": cols[3].strip() if len(cols) > 3 else "",
            "aheadCount": ahead, "behindCount": behind,
            "changedFilesCount": len(changed), "changedFilesSample": changed[:25],
            "dirtyCount": dirty_count, "hasDelta": (ahead > 0) or (is_current and dirty_count > 0),
        })
    return {
        "repoRoot": str(root).replace("\\", "/"), "gitDir": str(git_dir).replace("\\", "/"),
        "currentBranch": current, "baseBranch": base, "dirtyWorkingTreeCount": len(dirty_paths),
        "branchCount": len(branches), "changedBranchCount": sum(1 for b in branches if b["hasDelta"]),
        "branches": branches,
    }


def _load_saved_base_score(repo_root: Path) -> Optional[float]:
    rep_dir = Path(ensure_repo_scoring_workspace(repo_root)["reportsDir"])
    jf = rep_dir / f"{repo_root.name}-feedback-report.json"
    if not jf.is_file():
        return None
    try:
        data = json.loads(jf.read_text(encoding="utf-8"))
        score = ((data.get("comprehensiveReport") or {}).get("summary") or {}).get("finalScore")
        return float(score) if score is not None else None
    except (OSError, json.JSONDecodeError, ValueError, TypeError):
        return None


def _matches_changed_file(location: str, changed_set: set[str]) -> bool:
    loc = _norm_rel(location).split(":", 1)[0]
    return bool(loc) and (loc in changed_set or any(loc.endswith("/" + ch) or ch.endswith("/" + loc) for ch in changed_set))


def scan_branch_delta(
    repo_root: str | Path,
    branch_name: str,
    *,
    base_branch: Optional[str] = None,
    profile: str = "comprehensive",
    min_score: float = 6.5,
    policy_overlay: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Scores a local branch non-destructively (via temp detached worktree if non-current)."""
    git_dir = _git_root_for(Path(repo_root).resolve())
    target_branch = str(branch_name or "").strip()
    if not target_branch or target_branch not in set(_local_branch_names(git_dir)):
        raise ValueError(f"Unknown local branch: {target_branch or '(empty)'}")

    current = _git(["rev-parse", "--abbrev-ref", "HEAD"], git_dir) or "HEAD"
    base = resolve_base_branch(git_dir, base_branch)
    base_ref = _diff_ref(git_dir, base)
    commit_sha = _git(["rev-parse", "--short", target_branch], git_dir) or ""
    ahead, behind = (0, 0) if target_branch == base else _ahead_behind(git_dir, base_ref, target_branch)
    changed_files = [] if target_branch == base else _changed_files_for(git_dir, base_ref, target_branch)
    is_current = target_branch == current
    if is_current:
        changed_files.extend(dp for dp in _parse_dirty_paths(_git(["status", "--porcelain"], git_dir)) if dp not in changed_files)

    ws = ensure_repo_scoring_workspace(git_dir)
    base_score = _load_saved_base_score(git_dir)
    via_worktree = not is_current
    wt_dir: Optional[Path] = None
    try:
        eval_dir = git_dir
        if via_worktree:
            wt_dir = Path(tempfile.mkdtemp(prefix="scorecard-wt-"))
            add_res = subprocess.run(["git", "worktree", "add", "--detach", str(wt_dir), target_branch], cwd=str(git_dir), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30, check=False)
            if add_res.returncode != 0:
                raise RuntimeError(f"Failed to create git worktree for {target_branch}: {add_res.stderr.strip()[:240]}")
            eval_dir = wt_dir
        dossier = generate_target_repo_feedback_report(eval_dir, profile=profile, include_live_llm=False, save_to_db=False, include_ops_live=False, policy_overlay=policy_overlay)
    finally:
        if wt_dir is not None:
            subprocess.run(["git", "worktree", "remove", "--force", str(wt_dir)], cwd=str(git_dir), capture_output=True, timeout=20, check=False)
            shutil.rmtree(wt_dir, ignore_errors=True)
            subprocess.run(["git", "worktree", "prune"], cwd=str(git_dir), capture_output=True, timeout=10, check=False)

    repo_name = git_dir.name
    dossier["repoName"] = repo_name
    gate = evaluate_pr_non_regression_gate(dossier, db_path=ws["dbPath"], base_branch=base, min_score=float(min_score))
    branch_score = float(((dossier.get("comprehensiveReport") or {}).get("summary") or {}).get("finalScore") or gate["score"])
    cmp_base = (gate.get("comparison") or {}).get("baselineScore")
    eff_base = float(cmp_base) if cmp_base is not None else base_score
    changed_set = set(changed_files)
    changed_findings = [f for f in normalize_repo_findings(repo_name, dossier) if _matches_changed_file(str(f.get("location") or ""), changed_set)][:25]
    return {
        "gateId": f"brgate-{uuid.uuid4().hex[:8]}", "repoName": repo_name, "branch": target_branch,
        "baseBranch": base, "isCurrentBranch": is_current, "evaluatedViaWorktree": via_worktree,
        "commitSha": commit_sha, "aheadCount": ahead, "behindCount": behind,
        "changedFilesCount": len(changed_files), "changedFiles": changed_files[:50],
        "score": round(branch_score, 2), "baseScore": round(eff_base, 2) if eff_base is not None else None,
        "scoreDelta": round(branch_score - eff_base, 2) if eff_base is not None else None,
        "minScore": float(min_score), "verdict": gate["verdict"], "passed": gate["passed"],
        "blockingReasons": gate["blockingReasons"], "comparison": gate["comparison"],
        "changedFileFindingsCount": len(changed_findings), "changedFileFindings": changed_findings,
        "prCommentMarkdown": gate["prCommentMarkdown"], "evaluatedAt": _utc_now(),
    }


def scan_all_changed_branches(
    repo_root: str | Path,
    *,
    base_branch: Optional[str] = None,
    profile: str = "comprehensive",
    min_score: float = 6.5,
    policy_overlay: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Scans up to `_MAX_BATCH_BRANCHES` local branches that have changes relative to base."""
    listing = list_repo_branches(repo_root, default_base=base_branch)
    targets = [b["name"] for b in listing["branches"] if b["hasDelta"]][:_MAX_BATCH_BRANCHES]
    results = [scan_branch_delta(repo_root, name, base_branch=listing["baseBranch"], profile=profile, min_score=min_score, policy_overlay=policy_overlay) for name in targets]
    return {"repoName": Path(listing["gitDir"]).name, "baseBranch": listing["baseBranch"], "scannedCount": len(results), "results": results}


__all__ = ["list_repo_branches", "resolve_base_branch", "scan_all_changed_branches", "scan_branch_delta"]
