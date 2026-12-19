"""Unit & Live HTTP Tests for Enterprise Multi-Tenant Governance & OIDC Auth."""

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
    SQLiteScoreStore,
    TenantGovernanceStore,
    create_scoring_api_server,
    mint_oidc_workload_token,
    verify_oidc_workload_token,
)


def _req_json(url: str, method: str = "GET", payload: dict | None = None, headers: dict | None = None) -> tuple[int, dict]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    hdrs = dict(headers or {})
    if data is not None:
        hdrs["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8") or "{}")


class TestEnterpriseGovernance(unittest.TestCase):
    def test_01_oidc_workload_token_mint_verify_and_rejections(self) -> None:
        sec = "unit-test-hmac-secret-key"
        tok = mint_oidc_workload_token({"sub": "repo:org-a/app", "tenantId": "org-a", "role": "ci"}, sec)
        ok = verify_oidc_workload_token(tok, sec)
        self.assertTrue(ok["valid"])
        self.assertEqual(ok["claims"]["tenantId"], "org-a")

        bad_sig = tok[:-4] + ("aaaa" if tok[-4:] != "aaaa" else "bbbb")
        self.assertFalse(verify_oidc_workload_token(bad_sig, sec)["valid"])

        bad_iss = mint_oidc_workload_token({"iss": "https://evil.example", "tenantId": "org-a"}, sec)
        self.assertFalse(verify_oidc_workload_token(bad_iss, sec)["valid"])

        expired = mint_oidc_workload_token({"exp": int(time.time()) - 10, "tenantId": "org-a"}, sec)
        self.assertFalse(verify_oidc_workload_token(expired, sec)["valid"])

    def test_02_multitenant_isolation_slo_alerts_and_audit_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "enterprise.db"
            sstore = SQLiteScoreStore(db_path=db_path)
            mk_dossier = lambda name, sc: {"repoName": name, "comprehensiveReport": {"summary": {"finalScore": sc, "tier": "C" if sc < 7 else "B", "gateAction": "PASS"}}, "componentAudit": {"components": []}}
            sstore.save_full_run(Path(tmp) / "app-a", mk_dossier("app-a", 8.2))
            sstore.save_full_run(Path(tmp) / "app-a", mk_dossier("app-a", 6.4))
            sstore.save_full_run(Path(tmp) / "app-b", mk_dossier("app-b", 8.9))

            gov = TenantGovernanceStore(db_path)
            gov.register_tenant("org-a", "Org A", "Core", repos=["app-a"], slo_min_score=7.0, slo_max_drop=0.35)
            gov.register_tenant("org-b", "Org B", "Platform", repos=["app-b"], slo_min_score=7.5, slo_max_drop=0.35)

            srv = create_scoring_api_server(db_path, host="127.0.0.1", port=0)
            base = f"http://127.0.0.1:{srv.server_address[1]}"
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            sec = "test-oidc-secret"
            tok_a = mint_oidc_workload_token({"sub": "gh:org-a", "tenantId": "org-a"}, sec)
            tok_b = mint_oidc_workload_token({"sub": "gh:org-b", "tenantId": "org-b"}, sec)
            try:
                st_a, post_a = _req_json(f"{base}/v1/enterprise/tenants/org-a/posture", headers={"Authorization": f"Bearer {tok_a}", "X-OIDC-Secret": sec})
                self.assertEqual(st_a, 200)
                self.assertEqual([r["repoName"] for r in post_a["repositories"]], ["app-a"])
                codes = {a["code"] for a in post_a["sloAlerts"]}
                self.assertIn("SCORE_BELOW_SLO", codes)
                self.assertIn("REGRESSION_SLO_BREACH", codes)

                st_cross, _ = _req_json(f"{base}/v1/enterprise/tenants/org-a/posture", headers={"Authorization": f"Bearer {tok_b}", "X-OIDC-Secret": sec})
                self.assertEqual(st_cross, 403)

                st_exp, exp_bundle = _req_json(f"{base}/v1/enterprise/tenants/org-b/audit-export", headers={"Authorization": f"Bearer {tok_b}", "X-OIDC-Secret": sec})
                self.assertEqual(st_exp, 200)
                self.assertEqual(len(exp_bundle["sha256Digest"]), 64)
                self.assertEqual(exp_bundle["postureSummary"]["tenantAutonomyTier"], "LEVEL_4_TRUSTED_STEWARD")
            finally:
                srv.shutdown()
                srv.server_close()


if __name__ == "__main__":
    unittest.main()
