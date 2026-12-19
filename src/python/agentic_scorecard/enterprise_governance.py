"""
Enterprise Multi-Tenant Governance, OIDC Auth, SLO Alerting & Compliance Audits.

Pure Python stdlib multi-tenant isolation layer backed by SQLite, providing:
  - HS256 OIDC workload token minting & verification (GitHub Actions / GitLab CI)
  - Strict org/team tenant repository bindings & Earned Autonomy trajectory tracking
  - Regression & floor SLO alerting (`SCORE_BELOW_SLO`, `REGRESSION_SLO_BREACH`)
  - Append-only compliance audit logs & SHA-256 verifiable export bundles
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import sqlite3
import time
import urllib.parse
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple

from .score_store import SQLiteScoreStore, resolve_db_path

DEFAULT_ISSUERS = ("https://token.actions.githubusercontent.com", "https://gitlab.com")


def _b64u_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64u_decode(seg: str) -> bytes:
    pad = "=" * (-len(seg) % 4)
    return base64.urlsafe_b64decode((seg + pad).encode("ascii"))


def _utc_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def mint_oidc_workload_token(claims: Dict[str, Any], secret: str) -> str:
    """Mints an HS256 workload JWT for CI/enterprise multi-tenant verification tests & runners."""
    hdr = _b64u_encode(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode("utf-8"))
    pay_dict = {
        "iss": DEFAULT_ISSUERS[0],
        "aud": "repo-scoring-api",
        "iat": int(time.time()),
        "exp": int(time.time()) + 3600,
        **claims,
    }
    pay = _b64u_encode(json.dumps(pay_dict, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{hdr}.{pay}".encode("ascii")
    sig = _b64u_encode(hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest())
    return f"{hdr}.{pay}.{sig}"


def verify_oidc_workload_token(
    token: str,
    secret: str,
    allowed_issuers: Tuple[str, ...] = DEFAULT_ISSUERS,
    expected_audience: str = "repo-scoring-api",
    now_ts: Optional[int] = None,
) -> Dict[str, Any]:
    """Verifies HS256 OIDC workload token signature, issuer, audience, and expiry cleanly."""
    parts = str(token or "").strip().split(".")
    if len(parts) != 3 or not secret:
        return {"valid": False, "error": "Malformed token or missing secret."}
    signing_input = f"{parts[0]}.{parts[1]}".encode("ascii")
    expected_sig = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    try:
        actual_sig = _b64u_decode(parts[2])
        claims = json.loads(_b64u_decode(parts[1]).decode("utf-8"))
    except Exception:
        return {"valid": False, "error": "Corrupt JWT encoding."}
    if not hmac.compare_digest(expected_sig, actual_sig):
        return {"valid": False, "error": "Invalid token signature."}
    iss = str(claims.get("iss") or "")
    if iss not in allowed_issuers:
        return {"valid": False, "error": f"Disallowed OIDC issuer: {iss}"}
    if str(claims.get("aud") or "") != expected_audience:
        return {"valid": False, "error": "Audience mismatch."}
    ref_now = int(now_ts if now_ts is not None else time.time())
    if int(claims.get("exp") or 0) <= ref_now:
        return {"valid": False, "error": "Workload token expired."}
    tenant_id = str(claims.get("tenantId") or claims.get("repository_owner") or "").strip()
    return {"valid": True, "claims": {**claims, "tenantId": tenant_id, "role": str(claims.get("role") or "ci-runner")}}


def _autonomy_tier(score: float) -> str:
    if score >= 8.5:
        return "LEVEL_4_TRUSTED_STEWARD"
    if score >= 7.0:
        return "LEVEL_3_GUIDED_BUILDER"
    return "LEVEL_2_SUPERVISED"


class TenantGovernanceStore:
    """Multi-tenant SQLite store isolating org/team repos, SLOs, autonomy & audit logs."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = resolve_db_path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._conn() as c:
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS tenants (
                    tenant_id TEXT PRIMARY KEY,
                    org_name TEXT NOT NULL,
                    team_name TEXT NOT NULL,
                    slo_min_score REAL NOT NULL,
                    slo_max_drop REAL NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS tenant_repos (
                    tenant_id TEXT NOT NULL,
                    repo_name TEXT NOT NULL,
                    PRIMARY KEY (tenant_id, repo_name)
                )
                """
            )
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS compliance_audit_log (
                    event_id TEXT PRIMARY KEY,
                    tenant_id TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    action TEXT NOT NULL,
                    resource TEXT NOT NULL,
                    outcome TEXT NOT NULL,
                    details_json TEXT NOT NULL,
                    recorded_at TEXT NOT NULL
                )
                """
            )

    @contextmanager
    def _conn(self) -> Iterator[sqlite3.Connection]:
        c = sqlite3.connect(str(self.db_path), timeout=10.0)
        c.row_factory = sqlite3.Row
        try:
            yield c
            c.commit()
        finally:
            c.close()

    def record_audit_event(
        self, tenant_id: str, actor: str, action: str, resource: str, outcome: str, details: Optional[Dict[str, Any]] = None
    ) -> str:
        eid = f"evt-{uuid.uuid4().hex[:10]}"
        now = _utc_iso()
        with self._conn() as c:
            c.execute(
                "INSERT INTO compliance_audit_log (event_id, tenant_id, actor, action, resource, outcome, details_json, recorded_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (eid, tenant_id, actor, action, resource, outcome, json.dumps(details or {}), now),
            )
        return eid

    def register_tenant(
        self,
        tenant_id: str,
        org_name: str,
        team_name: str,
        repos: Optional[List[str]] = None,
        slo_min_score: float = 7.0,
        slo_max_drop: float = 0.35,
        actor: str = "system",
    ) -> Dict[str, Any]:
        tid = str(tenant_id or "").strip()
        if not tid:
            raise ValueError("Missing `tenantId`.")
        now = _utc_iso()
        clean_repos = sorted({str(r).strip() for r in (repos or []) if str(r).strip()})
        with self._conn() as c:
            c.execute(
                "INSERT OR REPLACE INTO tenants (tenant_id, org_name, team_name, slo_min_score, slo_max_drop, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (tid, org_name, team_name, float(slo_min_score), float(slo_max_drop), now),
            )
            c.execute("DELETE FROM tenant_repos WHERE tenant_id = ?", (tid,))
            for rn in clean_repos:
                c.execute("INSERT INTO tenant_repos (tenant_id, repo_name) VALUES (?, ?)", (tid, rn))
        self.record_audit_event(tid, actor, "REGISTER_TENANT", tid, "SUCCESS", {"repos": clean_repos, "sloMinScore": slo_min_score})
        return self.get_tenant(tid) or {}

    def get_tenant(self, tenant_id: str) -> Optional[Dict[str, Any]]:
        with self._conn() as c:
            row = c.execute("SELECT * FROM tenants WHERE tenant_id = ?", (tenant_id,)).fetchone()
            if not row:
                return None
            rrows = c.execute("SELECT repo_name FROM tenant_repos WHERE tenant_id = ? ORDER BY repo_name", (tenant_id,)).fetchall()
        return {
            "tenantId": row["tenant_id"], "orgName": row["org_name"], "teamName": row["team_name"],
            "sloMinScore": float(row["slo_min_score"]), "sloMaxDrop": float(row["slo_max_drop"]),
            "repos": [r["repo_name"] for r in rrows], "createdAt": row["created_at"],
        }

    def list_tenants(self) -> List[Dict[str, Any]]:
        with self._conn() as c:
            tids = [r["tenant_id"] for r in c.execute("SELECT tenant_id FROM tenants ORDER BY tenant_id").fetchall()]
        return [t for t in (self.get_tenant(tid) for tid in tids) if t is not None]

    def evaluate_tenant_governance_posture(self, tenant_id: str, actor: str = "system") -> Dict[str, Any]:
        tenant = self.get_tenant(tenant_id)
        if tenant is None:
            raise ValueError(f"Unknown tenant `{tenant_id}`.")
        store = SQLiteScoreStore(db_path=self.db_path)
        repo_postures: List[Dict[str, Any]] = []
        slo_alerts: List[Dict[str, Any]] = []
        min_req, max_drop = tenant["sloMinScore"], tenant["sloMaxDrop"]

        for rname in tenant["repos"]:
            runs = store.get_repo_history(rname, limit=2)
            if not runs:
                repo_postures.append({"repoName": rname, "runsCount": 0, "latestScore": None, "autonomyTier": "LEVEL_2_SUPERVISED"})
                continue
            curr = float(runs[-1]["staticScore"])
            prev = float(runs[-2]["staticScore"]) if len(runs) >= 2 else curr
            delta = round(curr - prev, 2)
            aut = _autonomy_tier(curr)
            repo_postures.append({"repoName": rname, "runsCount": len(runs), "latestScore": curr, "delta": delta, "autonomyTier": aut})
            if curr < min_req:
                slo_alerts.append({"code": "SCORE_BELOW_SLO", "repoName": rname, "score": curr, "sloMinScore": min_req})
            if len(runs) >= 2 and delta < -max_drop:
                slo_alerts.append({"code": "REGRESSION_SLO_BREACH", "repoName": rname, "delta": delta, "sloMaxDrop": max_drop})

        scored = [r["latestScore"] for r in repo_postures if r["latestScore"] is not None]
        avg_sc = round(sum(scored) / len(scored), 2) if scored else 0.0
        posture = {
            "tenantId": tenant_id, "orgName": tenant["orgName"], "teamName": tenant["teamName"],
            "reposCount": len(tenant["repos"]), "avgScore": avg_sc,
            "tenantAutonomyTier": _autonomy_tier(avg_sc), "sloBreachesCount": len(slo_alerts),
            "sloAlerts": slo_alerts, "repositories": repo_postures,
        }
        self.record_audit_event(tenant_id, actor, "EVALUATE_POSTURE", tenant_id, "ALERT" if slo_alerts else "PASS", {"sloBreachesCount": len(slo_alerts)})
        return posture

    def export_compliance_audit_bundle(self, tenant_id: str, limit: int = 100, actor: str = "system") -> Dict[str, Any]:
        posture = self.evaluate_tenant_governance_posture(tenant_id, actor=actor)
        with self._conn() as c:
            rows = c.execute(
                "SELECT event_id, actor, action, resource, outcome, details_json, recorded_at FROM compliance_audit_log WHERE tenant_id = ? ORDER BY rowid DESC LIMIT ?",
                (tenant_id, int(limit)),
            ).fetchall()
        events = [
            {"eventId": r["event_id"], "actor": r["actor"], "action": r["action"], "resource": r["resource"], "outcome": r["outcome"], "details": json.loads(r["details_json"] or "{}"), "recordedAt": r["recorded_at"]}
            for r in reversed(rows)
        ]
        core = {"bundleId": f"audit-{tenant_id}", "tenantId": tenant_id, "exportedAt": _utc_iso(), "postureSummary": posture, "auditEvents": events}
        core["sha256Digest"] = hashlib.sha256(json.dumps(core, sort_keys=True).encode("utf-8")).hexdigest()
        return core


def _authorize_tenant(headers: Any, tenant_id: str) -> Tuple[Optional[int], str]:
    auth = str(headers.get("Authorization") or "") if headers else ""
    secret = str((headers.get("X-OIDC-Secret") if headers else None) or os.environ.get("REPO_SCORE_OIDC_SECRET") or "")
    if auth.startswith("Bearer ") and secret:
        ver = verify_oidc_workload_token(auth[7:].strip(), secret)
        if not ver["valid"]:
            return 401, ver["error"]
        tok_tenant = ver["claims"].get("tenantId") or ""
        if tok_tenant != tenant_id:
            return 403, f"Cross-tenant access denied: token belongs to `{tok_tenant}`, requested `{tenant_id}`."
        return None, str(ver["claims"].get("sub") or "oidc-runner")
    return None, "local-admin"


def handle_enterprise_get(clean_path: str, headers: Any, db_path: Path) -> Optional[Tuple[int, Dict[str, Any]]]:
    """Handles `GET /v1/enterprise/tenants/<id>/(posture|audit-export)` routes."""
    parts = [urllib.parse.unquote(p) for p in clean_path.strip("/").split("/") if p]
    if len(parts) == 5 and parts[0] == "v1" and parts[1] == "enterprise" and parts[2] == "tenants":
        tid, sub = parts[3], parts[4]
        err_code, actor_or_msg = _authorize_tenant(headers, tid)
        if err_code is not None:
            return err_code, {"ok": False, "error": actor_or_msg}
        store = TenantGovernanceStore(db_path)
        try:
            if sub == "posture":
                return 200, store.evaluate_tenant_governance_posture(tid, actor=actor_or_msg)
            if sub == "audit-export":
                return 200, store.export_compliance_audit_bundle(tid, actor=actor_or_msg)
        except ValueError as exc:
            return 404, {"ok": False, "error": str(exc)}
    return None


def handle_enterprise_post(clean_path: str, body: Dict[str, Any], headers: Any, db_path: Path) -> Optional[Tuple[int, Dict[str, Any]]]:
    """Handles `POST /v1/enterprise/tenants` registration."""
    if clean_path.rstrip("/") != "/v1/enterprise/tenants":
        return None
    store = TenantGovernanceStore(db_path)
    tenant = store.register_tenant(
        tenant_id=str(body.get("tenantId") or ""),
        org_name=str(body.get("orgName") or "default-org"),
        team_name=str(body.get("teamName") or "platform"),
        repos=list(body.get("repos") or []),
        slo_min_score=float(body.get("sloMinScore") or 7.0),
        slo_max_drop=float(body.get("sloMaxDrop") or 0.35),
    )
    return 201, {"ok": True, "tenant": tenant}
