"""
Read-Only Live GitHub Actions, PR & Issue Operational Evidence Connectors.

Runs from the target repository's own Git context using local read-only credentials
(`GITHUB_TOKEN` / `GH_TOKEN` env var or `gh api` CLI if authenticated) to gather
real CI pass/flake rates, PR merge activity, open issue counts, and recent commit cadence.
Never persists or logs credential values.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .repo_config import resolve_effective_project_root

_GH_REMOTE_RE = re.compile(r"github\.com[:/](?P<owner>[^/]+)/(?P<repo>[^/]+?)(?:\.git)?/?$", re.IGNORECASE)


def _git_root_for(target_dir: str | Path) -> Path:
    root = Path(target_dir).resolve()
    if (root / ".git").exists():
        return root
    eff = resolve_effective_project_root(root)
    return eff if (eff / ".git").exists() else root


def _run_cmd(args: List[str], cwd: Path, timeout: int = 8) -> Optional[str]:
    try:
        p = subprocess.run(args, cwd=str(cwd), capture_output=True, text=True, timeout=timeout, check=False)
        return p.stdout.strip() if p.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def parse_github_remote(target_dir: str | Path) -> Dict[str, Any]:
    """Extracts GitHub `owner`, `repo`, and clean remote URL from `git remote get-url origin`."""
    git_dir = _git_root_for(target_dir)
    url = _run_cmd(["git", "remote", "get-url", "origin"], git_dir)
    if not url:
        return {"detected": False, "owner": None, "repo": None, "remoteUrl": None, "gitDir": str(git_dir).replace("\\", "/")}
    clean = re.sub(r"https://[^@]+@", "https://", url)
    m = _GH_REMOTE_RE.search(clean)
    if not m:
        return {"detected": False, "owner": None, "repo": None, "remoteUrl": clean, "gitDir": str(git_dir).replace("\\", "/")}
    return {"detected": True, "owner": m.group("owner"), "repo": m.group("repo"), "remoteUrl": clean, "gitDir": str(git_dir).replace("\\", "/")}


def _fetch_gh_json(endpoint: str, cwd: Path, token: str | None = None, timeout_sec: int = 10) -> Optional[Any]:
    if token:
        req = urllib.request.Request(
            f"https://api.github.com/{endpoint.lstrip('/')}",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "User-Agent": "repo-scoring-ops-connector"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception:
            return None
    if shutil.which("gh"):
        raw = _run_cmd(["gh", "api", endpoint.lstrip("/")], cwd, timeout=timeout_sec)
        if raw:
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                return None
    return None


def collect_live_operational_evidence(
    target_dir: str | Path = ".",
    timeout_sec: int = 10,
    fetcher: Any = None,
) -> Dict[str, Any]:
    """Queries read-only local Git + live GitHub Actions/PR/Issue telemetry without exposing tokens."""
    remote = parse_github_remote(target_dir)
    git_dir = Path(remote["gitDir"])
    branch = _run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"], git_dir) or "unknown"
    sha = _run_cmd(["git", "rev-parse", "--short", "HEAD"], git_dir) or "unknown"
    commits_30d_raw = _run_cmd(["git", "rev-list", "--count", "--since=30.days", "HEAD"], git_dir)
    commits_30d = int(commits_30d_raw) if (commits_30d_raw and commits_30d_raw.isdigit()) else 0

    token = (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip() or None
    auth_src = "env-token" if token else ("gh-cli" if shutil.which("gh") else "local-git-only")
    get_json = fetcher or (lambda ep: _fetch_gh_json(ep, git_dir, token=token, timeout_sec=timeout_sec))

    ci_info: Dict[str, Any] = {"runsSampled": 0, "passRatePct": None, "failedCount": 0, "latestConclusion": None, "avgDurationSec": None}
    pr_info: Dict[str, Any] = {"sampled": 0, "mergedCount": 0, "openCount": 0}
    issue_info: Dict[str, Any] = {"openIssuesCount": 0}
    connected = False

    if remote["detected"]:
        owner, repo = remote["owner"], remote["repo"]
        runs_payload = get_json(f"repos/{owner}/{repo}/actions/runs?per_page=15")
        if isinstance(runs_payload, dict) and isinstance(runs_payload.get("workflow_runs"), list):
            connected = True
            runs = runs_payload["workflow_runs"]
            done_runs = [r for r in runs if r.get("status") == "completed"]
            ok_runs = [r for r in done_runs if r.get("conclusion") == "success"]
            fail_runs = [r for r in done_runs if r.get("conclusion") in ("failure", "timed_out", "cancelled")]
            durs: List[float] = []
            for r in done_runs:
                try:
                    t0 = datetime.fromisoformat(str(r.get("created_at", "")).replace("Z", "+00:00"))
                    t1 = datetime.fromisoformat(str(r.get("updated_at", "")).replace("Z", "+00:00"))
                    durs.append(max(0.0, (t1 - t0).total_seconds()))
                except ValueError:
                    pass
            ci_info = {
                "runsSampled": len(runs),
                "completedSampled": len(done_runs),
                "passRatePct": round((len(ok_runs) / len(done_runs)) * 100.0, 1) if done_runs else None,
                "failedCount": len(fail_runs),
                "latestConclusion": done_runs[0].get("conclusion") if done_runs else (runs[0].get("status") if runs else None),
                "avgDurationSec": round(sum(durs) / len(durs), 1) if durs else None,
            }

        pulls_payload = get_json(f"repos/{owner}/{repo}/pulls?state=all&per_page=15")
        if isinstance(pulls_payload, list):
            connected = True
            pr_info = {
                "sampled": len(pulls_payload),
                "mergedCount": sum(1 for p in pulls_payload if p.get("merged_at")),
                "openCount": sum(1 for p in pulls_payload if p.get("state") == "open"),
            }

        issues_payload = get_json(f"repos/{owner}/{repo}/issues?state=open&per_page=20")
        if isinstance(issues_payload, list):
            connected = True
            pure_issues = [it for it in issues_payload if "pull_request" not in it]
            issue_info = {"openIssuesCount": len(pure_issues)}

    ci_score = round(min(9.5, max(5.0, 5.5 + (float(ci_info["passRatePct"] or 0.0) / 100.0) * 3.8)), 2) if ci_info["passRatePct"] is not None else 6.8
    vel_score = round(min(9.0, 7.0 + min(2.0, (pr_info["mergedCount"] + commits_30d * 0.1) * 0.25)), 2) if connected else 6.8

    return {
        "collectedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "connected": connected,
        "authSource": auth_src if connected else "local-git-only",
        "githubRepo": f"{remote['owner']}/{remote['repo']}" if remote["detected"] else None,
        "localGit": {"branch": branch, "commitSha": sha, "commitsLast30d": commits_30d},
        "ciActions": ci_info,
        "pullRequests": pr_info,
        "issues": issue_info,
        "operationalScores": {
            "ciStabilityScore": ci_score,
            "issueVelocityScore": vel_score,
            "overallOperationalScore": round((ci_score + vel_score) / 2.0, 2),
        },
    }
