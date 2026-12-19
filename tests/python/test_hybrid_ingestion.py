"""Unit & Live API Tests for Dual-Mode:ro Mount & Content-Addressed Delta Upload API."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

from agentic_scorecard import (  # noqa: E402
    ContentAddressedWorkspaceStore,
    build_content_addressed_manifest,
    create_scoring_api_server,
    push_repo_delta_to_service,
)


class TestHybridIngestion(unittest.TestCase):
    def test_01_manifest_respects_gitignore_and_store_blocks_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "sample-repo"
            (repo / "src").mkdir(parents=True)
            (repo / ".gitignore").write_text("ignored_out/\n", encoding="utf-8")
            subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
            (repo / "ignored_out").mkdir()
            (repo / "ignored_out" / "skip.py").write_text("x = 1\n", encoding="utf-8")
            (repo / ".env").write_text("KEY=" + "secret\n", encoding="utf-8")
            (repo / "src" / "main.py").write_text('"""Main."""\ndef ok() -> int:\n    return 1\n', encoding="utf-8")

            manifest = build_content_addressed_manifest(repo)
            self.assertIn("src/main.py", manifest)
            self.assertNotIn(".env", manifest)
            self.assertNotIn("ignored_out/skip.py", manifest)

            store = ContentAddressedWorkspaceStore(Path(tmp) / "staging")
            with self.assertRaises(ValueError):
                store.apply_delta_payload({
                    "repoName": "sample-repo",
                    "manifestHashes": {"../escape.py": "a" * 64},
                    "changedFiles": [],
                })

    def test_02_live_http_delta_round_trip_and_ro_mount_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "delta-demo"
            (repo / "src").mkdir(parents=True)
            (repo / "README.md").write_text("# Delta Demo\n", encoding="utf-8")
            (repo / "src" / "a.py").write_text('"""A."""\ndef a() -> int:\n    return 1\n', encoding="utf-8")
            (repo / "src" / "b.py").write_text('"""B."""\ndef b() -> int:\n    return 2\n', encoding="utf-8")
            db_path = root / "svc" / "scores.db"

            srv = create_scoring_api_server(db_path, host="127.0.0.1", port=0)
            base = f"http://127.0.0.1:{srv.server_address[1]}"
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                cold = push_repo_delta_to_service(repo, base, profile="lite")
                self.assertTrue(cold["ok"])
                self.assertEqual(cold["clientDeltaStats"]["uploadedFiles"], 3)
                self.assertGreater(cold["finalScore"], 0)

                (repo / "src" / "a.py").write_text('"""A."""\ndef a() -> int:\n    return 42\n', encoding="utf-8")
                warm = push_repo_delta_to_service(repo, base, profile="lite")
                self.assertEqual(warm["clientDeltaStats"]["uploadedFiles"], 1)
                self.assertEqual(warm["clientDeltaStats"]["unchangedFiles"], 2)

                (repo / "src" / "b.py").unlink()
                deleted = push_repo_delta_to_service(repo, base, profile="lite")
                self.assertEqual(deleted["clientDeltaStats"]["deletedFiles"], 1)
                self.assertEqual(deleted["deltaStats"]["deletedFiles"], 1)

                req = urllib.request.Request(
                    f"{base}/v1/ingest",
                    data=json.dumps({"ingestionMode": "ro-mount", "mountPath": str(repo), "profile": "lite"}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=15) as resp:
                    ro_res = json.loads(resp.read().decode("utf-8"))
                self.assertTrue(ro_res["ok"])
                self.assertEqual(ro_res["ingestionMode"], "ro-mount")
                self.assertIsNotNone(ro_res["runId"])
            finally:
                srv.shutdown()
                srv.server_close()


if __name__ == "__main__":
    unittest.main()
