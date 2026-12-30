"""Tests for local branch delta scanning, GitHub local auth, and API v1 routes."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, Tuple
from unittest.mock import patch

from agentic_scorecard.api_v1 import ApiV1Router
from agentic_scorecard.branch_scanner import list_repo_branches, scan_branch_delta
from agentic_scorecard.github_integration import GitHubAuthRuntime, fetch_repo_github_ops
from agentic_scorecard.governance_store import GovernancePolicyStore
from agentic_scorecard.scan_manager import PortalScanManager, WorkspaceRegistry


def _git(repo: Path, *args: str) -> str:
    res = subprocess.run(["git", *args], cwd=str(repo), capture_output=True, text=True, check=True)
    return res.stdout.strip()


def _init_temp_git_repo(root: Path) -> None:
    _git(root, "init", "-b", "main")
    _git(root, "config", "user.email", "test@example.com")
    _git(root, "config", "user.name", "Tester")
    (root / "README.md").write_text("# Demo Repo\n", encoding="utf-8")
    (root / "app.py").write_text("def greet():\n    return 'hello'\n", encoding="utf-8")
    _git(root, "add", ".")
    _git(root, "commit", "-m", "initial commit")
    _git(root, "checkout", "-b", "feat/demo")
    (root / "feature.py").write_text("def extra():\n    return 42\n", encoding="utf-8")
    _git(root, "add", ".")
    _git(root, "commit", "-m", "add feature module")
    _git(root, "checkout", "main")
    # Dirty working tree sentinel that must never be touched by non-destructive worktree scan.
    (root / "dirty.txt").write_text("keep-me-untouched\n", encoding="utf-8")


class BranchScannerAndGitHubOpsTests(unittest.TestCase):
    def test_branch_listing_and_non_destructive_worktree_scan(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "demo-repo"
            repo.mkdir()
            _init_temp_git_repo(repo)

            listing = list_repo_branches(repo, default_base="main")
            self.assertEqual(listing["baseBranch"], "main")
            self.assertEqual(listing["currentBranch"], "main")
            self.assertEqual(listing["dirtyWorkingTreeCount"], 1)
            by_name = {b["name"]: b for b in listing["branches"]}
            self.assertIn("feat/demo", by_name)
            self.assertEqual(by_name["feat/demo"]["aheadCount"], 1)
            self.assertEqual(by_name["feat/demo"]["behindCount"], 0)
            self.assertEqual(by_name["feat/demo"]["changedFilesCount"], 1)
            self.assertTrue(by_name["feat/demo"]["hasDelta"])

            fake_dossier = {
                "repoName": "demo-repo",
                "targetRepo": str(repo),
                "comprehensiveReport": {
                    "summary": {"finalScore": 7.4, "gatekeepersPassed": True, "gateAction": "PASS", "tier": "B"},
                    "disciplineResults": [],
                },
            }
            with patch("agentic_scorecard.branch_scanner.generate_target_repo_feedback_report", return_value=fake_dossier) as mock_gen, \
                 patch("agentic_scorecard.branch_scanner.normalize_repo_findings", return_value=[{"id": "f1", "location": "feature.py:1", "title": "Sample"}]):
                result = scan_branch_delta(repo, "feat/demo", base_branch="main", min_score=6.5)
                called_path = Path(mock_gen.call_args.args[0]).resolve()
                self.assertNotEqual(called_path, repo.resolve())
                self.assertTrue(result["evaluatedViaWorktree"])
                self.assertEqual(result["branch"], "feat/demo")
                self.assertEqual(result["changedFileFindingsCount"], 1)
                self.assertEqual(result["score"], 7.4)

            # Working tree branch and dirty sentinel remain intact.
            self.assertEqual(_git(repo, "rev-parse", "--abbrev-ref", "HEAD"), "main")
            self.assertEqual((repo / "dirty.txt").read_text(encoding="utf-8"), "keep-me-untouched\n")

    def test_github_auth_token_masking_and_device_flow(self) -> None:
        secret = "ghp_" + "super_secret_token_value_" + "12345"
        device_tok = "gho_" + "device_tok_999"
        poll_calls = {"n": 0}

        def fake_http(url: str, **kwargs: Any) -> Tuple[int, Dict[str, str], Any]:
            if url == "https://api.github.com/user":
                auth = (kwargs.get("headers") or {}).get("Authorization", "")
                if auth == f"Bearer {secret}" or auth == f"Bearer {device_tok}":
                    return 200, {"x-oauth-scopes": "repo, read:org", "x-ratelimit-remaining": "4999"}, {"login": "octocat", "name": "The Octocat"}
                return 401, {}, {"message": "Bad credentials"}
            if url == "https://github.com/login/device/code":
                return 200, {}, {"device_code": "dc-123", "user_code": "ABCD-1234", "verification_uri": "https://github.com/login/device", "expires_in": 900, "interval": 5}
            if url == "https://github.com/login/oauth/access_token":
                poll_calls["n"] += 1
                if poll_calls["n"] == 1:
                    return 200, {}, {"error": "authorization_pending"}
                return 200, {}, {"access_token": device_tok}
            return 404, {}, {}

        with tempfile.TemporaryDirectory() as tmp:
            rt = GitHubAuthRuntime(Path(tmp), http_fn=fake_http)
            res = rt.set_token(secret)
            self.assertTrue(res["connected"])
            self.assertEqual(res["login"], "octocat")
            self.assertNotIn(secret, json.dumps(res))

            status = rt.inspect_status()
            self.assertTrue(status["connected"])
            self.assertEqual(status["authMethod"], "app-token")
            self.assertNotIn(secret, json.dumps(status))

            cleared = rt.clear_token()
            self.assertFalse(cleared["tokenConfigured"])

            rt.set_oauth_client_id("Ov23liTestClient")
            started = rt.start_device_flow()
            self.assertEqual(started["userCode"], "ABCD-1234")
            p1 = rt.poll_device_flow(started["deviceCode"])
            self.assertEqual(p1["status"], "pending")
            p2 = rt.poll_device_flow(started["deviceCode"])
            self.assertEqual(p2["status"], "authorized")
            self.assertEqual(p2["authMethod"], "device-flow")
            self.assertNotIn("gho_device_tok_999", json.dumps(p2))

    def test_fetch_repo_github_ops_and_api_v1_routes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "demo-repo"
            repo.mkdir()
            _init_temp_git_repo(repo)
            _git(repo, "remote", "add", "origin", "https://github.com/acme/demo-repo.git")

            def fake_fetch(ep: str) -> Any:
                if "actions/runs" in ep:
                    return {"workflow_runs": [{"id": 101, "name": "CI", "head_branch": "main", "event": "push", "status": "completed", "conclusion": "success", "html_url": "https://github.com/acme/demo-repo/actions/runs/101", "created_at": "2026-12-01T10:00:00Z", "updated_at": "2026-12-01T10:01:00Z"}]}
                if "pulls?state=open" in ep:
                    return [{"number": 7, "title": "Add feature", "state": "open", "draft": False, "head": {"ref": "feat/demo"}, "base": {"ref": "main"}, "user": {"login": "octocat"}, "html_url": "https://github.com/acme/demo-repo/pull/7", "updated_at": "2026-12-01T10:00:00Z", "created_at": "2026-12-01T09:00:00Z"}]
                if "pulls?state=all" in ep:
                    return [{"state": "open", "merged_at": None}]
                if "issues?state=open" in ep:
                    return [{"id": 1, "title": "Bug"}]
                return None

            ops = fetch_repo_github_ops(repo, fetcher=fake_fetch)
            self.assertTrue(ops["connected"])
            self.assertEqual(ops["githubRepo"], "acme/demo-repo")
            self.assertEqual(ops["ciActions"]["passRatePct"], 100.0)
            self.assertEqual(len(ops["recentRuns"]), 1)
            self.assertEqual(len(ops["openPullRequests"]), 1)
            self.assertEqual(ops["openPullRequests"][0]["headBranch"], "feat/demo")

            gov = GovernancePolicyStore(Path(tmp))
            gov.update_org({"defaultBaseBranch": "develop"})
            self.assertEqual(gov.resolve_effective_policy("demo-repo", repo)["defaultBaseBranch"], "develop")
            gov.update_org({"defaultBaseBranch": "main"})

            reg = WorkspaceRegistry([repo])
            mgr = PortalScanManager(reg, governance_store=gov)
            router = ApiV1Router(reg, mgr, lambda paths: [], governance_store=gov)

            code, _, body = router.handle_get("/api/v1/repos/demo-repo/branches", {}) or (0, "", b"")
            self.assertEqual(code, 200)
            data = json.loads(body.decode("utf-8"))
            self.assertEqual(data["baseBranch"], "main")
            self.assertGreaterEqual(data["branchCount"], 2)

            with patch.object(router._gh_auth, "inspect_status", return_value={"connected": True, "authMethod": "gh-cli", "login": "InbarRose"}):
                c2, _, b2 = router.handle_get("/api/v1/github/status", {}) or (0, "", b"")
                self.assertEqual(c2, 200)
                self.assertEqual(json.loads(b2.decode("utf-8"))["login"], "InbarRose")


if __name__ == "__main__":
    unittest.main()
