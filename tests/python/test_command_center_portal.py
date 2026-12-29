"""Unit tests for the `src/portal/` Command Center Sub-Project, 12-point UX Audit & Live APIs."""

from __future__ import annotations

import json
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

from agentic_scorecard import (
    audit_command_center_surface,
    audit_ui_surface_quality,
    create_portal_server,
    evaluate_components_and_anomalies,
    generate_target_repo_feedback_report,
    get_repo_root,
    render_portfolio_portal_html,
)


class TestCommandCenterPortal(unittest.TestCase):
    def test_01_portal_subproject_assets_and_component_scoring(self) -> None:
        root = get_repo_root()
        for rel in ("src/portal/README.md", "src/portal/ROADMAP.md", "src/portal/assets/command-center.css", "src/portal/assets/command-center.js", "docs/BRAND_IDENTITY.md", "docs/assets/brand/agentic-scorecard-mark.svg", "docs/assets/badges/practices-agent-habits.svg"):
            fp = root / rel
            self.assertTrue(fp.is_file(), f"Missing src/portal sub-project file: {rel}")
            self.assertLessEqual(len(fp.read_text(encoding="utf-8").splitlines()), 350)

        audit = evaluate_components_and_anomalies(root)
        self.assertEqual(audit["uncategorizedCount"], 0, msg=audit["anomalies"])
        self.assertEqual(audit["anomalyCount"], 0, msg=audit["anomalies"])
        self.assertGreaterEqual(audit["componentCount"], 18)
        by_id = {c["id"]: c for c in audit["components"]}
        self.assertIn("src/portal", by_id)
        self.assertIn("command-center", by_id["src/portal"]["tags"])
        self.assertIn("ui-web", by_id["src/portal"]["tags"])
        self.assertTrue(by_id["src/portal"]["categorized"])

    def test_02_command_center_12_point_ux_audit_and_zero_jargon(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "cc-demo"
            (repo / "src").mkdir(parents=True)
            (repo / "README.md").write_text("# Demo\n", encoding="utf-8")
            (repo / "src" / "main.py").write_text("def ok():\n    return 1\n", encoding="utf-8")
            dossier = generate_target_repo_feedback_report(repo, save_to_db=False, include_ops_live=False)
            html_out = render_portfolio_portal_html([{"root": repo, "reportsDir": repo / ".repo-scoring" / "reports", "dossier": dossier}])

            base_audit = audit_ui_surface_quality(html_out, "portal-ui")
            cmd_audit = audit_command_center_surface(html_out, "command-center-portal")
            self.assertGreaterEqual(base_audit["score"], 9.5, msg=base_audit["improvements"])
            self.assertEqual(cmd_audit["passedChecks"], 12, msg=cmd_audit["improvements"])
            self.assertEqual(cmd_audit["score"], 10.0)
            self.assertIn("Agentic Scorecard", html_out)
            self.assertIn("Agent Habits Ecosystem", html_out)
            for jargon in ("enterprise-strict", "next-step", "quarterly", "aaa-north-star"):
                self.assertNotIn(jargon, html_out)

    def test_03_live_portal_http_endpoints(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "cc-http"
            (repo / "src").mkdir(parents=True)
            (repo / "README.md").write_text("# HTTP Demo\n", encoding="utf-8")
            (repo / "src" / "app.py").write_text("def run():\n    return 42\n", encoding="utf-8")

            httpd = create_portal_server([repo], port=0)
            port = httpd.server_address[1]
            th = threading.Thread(target=httpd.serve_forever, daemon=True)
            th.start()
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=10) as r:
                    self.assertEqual(r.status, 200)
                    body = r.read().decode("utf-8")
                    self.assertIn("Agentic Scorecard", body)
                    self.assertIn("/assets/", body)

                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/v1/health", timeout=5) as r:
                    v1_h = json.loads(r.read().decode("utf-8"))
                    self.assertEqual(v1_h["portalMode"], "next")

                with urllib.request.urlopen(f"http://127.0.0.1:{port}/portal-assets/command-center.css", timeout=5) as r:
                    self.assertEqual(r.status, 200)
                    self.assertIn("--bg:#090b0e", r.read().decode("utf-8"))

                with urllib.request.urlopen(f"http://127.0.0.1:{port}/assets/brand/agentic-scorecard-mark.svg", timeout=5) as r:
                    self.assertEqual(r.status, 200)
                    self.assertIn("<svg", r.read().decode("utf-8"))

                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/portfolio", timeout=5) as r:
                    pf = json.loads(r.read().decode("utf-8"))
                    self.assertEqual(pf[0]["repoName"], "cc-http")

                with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/route-model?repo=cc-http&vram=16", timeout=5) as r:
                    rt = json.loads(r.read().decode("utf-8"))
                    self.assertIn("primaryChair", rt)

                req_gate = urllib.request.Request(f"http://127.0.0.1:{port}/api/pr-gate", data=json.dumps({"repo": "cc-http"}).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(req_gate, timeout=10) as r:
                    gt = json.loads(r.read().decode("utf-8"))
                    self.assertIn(gt["verdict"], ("PASS", "PASS_WITH_ADVISORY", "BLOCK"))

                req_sync = urllib.request.Request(f"http://127.0.0.1:{port}/api/sync-plan", data=json.dumps({"repo": "cc-http"}).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(req_sync, timeout=10) as r:
                    sp = json.loads(r.read().decode("utf-8"))
                    self.assertEqual(sp["mode"], "DRY_RUN_HUMAN_APPROVAL_REQUIRED")
            finally:
                httpd.shutdown()
                httpd.server_close()

            # Legacy deprecation window check
            leg = create_portal_server([repo], port=0, portal_mode="legacy")
            lport = leg.server_address[1]
            lth = threading.Thread(target=leg.serve_forever, daemon=True)
            lth.start()
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{lport}/", timeout=10) as r:
                    self.assertEqual(r.status, 200)
                    lbody = r.read().decode("utf-8")
                    self.assertIn("Command Center", lbody)
                    self.assertIn("cc-http", lbody)
            finally:
                leg.shutdown()
                leg.server_close()


if __name__ == "__main__":
    unittest.main()
