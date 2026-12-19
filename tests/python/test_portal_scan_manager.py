"""Unit & Live HTTP Integration Tests for Web Directory & Ollama Scan Manager."""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard import (  # noqa: E402
    WorkspaceRegistry,
    audit_command_center_surface,
    create_portal_server,
    generate_target_repo_feedback_report,
    inspect_ollama_status,
    render_portfolio_portal_html,
)


def _http_json(url: str, method: str = "GET", payload: dict | None = None) -> tuple[int, dict]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8") or "{}")


class TestPortalScanManager(unittest.TestCase):
    def test_01_workspace_registry_add_dedupe_invalid_and_remove(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            r1 = Path(tmp) / "alpha"
            r2 = Path(tmp) / "beta"
            r1.mkdir(parents=True)
            r2.mkdir(parents=True)
            reg = WorkspaceRegistry([r1])
            self.assertEqual(len(reg.list_workspaces()), 1)

            dup = reg.add_workspace(r1)
            self.assertEqual(dup["name"], "alpha")
            self.assertEqual(len(reg.list_workspaces()), 1)

            added = reg.add_workspace(r2)
            self.assertEqual(added["name"], "beta")
            self.assertEqual(len(reg.list_workspaces()), 2)

            with self.assertRaises(ValueError):
                reg.add_workspace(Path(tmp) / "does-not-exist")

            self.assertTrue(reg.remove_workspace("beta"))
            self.assertTrue(r2.is_dir())
            self.assertEqual(len(reg.list_workspaces()), 1)

    def test_02_ollama_status_unreachable_returns_clean_json(self) -> None:
        res = inspect_ollama_status("http://127.0.0.1:1")
        self.assertFalse(res["reachable"])
        self.assertEqual(res["installedCount"], 0)
        self.assertTrue(res["recommendedPrimary"])
        self.assertTrue(res["recommendedAdversarial"])

    def test_03_live_portal_workspaces_ollama_and_scan_endpoints(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            r1 = Path(tmp) / "repo-one"
            r2 = Path(tmp) / "repo-two"
            for r in (r1, r2):
                (r / "src").mkdir(parents=True)
                (r / "README.md").write_text(f"# {r.name}\n", encoding="utf-8")
                (r / "src" / "main.py").write_text("def run():\n    return 1\n", encoding="utf-8")

            httpd = create_portal_server([r1], port=0)
            port = httpd.server_address[1]
            base = f"http://127.0.0.1:{port}"
            th = threading.Thread(target=httpd.serve_forever, daemon=True)
            th.start()
            try:
                st, ws0 = _http_json(f"{base}/api/workspaces")
                self.assertEqual(st, 200)
                self.assertEqual([w["name"] for w in ws0["workspaces"]], ["repo-one"])

                st_bad, err_bad = _http_json(f"{base}/api/workspaces", "POST", {"path": str(Path(tmp) / "missing")})
                self.assertEqual(st_bad, 400)
                self.assertFalse(err_bad["ok"])

                st_add, add_res = _http_json(f"{base}/api/workspaces", "POST", {"path": str(r2)})
                self.assertEqual(st_add, 201)
                self.assertEqual(add_res["workspace"]["name"], "repo-two")

                st_oll, oll_res = _http_json(f"{base}/api/ollama/status?url=http://127.0.0.1:1")
                self.assertEqual(st_oll, 200)
                self.assertFalse(oll_res["reachable"])

                st_sync, scan_sync = _http_json(
                    f"{base}/api/scan",
                    "POST",
                    {"repo": "repo-two", "profile": "lite", "mode": "static", "asyncRun": False, "skipOpsLive": True},
                )
                self.assertEqual(st_sync, 200)
                self.assertEqual(scan_sync["job"]["status"], "completed")
                self.assertGreater(scan_sync["job"]["result"]["finalScore"], 0)
                self.assertTrue((r2 / ".repo-scoring" / "reports" / "repo-two-feedback-report.html").is_file())

                st_async, scan_async = _http_json(
                    f"{base}/api/scan",
                    "POST",
                    {"repo": "repo-two", "profile": "lite", "mode": "static", "asyncRun": True, "skipOpsLive": True},
                )
                self.assertEqual(st_async, 202)
                jid = scan_async["job"]["jobId"]
                final_job = scan_async["job"]
                for _ in range(40):
                    _, polled = _http_json(f"{base}/api/scan?jobId={jid}")
                    final_job = polled
                    if polled["status"] in ("completed", "failed"):
                        break
                    time.sleep(0.15)
                self.assertEqual(final_job["status"], "completed")

                st_del, del_res = _http_json(f"{base}/api/workspaces?name=repo-two", "DELETE")
                self.assertEqual(st_del, 200)
                self.assertTrue(del_res["ok"])
                self.assertTrue(r2.is_dir())
            finally:
                httpd.shutdown()
                httpd.server_close()

    def test_04_portal_with_scan_manager_keeps_12_point_ux_and_zero_jargon(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "ui-scan-demo"
            (repo / "src").mkdir(parents=True)
            (repo / "README.md").write_text("# Demo\n", encoding="utf-8")
            (repo / "src" / "app.py").write_text("def ok():\n    return 1\n", encoding="utf-8")
            dossier = generate_target_repo_feedback_report(repo, save_to_db=False, include_ops_live=False)
            html_out = render_portfolio_portal_html([{"root": repo, "reportsDir": repo / ".repo-scoring" / "reports", "dossier": dossier}])
            self.assertIn("scan-manager-panel", html_out)
            self.assertIn("ws-path-input", html_out)
            self.assertIn("scan-primary-model", html_out)
            cmd = audit_command_center_surface(html_out, "command-center-portal")
            self.assertEqual(cmd["score"], 10.0, msg=cmd["improvements"])
            for jargon in ("enterprise-strict", "next-step", "quarterly", "aaa-north-star"):
                self.assertNotIn(jargon, html_out)


if __name__ == "__main__":
    unittest.main()
