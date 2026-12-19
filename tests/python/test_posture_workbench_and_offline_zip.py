"""Tests for Ox-Style Active Posture Workbench, Triage Actions, Suggested Diffs & Offline ZIP."""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import unittest
import urllib.request
import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

import agentic_scorecard  # noqa: E402


def _make_repo(root: Path) -> None:
    (root / "src").mkdir(parents=True, exist_ok=True)
    (root / "sandbox_wip").mkdir(parents=True, exist_ok=True)
    (root / "README.md").write_text("# Workbench Test\n\nMinimal target.\n", encoding="utf-8", newline="\n")
    (root / "src" / "app.py").write_text('"""Main."""\n\n\ndef run() -> int:\n    return 1\n', encoding="utf-8", newline="\n")
    (root / "sandbox_wip" / "spike.py").write_text("x = 1\n", encoding="utf-8", newline="\n")


class TestPostureWorkbenchAndOfflineZip(unittest.TestCase):
    def test_01_headless_config_triage_rubric_catalog_and_integrations(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "wb-repo"
            _make_repo(repo)

            cat = agentic_scorecard.build_rubric_explorer_catalog(repo)
            self.assertEqual(cat["disciplineCount"], 20)
            self.assertGreaterEqual(cat["totalCriteria"], 149)
            self.assertIn("--- ", cat["disciplines"][0]["criteria"][0]["suggestedDiff"])

            reg = agentic_scorecard.apply_component_triage_action(repo, "register", "src", maturity="production", tags=["core"])
            self.assertTrue(reg["ok"])
            dip = agentic_scorecard.apply_component_triage_action(repo, "allow-dip", "sandbox_wip")
            self.assertTrue(dip["ok"])
            exc = agentic_scorecard.apply_component_triage_action(repo, "exclude", "dist")
            self.assertIn("dist/**", exc["config"]["excludePaths"])

            upd = agentic_scorecard.update_repo_posture_config(repo, {"profile": "standard", "minimumPassScore": 7.0, "disabledDisciplines": ["artistic-audiovisual"]})
            self.assertEqual(upd["config"]["profile"], "standard")
            self.assertIn("artistic-audiovisual", upd["config"]["disabledDisciplines"])

            integ = agentic_scorecard.build_integrations_and_stubs_catalog(repo)
            self.assertEqual(integ["stubCount"], 0)
            self.assertEqual(integ["comingSoonCount"], 1)
            self.assertTrue(any(i["id"] == "offline-zip" and i["status"] == "ACTIVE" for i in integ["integrations"]))
            self.assertTrue(any(i["id"] == "ci-provenance-telemetry" and i["status"] == "CONFIGURABLE" for i in integ["integrations"]))

            agentic_scorecard.write_operational_feed_template(repo, "ci-provenance-telemetry")
            feeds = agentic_scorecard.ingest_local_operational_feeds(repo)
            self.assertEqual(feeds["activeCount"], 1)
            self.assertEqual(feeds["invalidCount"], 0)
            integ_after = agentic_scorecard.build_integrations_and_stubs_catalog(repo)
            self.assertTrue(any(i["id"] == "ci-provenance-telemetry" and i["status"] == "ACTIVE" for i in integ_after["integrations"]))

            bad_feed = repo / ".scorecard" / "operational" / "ticket-telemetry.json"
            bad_feed.write_text("{broken", encoding="utf-8")
            feeds_bad = agentic_scorecard.ingest_local_operational_feeds(repo)
            self.assertEqual(feeds_bad["invalidCount"], 1)

    def test_02_live_portal_workbench_http_apis_and_offline_zip_download(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "portal-wb"
            _make_repo(repo)
            agentic_scorecard.evaluate_workspace_repos([repo], profile="lite", include_live_llm=False)

            server = agentic_scorecard.create_portal_server([repo], port=0)
            port = server.server_address[1]
            t = threading.Thread(target=server.serve_forever, daemon=True)
            t.start()
            try:
                base = f"http://127.0.0.1:{port}"
                with urllib.request.urlopen(f"{base}/api/rubric-catalog?repo={repo.name}", timeout=10) as r:
                    rc = json.loads(r.read().decode("utf-8"))
                    self.assertEqual(rc["disciplineCount"], 20)

                with urllib.request.urlopen(f"{base}/api/integrations?repo={repo.name}", timeout=10) as r:
                    ic = json.loads(r.read().decode("utf-8"))
                    self.assertEqual(ic["stubCount"], 0)
                    self.assertGreaterEqual(ic["configurableCount"], 3)

                req_cfg = urllib.request.Request(
                    f"{base}/api/repo-config",
                    data=json.dumps({"repo": repo.name, "updates": {"profile": "standard", "maxFileLines": 300}}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req_cfg, timeout=10) as r:
                    cfg_resp = json.loads(r.read().decode("utf-8"))
                    self.assertTrue(cfg_resp["ok"])
                    self.assertEqual(cfg_resp["config"]["maxFileLines"], 300)

                req_tr = urllib.request.Request(
                    f"{base}/api/triage-action",
                    data=json.dumps({"repo": repo.name, "action": "allow-dip", "componentPath": "sandbox_wip"}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req_tr, timeout=10) as r:
                    tr_resp = json.loads(r.read().decode("utf-8"))
                    self.assertTrue(tr_resp["ok"])

                with urllib.request.urlopen(f"{base}/api/export-zip?repo={repo.name}&tier=lite&disciplines=agent-habits&agents=0&docs=0", timeout=10) as r:
                    zbytes = r.read()
                    zfile = Path(tmp) / "dl.zip"
                    zfile.write_bytes(zbytes)
                    with zipfile.ZipFile(zfile, "r") as zf:
                        names = set(zf.namelist())
                        self.assertIn("MANIFEST.json", names)
                        self.assertIn("agentic-scorecard.config.json", names)
                        manifest = json.loads(zf.read("MANIFEST.json").decode("utf-8"))
                        self.assertEqual(manifest["bundleOptions"]["tier"], "lite")
                        self.assertEqual(manifest["bundleOptions"]["disciplines"], ["agent-habits"])
                        self.assertFalse(manifest["bundleOptions"]["includeAgents"])
                        self.assertFalse(manifest["bundleOptions"]["includeDocs"])
                        self.assertFalse(any(n.startswith(".agents/") for n in names))
                        self.assertTrue(any(n.startswith("rubrics/disciplines/agent-habits/") for n in names))
                        self.assertFalse(any(n.startswith("rubrics/disciplines/security/") for n in names))
            finally:
                server.shutdown()
                server.server_close()

        self.assertFalse((ROOT_DIR / "docs" / "site" / "assets").exists())
        self.assertFalse((ROOT_DIR / "docs" / "site" / "downloads" / "agentic-scorecard-offline-kit.zip").exists())


if __name__ == "__main__":
    unittest.main()
