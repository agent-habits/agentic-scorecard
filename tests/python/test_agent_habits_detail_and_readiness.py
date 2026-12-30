"""Tests for H5/H7 repo-readiness probes and rich Agent Habits API v1 payloads."""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

_SRC_PY = str(Path(__file__).resolve().parents[2] / "src" / "python")
if _SRC_PY not in sys.path:
    sys.path.insert(0, _SRC_PY)

from agentic_scorecard.habits_view import build_habits_matrix_v1
from agentic_scorecard.portal_server import create_portal_server
from agentic_scorecard.probes_habits import evaluate_habit_readiness_probes


def _stub_dossier(repo_name: str, repo_root: Path) -> dict:
    return {
        "repoName": repo_name,
        "targetRepo": str(repo_root).replace("\\", "/"),
        "comprehensiveReport": {
            "summary": {"finalScore": 6.4, "tier": "C"},
            "disciplines": [{
                "id": "agent-habits", "title": "Agent Habits", "score": 6.4, "weight": 1.5,
                "domains": [
                    {
                        "id": "habits.h1-clearly-bounded-role", "title": "H1", "score": 8.0,
                        "categories": [{"id": "c1", "criteria": [
                            {"id": "habits.cfg.bounded-role-and-explicit-constraints", "title": "H1 Bounded", "score": 8.0, "evidence": ["Found AGENTS.md"]},
                        ]}],
                    },
                    {
                        "id": "habits.h5-optimizes-for-system-outcomes", "title": "H5", "score": 6.2,
                        "categories": [{"id": "c5", "criteria": [
                            {"id": "habits.h5.system-health-and-handoff-clarity", "title": "H5 Clarity", "score": 6.2, "evidence": ["Basic README"], "detractors": [{"issue": "No PR handoff template"}], "nextSteps": [{"action": "Add PR template"}]},
                        ]}],
                    },
                ],
            }],
        },
    }


class AgentHabitsDetailAndReadinessTests(unittest.TestCase):
    def test_graduated_h5_h7_readiness_probes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            # 1. Minimal repo
            bare = Path(tmp) / "bare"
            bare.mkdir()
            r_bare = evaluate_habit_readiness_probes(bare)
            self.assertEqual(r_bare["habits.h5.outcome-config-and-planning"]["score"], 3.6)
            self.assertEqual(r_bare["habits.h7.accountability-config-and-planning"]["score"], 3.6)

            # 2. Planned-only repo (docs + AGENTS.md + SECURITY.md)
            planned = Path(tmp) / "planned"
            (planned / "docs").mkdir(parents=True)
            (planned / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
            (planned / "README.md").write_text("# Demo\n", encoding="utf-8")
            (planned / "SECURITY.md").write_text("# Security\n", encoding="utf-8")
            r_plan = evaluate_habit_readiness_probes(planned)
            self.assertEqual(r_plan["habits.h5.outcome-config-and-planning"]["score"], 5.0)
            self.assertEqual(r_plan["habits.h7.accountability-config-and-planning"]["score"], 5.0)

            # 3. Configured + CI repo (all 4 signals met, capped at 8.5 without live ops)
            full = Path(tmp) / "full"
            (full / ".github" / "workflows").mkdir(parents=True)
            (full / "tests").mkdir()
            (full / "docs" / "templates" / "operational").mkdir(parents=True)
            (full / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
            (full / "CONTRIBUTING.md").write_text("# Contributing\n", encoding="utf-8")
            (full / "CHANGELOG.md").write_text("# Changelog\n", encoding="utf-8")
            (full / "SECURITY.md").write_text("# Security\n", encoding="utf-8")
            (full / "agentic-scorecard.config.json").write_text("{}\n", encoding="utf-8")
            (full / ".github" / "CODEOWNERS").write_text("* @owner\n", encoding="utf-8")
            (full / ".github" / "PULL_REQUEST_TEMPLATE.md").write_text("## Checklist\n", encoding="utf-8")
            (full / ".github" / "workflows" / "ci.yml").write_text("name: ci\n", encoding="utf-8")
            r_full = evaluate_habit_readiness_probes(full)
            self.assertEqual(r_full["habits.h5.outcome-config-and-planning"]["score"], 8.5)
            self.assertEqual(r_full["habits.h7.accountability-config-and-planning"]["score"], 8.5)
            self.assertLess(r_full["habits.h5.outcome-config-and-planning"]["score"], 9.0)

    def test_habits_matrix_hydrates_criteria_findings_and_readiness_scores(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "demo"
            rep_dir = repo / ".repo-scoring" / "reports"
            rep_dir.mkdir(parents=True)
            (repo / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
            (repo / "README.md").write_text("# Demo\n", encoding="utf-8")
            (repo / "CHANGELOG.md").write_text("# Log\n", encoding="utf-8")
            dossier = _stub_dossier("demo", repo)
            (rep_dir / "demo-feedback-report.json").write_text(json.dumps(dossier), encoding="utf-8")

            env_fn = lambda p, source="saved-run": {"source": source, **p}
            res = build_habits_matrix_v1([{"root": repo, "slug": "demo", "dossier": dossier}], envelope_fn=env_fn)
            by_id = {h["habitId"]: h for h in res["habits"]}
            self.assertEqual(len(by_id), 7)

            h5 = by_id["habits.h5-optimizes-for-system-outcomes"]
            h7 = by_id["habits.h7-visible-accountability"]
            self.assertFalse(h5["needsOperationalData"])
            self.assertTrue(h5["hasOperationalTrack"])
            self.assertIsNotNone(h5["avgScore"])
            self.assertFalse(h7["needsOperationalData"])
            self.assertTrue(h7["hasOperationalTrack"])
            self.assertIsNotNone(h7["avgScore"])
            self.assertTrue(any(c["id"] == "habits.h5.outcome-config-and-planning" and c["evidence"] for c in h5["criteria"]))
            self.assertTrue(any(c["id"] == "habits.h7.accountability-config-and-planning" and c["evidence"] for c in h7["criteria"]))
            self.assertTrue(h5["whySummary"])
            self.assertGreaterEqual(h5["findingsCount"], 1)

            # Live HTTP endpoints
            srv = create_portal_server([repo], port=0, portal_mode="next")
            port = srv.server_address[1]
            t = threading.Thread(target=srv.serve_forever, daemon=True)
            t.start()
            try:
                for path in ("/api/v1/habits", "/api/v1/repos/demo/habits"):
                    with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}") as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                        h5_http = next(x for x in data["habits"] if x["habitId"] == "habits.h5-optimizes-for-system-outcomes")
                        self.assertFalse(h5_http["needsOperationalData"])
                        self.assertIsNotNone(h5_http["avgScore"])
                        self.assertTrue(h5_http["criteria"])
            finally:
                srv.shutdown()
                srv.server_close()


if __name__ == "__main__":
    unittest.main()
