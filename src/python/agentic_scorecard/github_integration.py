"""Local-Device GitHub Authentication & Live PR / CI Operational Connector.

Supports three zero-backend authentication methods without ever logging or
exposing raw tokens:
1. Runtime / locally saved PAT (`<state_dir>/github-auth.json`, best-effort 0600)
2. `GITHUB_TOKEN` / `GH_TOKEN` environment variable
3. Local `gh` CLI keyring (works immediately when authenticated via `gh auth login`)
Plus GitHub OAuth Device Flow (`device/code` -> `oauth/access_token`) requiring
only a public OAuth App Client ID (zero client secret).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import threading
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from .ops_connectors import _fetch_gh_json, _git_root_for, collect_live_operational_evidence, parse_github_remote

_SCOPES_RE = re.compile(r"Token scopes:\s*(.+)", re.IGNORECASE)


def _http_json(
    url: str,
    *,
    method: str = "GET",
    headers: Optional[Dict[str, str]] = None,
    form_data: Optional[Dict[str, str]] = None,
    timeout: int = 10,
) -> Tuple[int, Dict[str, str], Any]:
    hdrs = {"Accept": "application/json", "User-Agent": "agentic-scorecard-portal", **(headers or {})}
    data = urllib.parse.urlencode(form_data).encode("utf-8") if form_data is not None else None
    if data is not None:
        hdrs.setdefault("Content-Type", "application/x-www-form-urlencoded")
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, {k.lower(): v for k, v in resp.headers.items()}, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8", errors="replace") if err.fp else ""
        try:
            body = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            body = {"message": raw[:200]}
        return err.code, {k.lower(): v for k, v in err.headers.items()}, body


def _run_text(args: List[str], timeout: int = 8) -> Tuple[int, str]:
    try:
        proc = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, check=False)
        return proc.returncode, (proc.stdout + "\n" + proc.stderr).strip()
    except (OSError, subprocess.SubprocessError):
        return 1, ""


def _parse_gh_cli_scopes(status_out: str) -> List[str]:
    match = _SCOPES_RE.search(status_out or "")
    if not match:
        return []
    return [s.strip().strip("'\"") for s in match.group(1).split(",") if s.strip().strip("'\"")]


def _run_duration_sec(run: Dict[str, Any]) -> Optional[float]:
    try:
        t0 = datetime.fromisoformat(str(run.get("created_at", "")).replace("Z", "+00:00"))
        t1 = datetime.fromisoformat(str(run.get("updated_at", "")).replace("Z", "+00:00"))
        return round(max(0.0, (t1 - t0).total_seconds()), 1)
    except ValueError:
        return None


class GitHubAuthRuntime:
    """Thread-safe local GitHub auth state manager (never exposes raw tokens)."""

    def __init__(self, state_dir: Optional[Path] = None, *, http_fn: Optional[Callable[..., Tuple[int, Dict[str, str], Any]]] = None) -> None:
        self._lock = threading.Lock()
        self._http = http_fn or _http_json
        self.path: Optional[Path] = (Path(state_dir).resolve() / "github-auth.json") if state_dir else None
        self._token: Optional[str] = None
        self._auth_source: Optional[str] = None
        self._oauth_client_id: str = ""
        if self.path and self.path.is_file():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    self._token = str(loaded.get("token") or "").strip() or None
                    self._auth_source = str(loaded.get("authSource") or "app-token").strip() if self._token else None
                    self._oauth_client_id = str(loaded.get("oauthClientId") or "").strip()
            except (OSError, json.JSONDecodeError):
                pass

    def _flush_unlocked(self) -> None:
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"token": self._token or "", "authSource": self._auth_source or "", "oauthClientId": self._oauth_client_id}
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        try:
            os.chmod(tmp, 0o600)
        except OSError:
            pass
        os.replace(tmp, self.path)

    def resolve_token_and_source(self) -> Tuple[Optional[str], str]:
        with self._lock:
            if self._token:
                return self._token, (self._auth_source or "app-token")
        env_tok = (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip()
        if env_tok:
            return env_tok, "env-token"
        if shutil.which("gh"):
            return None, "gh-cli"
        return None, "none"

    def _effective_client_id(self, override: Optional[str] = None) -> str:
        with self._lock:
            return str(override or "").strip() or self._oauth_client_id or os.environ.get("REPO_SCORE_GITHUB_CLIENT_ID", "").strip()

    def set_oauth_client_id(self, client_id: str) -> Dict[str, Any]:
        cid = str(client_id or "").strip()
        with self._lock:
            self._oauth_client_id = cid
            self._flush_unlocked()
        return self.inspect_status()

    def set_token(self, token: str, source: str = "app-token") -> Dict[str, Any]:
        tok = str(token or "").strip()
        if not tok:
            raise ValueError("GitHub token must not be empty.")
        code, hdrs, body = self._http(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"},
        )
        if code == 401:
            raise ValueError("GitHub rejected the token (HTTP 401 Unauthorized).")
        if code >= 400 or not isinstance(body, dict) or not body.get("login"):
            raise ValueError(f"Could not verify GitHub token (HTTP {code}).")
        with self._lock:
            self._token = tok
            self._auth_source = source
            self._flush_unlocked()
        scopes = [s.strip() for s in hdrs.get("x-oauth-scopes", "").split(",") if s.strip()]
        rl = hdrs.get("x-ratelimit-remaining")
        return {
            "connected": True,
            "authMethod": source,
            "login": str(body.get("login")),
            "displayName": str(body.get("name") or body.get("login")),
            "scopes": scopes,
            "rateLimitRemaining": int(rl) if (rl and str(rl).isdigit()) else None,
        }

    def clear_token(self) -> Dict[str, Any]:
        with self._lock:
            self._token = None
            self._auth_source = None
            self._flush_unlocked()
        return self.inspect_status()

    def start_device_flow(self, client_id: Optional[str] = None, scope: str = "repo read:org") -> Dict[str, Any]:
        cid = self._effective_client_id(client_id)
        if not cid:
            raise ValueError("GitHub OAuth App Client ID is not configured. Save a public Client ID first (no client secret needed) or use `gh` CLI / PAT.")
        code, _, body = self._http("https://github.com/login/device/code", method="POST", form_data={"client_id": cid, "scope": scope})
        if code >= 400 or not isinstance(body, dict) or not body.get("device_code"):
            err_msg = body.get("error_description") or body.get("error") or f"HTTP {code}"
            raise ValueError(f"Could not start GitHub Device Flow: {err_msg}")
        return {
            "deviceCode": str(body["device_code"]),
            "userCode": str(body.get("user_code") or ""),
            "verificationUri": str(body.get("verification_uri") or "https://github.com/login/device"),
            "expiresIn": int(body.get("expires_in") or 900),
            "interval": int(body.get("interval") or 5),
        }

    def poll_device_flow(self, device_code: str, client_id: Optional[str] = None) -> Dict[str, Any]:
        dc = str(device_code or "").strip()
        if not dc:
            raise ValueError("`deviceCode` is required to poll GitHub Device Flow.")
        cid = self._effective_client_id(client_id)
        if not cid:
            raise ValueError("GitHub OAuth App Client ID is not configured.")
        code, _, body = self._http(
            "https://github.com/login/oauth/access_token",
            method="POST",
            form_data={"client_id": cid, "device_code": dc, "grant_type": "urn:ietf:params:oauth:grant-type:device_code"},
        )
        if isinstance(body, dict) and body.get("access_token"):
            verified = self.set_token(str(body["access_token"]), source="device-flow")
            return {"status": "authorized", **verified}
        err = str((body or {}).get("error") or "")
        if err in ("authorization_pending", "slow_down"):
            return {"status": "pending", "error": err, "interval": int((body or {}).get("interval") or 5)}
        return {"status": "error", "error": err or f"http_{code}", "description": str((body or {}).get("error_description") or "Authorization failed.")}

    def inspect_status(self) -> Dict[str, Any]:
        tok, src = self.resolve_token_and_source()
        gh_installed = bool(shutil.which("gh"))
        with self._lock:
            token_cfg = bool(self._token)
            cid = self._oauth_client_id or os.environ.get("REPO_SCORE_GITHUB_CLIENT_ID", "").strip()
        base: Dict[str, Any] = {
            "connected": False, "authMethod": src, "login": None, "displayName": None, "scopes": [],
            "ghCliInstalled": gh_installed, "tokenConfigured": token_cfg,
            "oauthClientIdConfigured": bool(cid), "oauthClientId": cid or None,
            "rateLimitRemaining": None,
            "statePath": str(self.path).replace("\\", "/") if self.path else None,
            "error": None,
        }
        if tok:
            try:
                code, hdrs, body = self._http("https://api.github.com/user", headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"})
                if code == 200 and isinstance(body, dict) and body.get("login"):
                    rl = hdrs.get("x-ratelimit-remaining")
                    base.update({
                        "connected": True,
                        "login": str(body.get("login")),
                        "displayName": str(body.get("name") or body.get("login")),
                        "scopes": [s.strip() for s in hdrs.get("x-oauth-scopes", "").split(",") if s.strip()],
                        "rateLimitRemaining": int(rl) if (rl and str(rl).isdigit()) else None,
                    })
                else:
                    base["error"] = f"GitHub API returned HTTP {code}"
            except Exception as exc:
                base["error"] = str(exc)[:180]
            return base
        if gh_installed:
            rc, user_out = _run_text(["gh", "api", "user"])
            if rc == 0 and user_out:
                try:
                    u = json.loads(user_out)
                    _, st_out = _run_text(["gh", "auth", "status"])
                    base.update({
                        "connected": bool(u.get("login")),
                        "login": u.get("login"),
                        "displayName": u.get("name") or u.get("login"),
                        "scopes": _parse_gh_cli_scopes(st_out),
                    })
                    return base
                except json.JSONDecodeError:
                    pass
            base["error"] = "gh CLI installed but not authenticated (`gh auth login`)."
        return base


def fetch_repo_github_ops(
    repo_root: str | Path,
    auth_runtime: Optional[GitHubAuthRuntime] = None,
    *,
    fetcher: Optional[Callable[[str], Any]] = None,
) -> Dict[str, Any]:
    """Combines `collect_live_operational_evidence` with detailed recent CI runs and open PRs."""
    remote = parse_github_remote(repo_root)
    git_dir = Path(remote["gitDir"])
    tok, auth_src = auth_runtime.resolve_token_and_source() if auth_runtime else ((os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip() or None, "env-token" if (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")) else ("gh-cli" if shutil.which("gh") else "none"))
    eff_fetch = fetcher or (lambda ep: _fetch_gh_json(ep, git_dir, token=tok, timeout_sec=10))
    ev = collect_live_operational_evidence(git_dir, fetcher=eff_fetch)

    recent_runs: List[Dict[str, Any]] = []
    open_prs: List[Dict[str, Any]] = []
    err: Optional[str] = None
    if remote["detected"]:
        owner, repo = remote["owner"], remote["repo"]
        runs_raw = eff_fetch(f"repos/{owner}/{repo}/actions/runs?per_page=10")
        if isinstance(runs_raw, dict) and isinstance(runs_raw.get("workflow_runs"), list):
            recent_runs = [{"id": r.get("id"), "name": r.get("name") or "workflow", "branch": r.get("head_branch") or "", "event": r.get("event") or "", "status": r.get("status") or "", "conclusion": r.get("conclusion"), "durationSec": _run_duration_sec(r), "htmlUrl": r.get("html_url") or "", "createdAt": r.get("created_at") or ""} for r in runs_raw["workflow_runs"][:10] if isinstance(r, dict)]
        prs_raw = eff_fetch(f"repos/{owner}/{repo}/pulls?state=open&per_page=15")
        if isinstance(prs_raw, list):
            open_prs = [{"number": p.get("number"), "title": p.get("title") or "", "state": p.get("state") or "open", "draft": bool(p.get("draft")), "headBranch": (p.get("head") or {}).get("ref") or "", "baseBranch": (p.get("base") or {}).get("ref") or "", "author": (p.get("user") or {}).get("login") or "", "htmlUrl": p.get("html_url") or "", "updatedAt": p.get("updated_at") or "", "createdAt": p.get("created_at") or ""} for p in prs_raw[:15] if isinstance(p, dict)]
        if not ev.get("connected"):
            err = "Could not reach GitHub API for this remote (check auth in Settings -> Integrations)."

    return {
        "repoName": git_dir.name,
        "remoteDetected": bool(remote["detected"]),
        "githubRepo": ev.get("githubRepo"),
        "remoteUrl": remote.get("remoteUrl"),
        "connected": bool(ev.get("connected")),
        "authSource": auth_src if ev.get("connected") else "local-git-only",
        "collectedAt": ev.get("collectedAt"),
        "localGit": ev.get("localGit"),
        "ciActions": ev.get("ciActions"),
        "pullRequests": ev.get("pullRequests"),
        "issues": ev.get("issues"),
        "operationalScores": ev.get("operationalScores"),
        "recentRuns": recent_runs,
        "openPullRequests": open_prs,
        "error": err,
    }


__all__ = ["GitHubAuthRuntime", "fetch_repo_github_ops"]
