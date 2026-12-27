"""Contract and unit tests for verdicts, findings, finding_state & `/api/v1/*`."""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "python"))

import agentic_scorecard  # noqa: E402
from agentic_scorecard.finding_state import apply_finding_triage, load_finding_states  # noqa: E402
from agentic_scorecard.findings import (  # noqa: E402
    compute_finding_id,
    export_findings,
    normalize_repo_findings,
    query_findings,
)
from agentic_scorecard.verdicts import normalize_verdict, score_band  # noqa: E402

SCHEMA_DIR = ROOT_DIR / "src" / "portal" / "api-schema"


def _make_repo(root: Path) -> None:
    (root / "src").mkdir(parents=True, exist_ok=True)
    (root / "README.md").write_text("# API v1 Demo\n\nMinimal target.\n", encoding="utf-8", newline="\n")
    (root / "src" / "app.py").write_text('"""Demo."""\n\n\ndef run() -> int:\n    return 1\n', encoding="utf-8", newline="\n")


def _http_json(url: str, method: str = "GET", payload: dict | None = None) -> tuple[int, dict]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8")
        return exc.code, json.loads(body) if body.strip().startswith("{") else {"raw": body}


def _check_envelope(tc: unittest.TestCase, payload: dict, source: str | None = None) -> None:
    tc.assertEqual(payload.get("apiVersion"), "1.0")
    tc.assertTrue(payload.get("generatedAt"))
    tc.assertIn(payload.get("source"), ("saved-run", "live", "cache"))
    if source:
        tc.assertEqual(payload.get("source"), source)


def _check_finding_schema(tc: unittest.TestCase, f: dict) -> None:
    req = ("id", "repo", "type", "severity", "status", "ruleId", "title", "priorityIndex", "effort", "estimatedGain", "evidence", "remediation", "actions")
    for k in req:
        tc.assertIn(k, f, f"Missing finding field {k}")
    tc.assertRegex(f["id"], r"^fnd-[0-9a-f]{16}$")
    tc.assertIn(f["type"], ("required_check", "criterion_gap", "component_anomaly", "structural_lint", "operational_gap"))
    tc.assertIn(f["severity"], ("critical", "high", "medium", "low"))
    tc.assertIn(f["status"], ("open", "accepted_risk", "dismissed", "exported"))
    tc.assertIn(f["effort"], ("S", "M", "L"))


class TestPortalApiV1AndFindings(unittest.TestCase):
    def test_01_all_api_schemas_are_valid_json_draft_2020_12(self) -> None:
        names = (
            "envelope.schema.json", "health.schema.json", "portfolio.schema.json",
            "finding.schema.json", "findings-list.schema.json", "repo-summary.schema.json",
            "scan-job.schema.json", "gate-run.schema.json",
        )
        for fn in names:
            p = SCHEMA_DIR / fn
            self.assertTrue(p.is_file(), f"Missing schema {fn}")
            doc = json.loads(p.read_text(encoding="utf-8"))
            self.assertIn("2020-12", doc["$schema"])

    def test_02_verdicts_and_score_bands(self) -> None:
        self.assertEqual(score_band(None, 6.5), "not_scanned")
        self.assertEqual(score_band(6.49, 6.5), "block")
        self.assertEqual(score_band(6.5, 6.5), "hold")
        self.assertEqual(score_band(6.99, 6.5), "hold")
        self.assertEqual(score_band(7.0, 6.5), "pass")

        now = datetime.now(timezone.utc)
        old = (now - timedelta(days=20)).isoformat().replace("+00:00", "Z")
        fresh = (now - timedelta(days=1)).isoformat().replace("+00:00", "Z")

        self.assertEqual(normalize_verdict(None)["verdict"], "not_scanned")
        self.assertEqual(normalize_verdict({"finalScore": 7.8, "gatekeepersPassed": True, "gateAction": "PASS"}, last_scanned_at=fresh, now=now)["verdict"], "pass")
        self.assertEqual(normalize_verdict({"finalScore": 7.8, "gatekeepersPassed": True, "gateAction": "PASS WITH ADVISORY"}, last_scanned_at=fresh, now=now)["verdict"], "pass_advisory")
        self.assertEqual(normalize_verdict({"finalScore": 6.7, "gatekeepersPassed": True, "gateAction": "PASS"}, last_scanned_at=fresh, now=now)["verdict"], "hold")
        self.assertEqual(normalize_verdict({"finalScore": 6.2, "gatekeepersPassed": True, "gateAction": "PASS"}, last_scanned_at=fresh, now=now)["verdict"], "block")
        self.assertEqual(normalize_verdict({"finalScore": 8.0, "gatekeepersPassed": False, "failedGatekeepers": ["gk-1"]}, last_scanned_at=fresh, now=now)["verdict"], "block")
        self.assertEqual(normalize_verdict({"finalScore": 7.8, "gatekeepersPassed": True, "gateAction": "PASS"}, last_scanned_at=old, now=now)["verdict"], "stale")

    def test_03_findings_stable_ids_dedupe_query_export_and_state(self) -> None:
        fid1 = compute_finding_id("demo", "criterion_gap", "eng.solid.srp", "src/a.py", 20)
        fid2 = compute_finding_id("demo", "criterion_gap", "eng.solid.srp", "src\\a.py", 20)
        self.assertEqual(fid1, fid2)
        self.assertRegex(fid1, r"^fnd-[0-9a-f]{16}$")

        dossier = {
            "comprehensiveReport": {
                "summary": {"failedGatekeepers": ["eng.gate.1"]},
                "disciplines": [{
                    "id": "engineering-design", "weight": 1.5,
                    "domains": [{"categories": [{"criteria": [
                        {"id": "eng.c1", "title": "C1", "score": 4.8, "evidence": ["e1"], "nextSteps": ["Fix C1"]},
                        {"id": "habits.ops.1", "title": "Ops1", "score": 6.2, "evidenceSource": "external-operational", "evidence": ["no feed"]},
                    ]}]}],
                }],
            },
            "componentAudit": {"anomalies": [
                {"code": "LOW_SCORE", "path": "src", "severity": "medium", "message": "parent hit"},
                {"code": "LOW_SCORE", "path": "src/sub", "severity": "high", "message": "child hit"},
            ]},
            "structuralLint": {"violations": {"astLintIssues": [{"file": "src/x.py", "line": 42, "message": "bare except"}]}},
        }
        items = normalize_repo_findings("demo", dossier)
        anoms = [f for f in items if f["type"] == "component_anomaly"]
        self.assertEqual(len(anoms), 1, "Parent/child overlapping anomaly should deduplicate to child")
        self.assertEqual(anoms[0]["path"], "src/sub")
        for f in items:
            _check_finding_schema(self, f)

        q = query_findings(items, severity="high", sort="priority", page=1, page_size=10)
        self.assertGreaterEqual(q["total"], 1)
        self.assertIn("severity", q["facets"])
        self.assertIn("Finding", export_findings(items, "markdown"))
        self.assertIn("ruleId", export_findings(items, "csv"))
        drafts = export_findings(items, "issues")
        self.assertTrue(all(d["dryRun"] is True for d in drafts))

        with tempfile.TemporaryDirectory() as tmp:
            rp = Path(tmp)
            with self.assertRaises(ValueError):
                apply_finding_triage(rp, fid1, "dismiss", reason="")
            rec = apply_finding_triage(rp, fid1, "accept_risk", reason="Tracked for next sprint")
            self.assertEqual(rec["status"], "accepted_risk")
            loaded = load_finding_states(rp)
            self.assertEqual(loaded["states"][fid1]["status"], "accepted_risk")

    def test_04_live_api_v1_contracts_sse_gates_and_next_fail_loud(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "api-demo"
            _make_repo(repo)
            agentic_scorecard.evaluate_workspace_repos([repo], profile="comprehensive", include_live_llm=False)

            srv = agentic_scorecard.create_portal_server([repo], port=0, portal_mode="legacy")
            port = srv.server_address[1]
            t = threading.Thread(target=srv.serve_forever, daemon=True)
            t.start()
            base = f"http://127.0.0.1:{port}"
            try:
                st, h = _http_json(f"{base}/api/v1/health")
                self.assertEqual(st, 200); _check_envelope(self, h, "live"); self.assertEqual(h["status"], "ok")

                st, pf = _http_json(f"{base}/api/v1/portfolio")
                self.assertEqual(st, 200); _check_envelope(self, pf, "saved-run")
                self.assertEqual(len(pf["repos"]), 1); self.assertIn("heatmap", pf)

                st, rs = _http_json(f"{base}/api/v1/repos/{repo.name}")
                self.assertEqual(st, 200); _check_envelope(self, rs, "saved-run"); self.assertIn("verdict", rs)

                st, sc = _http_json(f"{base}/api/v1/repos/{repo.name}/scorecard")
                self.assertEqual(st, 200); _check_envelope(self, sc); self.assertTrue(sc["disciplines"])

                st, cd = _http_json(f"{base}/api/v1/repos/{repo.name}/criteria/eng.solid.srp.file-cohesion")
                self.assertEqual(st, 200); _check_envelope(self, cd); self.assertIsNotNone(cd["definition"])

                st, cp = _http_json(f"{base}/api/v1/repos/{repo.name}/components")
                self.assertEqual(st, 200); _check_envelope(self, cp)

                st, hist = _http_json(f"{base}/api/v1/repos/{repo.name}/history")
                self.assertEqual(st, 200); _check_envelope(self, hist)

                st, prev = _http_json(f"{base}/api/v1/repos/{repo.name}/config/preview", "POST", {"updates": {"maxFileLines": 280}})
                self.assertEqual(st, 200); self.assertIn("diff", prev)

                st, app = _http_json(f"{base}/api/v1/repos/{repo.name}/config", "PUT", {"updates": {"maxFileLines": 280}})
                self.assertEqual(st, 200); self.assertEqual(app["config"]["maxFileLines"], 280)

                st, fl = _http_json(f"{base}/api/v1/findings?pageSize=5")
                self.assertEqual(st, 200); _check_envelope(self, fl, "saved-run")
                self.assertGreaterEqual(fl["total"], 1)
                fid = fl["items"][0]["id"]
                _check_finding_schema(self, fl["items"][0])

                st, act = _http_json(f"{base}/api/v1/findings/{fid}/actions", "POST", {"action": "dismiss", "reason": "Verified false positive"})
                self.assertEqual(st, 200); self.assertEqual(act["triage"]["status"], "dismissed")

                st, exp = _http_json(f"{base}/api/v1/findings/export", "POST", {"format": "issues", "ids": [fid]})
                self.assertEqual(st, 200); self.assertEqual(exp["count"], 1)

                st, scan = _http_json(f"{base}/api/v1/scans", "POST", {"repo": repo.name, "profile": "lite", "asyncRun": False})
                self.assertEqual(st, 200); self.assertEqual(scan["status"], "completed")
                self.assertEqual(scan["progressPct"], 100)
                with urllib.request.urlopen(f"{base}/api/v1/scans/{scan['jobId']}/events", timeout=10) as r:
                    self.assertIn("text/event-stream", r.headers.get("Content-Type", ""))
                    sse_body = r.read().decode("utf-8")
                    self.assertIn("event: phase", sse_body)
                    self.assertIn("event: done", sse_body)

                st, gate = _http_json(f"{base}/api/v1/gates", "POST", {"repo": repo.name, "minScore": 5.0})
                self.assertEqual(st, 200); _check_envelope(self, gate, "live")
                self.assertIn("prCommentMarkdown", gate)

                st, cat = _http_json(f"{base}/api/v1/policy/catalog?tier=full-catalog")
                self.assertEqual(st, 200); self.assertEqual(cat["disciplineCount"], 21); self.assertEqual(cat["totalCriteria"], 169)

                st, hab = _http_json(f"{base}/api/v1/habits")
                self.assertEqual(st, 200); self.assertEqual(len(hab["habits"]), 7)
                self.assertIn("description", hab["habits"][0])
                self.assertIn("needsOperationalData", hab["habits"][0])

                st, prv = _http_json(f"{base}/api/v1/settings/providers")
                self.assertEqual(st, 200); self.assertIn("provider", prv)

                st, integ = _http_json(f"{base}/api/v1/settings/integrations")
                self.assertEqual(st, 200); self.assertIn("integrations", integ)

                with urllib.request.urlopen(f"{base}/api/v1/exports/offline-zip?tier=lite", timeout=15) as r:
                    self.assertEqual(r.headers.get("Content-Type"), "application/zip")
                    self.assertGreater(len(r.read()), 500)
            finally:
                srv.shutdown()
                srv.server_close()

            # Verify --portal next serves committed dist/ (SPA fallback + /assets/*) or fails loud with HTTP 500
            next_srv = agentic_scorecard.create_portal_server([repo], port=0, portal_mode="next")
            nt = threading.Thread(target=next_srv.serve_forever, daemon=True)
            nt.start()
            try:
                dist_idx = ROOT_DIR / "src" / "portal" / "dist" / "index.html"
                nbase = f"http://127.0.0.1:{next_srv.server_address[1]}"
                if not dist_idx.is_file():
                    with self.assertRaises(urllib.error.HTTPError) as ctx:
                        urllib.request.urlopen(f"{nbase}/", timeout=10)
                    self.assertEqual(ctx.exception.code, 500)
                    self.assertIn("npm run build", ctx.exception.read().decode("utf-8"))
                else:
                    for route in ("/", "/findings", "/scans"):
                        with urllib.request.urlopen(f"{nbase}{route}", timeout=10) as r:
                            self.assertEqual(r.status, 200)
                            html_txt = r.read().decode("utf-8")
                            self.assertIn('id="app"', html_txt)
                    assets_dir = ROOT_DIR / "src" / "portal" / "dist" / "assets"
                    js_file = next(p for p in assets_dir.iterdir() if p.suffix == ".js")
                    with urllib.request.urlopen(f"{nbase}/assets/{js_file.name}", timeout=10) as r:
                        self.assertEqual(r.status, 200)
                        self.assertIn("javascript", r.headers.get("Content-Type", ""))
            finally:
                next_srv.shutdown()
                next_srv.server_close()


if __name__ == "__main__":
    unittest.main()
