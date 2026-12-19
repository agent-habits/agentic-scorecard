"""
Closed-Loop Operational Evidence Reinforcement Pipeline.

Normalizes real delivery telemetry across CI/CD (GitHub Actions), Issue/Ticket trackers
(GitHub Issues, Linear, Jira), and SRE runtime metrics, reinforces static repository
scores conservatively against delivery outcomes, and persists longitudinal trends in SQLite.
"""

from __future__ import annotations

import json
import sqlite3
import urllib.parse
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple

from .score_store import SQLiteScoreStore, resolve_db_path


def _clamp_score(val: float) -> float:
    return round(min(10.0, max(1.0, float(val))), 2)


def normalize_operational_telemetry(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Normalizes heterogeneous CI, ticket/defect, and SRE metrics into 1-10 sub-scores."""
    src = str(payload.get("sourceAdapter") or "combined").strip() or "combined"
    ci_raw = payload.get("ci") or payload
    tkt_raw = payload.get("tickets") or payload
    sre_raw = payload.get("sre") or payload

    ci_pass = min(100.0, max(0.0, float(ci_raw.get("ciPassRatePct", ci_raw.get("passRatePct", 85.0)))))
    flake = min(100.0, max(0.0, float(ci_raw.get("flakeRatePct", 2.0))))
    cycle_h = max(0.0, float(tkt_raw.get("ticketCycleTimeHours", tkt_raw.get("cycleTimeHours", 24.0))))
    escaped = max(0, int(tkt_raw.get("escapedDefectsCount", tkt_raw.get("escapedDefects", 0))))
    mttr_min = max(0.0, float(sre_raw.get("mttrMinutes", 30.0)))
    eb_burn = min(100.0, max(0.0, float(sre_raw.get("errorBudgetBurnPct", 10.0))))

    ci_score = _clamp_score(3.0 + (ci_pass / 100.0) * 6.5 - min(3.0, flake * 0.15))
    cycle_pen = min(4.0, cycle_h / 48.0)
    defect_pen = min(5.0, escaped * 1.1)
    delivery_score = _clamp_score(9.5 - cycle_pen - defect_pen)
    sre_score = _clamp_score(9.6 - min(4.0, mttr_min / 60.0) - min(4.5, eb_burn * 0.05))
    overall = round(ci_score * 0.35 + delivery_score * 0.35 + sre_score * 0.30, 2)

    return {
        "sourceAdapter": src,
        "metrics": {
            "ciPassRatePct": round(ci_pass, 2),
            "flakeRatePct": round(flake, 2),
            "ticketCycleTimeHours": round(cycle_h, 2),
            "escapedDefectsCount": escaped,
            "mttrMinutes": round(mttr_min, 2),
            "errorBudgetBurnPct": round(eb_burn, 2),
        },
        "scores": {
            "ciReliabilityScore": ci_score,
            "deliveryFlowScore": delivery_score,
            "sreHealthScore": sre_score,
            "overallOperationalScore": overall,
        },
    }


def compute_closed_loop_reinforcement(
    static_score: float,
    normalized_ops: Dict[str, Any],
    history_snapshots: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Correlates static codebase posture with real delivery outcomes and detects divergence."""
    st = float(static_score)
    m = normalized_ops["metrics"]
    ops_sc = float(normalized_ops["scores"]["overallOperationalScore"])
    gap = round(st - ops_sc, 2)
    recs: List[str] = []

    if st >= 7.5 and (ops_sc < 6.5 or m["escapedDefectsCount"] >= 3 or m["ciPassRatePct"] < 80.0):
        status = "STATIC_OUTCOME_DIVERGENCE"
        reinforced = round(st * 0.65 + ops_sc * 0.35, 2)
        if m["escapedDefectsCount"] >= 3:
            recs.append(f"Escaped defects ({m['escapedDefectsCount']}) diverge from high static score ({st:.2f}); add regression tests for escaped paths.")
        if m["ciPassRatePct"] < 80.0:
            recs.append(f"CI pass rate ({m['ciPassRatePct']}%) below 80% gate threshold; tighten flake quarantine and pre-merge checks.")
        if not recs:
            recs.append(f"Operational score ({ops_sc:.2f}) trails static posture ({st:.2f}); review rubric weights vs. production outcomes.")
    elif ops_sc - st >= 1.2:
        status = "OUTPERFORMING_STATIC"
        reinforced = round(st * 0.75 + ops_sc * 0.25, 2)
        recs.append("Delivery health exceeds static rubric estimate; verify static rules are not over-penalizing valid patterns.")
    else:
        status = "ALIGNED"
        reinforced = round(st * 0.70 + ops_sc * 0.30, 2)

    hist = list(history_snapshots or [])
    if not hist:
        trend = "BASELINE"
    else:
        prev_ops = float(hist[-1].get("overallOperationalScore") or ops_sc)
        diff = round(ops_sc - prev_ops, 2)
        trend = "IMPROVING" if diff >= 0.25 else "DEGRADING" if diff <= -0.25 else "STABLE"

    return {
        "staticScore": round(st, 2),
        "operationalScore": ops_sc,
        "scoreGap": gap,
        "reinforcedCompositeScore": reinforced,
        "correlationStatus": status,
        "processHealthTrend": trend,
        "calibrationRecommendations": recs,
    }


class OperationalEvidenceStore:
    """SQLite persistence layer for longitudinal closed-loop operational telemetry."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = resolve_db_path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._conn() as c:
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS operational_evidence (
                    snapshot_id TEXT PRIMARY KEY,
                    repo_name TEXT NOT NULL,
                    source_adapter TEXT NOT NULL,
                    ci_pass_rate REAL NOT NULL,
                    flake_rate REAL NOT NULL,
                    cycle_time_hours REAL NOT NULL,
                    escaped_defects INTEGER NOT NULL,
                    overall_ops_score REAL NOT NULL,
                    reinforced_score REAL NOT NULL,
                    correlation_status TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    recorded_at TEXT NOT NULL
                )
                """
            )
            c.execute("CREATE INDEX IF NOT EXISTS idx_ops_repo_time ON operational_evidence(repo_name, recorded_at)")

    @contextmanager
    def _conn(self) -> Iterator[sqlite3.Connection]:
        c = sqlite3.connect(str(self.db_path), timeout=10.0)
        c.row_factory = sqlite3.Row
        try:
            yield c
            c.commit()
        finally:
            c.close()

    def record_snapshot(self, repo_name: str, normalized: Dict[str, Any], reinforcement: Dict[str, Any]) -> str:
        sid = f"ops-{uuid.uuid4().hex[:10]}"
        m, sc = normalized["metrics"], normalized["scores"]
        now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
        with self._conn() as c:
            c.execute(
                """
                INSERT INTO operational_evidence (
                    snapshot_id, repo_name, source_adapter, ci_pass_rate, flake_rate,
                    cycle_time_hours, escaped_defects, overall_ops_score,
                    reinforced_score, correlation_status, payload_json, recorded_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    sid, repo_name, normalized["sourceAdapter"], m["ciPassRatePct"], m["flakeRatePct"],
                    m["ticketCycleTimeHours"], m["escapedDefectsCount"], sc["overallOperationalScore"],
                    reinforcement["reinforcedCompositeScore"], reinforcement["correlationStatus"],
                    json.dumps({"normalized": normalized, "reinforcement": reinforcement}), now,
                ),
            )
        return sid

    def get_history(self, repo_name: str, limit: int = 30) -> List[Dict[str, Any]]:
        with self._conn() as c:
            rows = c.execute(
                """
                SELECT snapshot_id, repo_name, source_adapter, ci_pass_rate, flake_rate,
                       cycle_time_hours, escaped_defects, overall_ops_score,
                       reinforced_score, correlation_status, recorded_at
                FROM operational_evidence WHERE repo_name = ? ORDER BY rowid DESC LIMIT ?
                """,
                (repo_name, int(limit)),
            ).fetchall()
        out = [
            {
                "snapshotId": r["snapshot_id"], "repoName": r["repo_name"], "sourceAdapter": r["source_adapter"],
                "ciPassRatePct": r["ci_pass_rate"], "flakeRatePct": r["flake_rate"],
                "ticketCycleTimeHours": r["cycle_time_hours"], "escapedDefectsCount": r["escaped_defects"],
                "overallOperationalScore": r["overall_ops_score"], "reinforcedCompositeScore": r["reinforced_score"],
                "correlationStatus": r["correlation_status"], "recordedAt": r["recorded_at"],
            }
            for r in reversed(rows)
        ]
        return out

    def summarize_process_health(self, repo_name: str) -> Dict[str, Any]:
        hist = self.get_history(repo_name, limit=30)
        if not hist:
            return {"repoName": repo_name, "snapshotsCount": 0, "processHealthTrend": "NO_DATA", "divergenceCount": 0, "latest": None}
        latest = hist[-1]
        if len(hist) < 2:
            trend = "BASELINE"
        else:
            delta = round(float(latest["overallOperationalScore"]) - float(hist[-2]["overallOperationalScore"]), 2)
            trend = "IMPROVING" if delta >= 0.25 else "DEGRADING" if delta <= -0.25 else "STABLE"
        div_cnt = sum(1 for h in hist if h["correlationStatus"] == "STATIC_OUTCOME_DIVERGENCE")
        return {
            "repoName": repo_name,
            "snapshotsCount": len(hist),
            "processHealthTrend": trend,
            "divergenceCount": div_cnt,
            "latest": latest,
        }


def handle_operational_get(clean_path: str, db_path: Path) -> Optional[Tuple[int, Dict[str, Any]]]:
    """Handles `GET /v1/repos/<name>/operational` queries for `service_api.py`."""
    parts = [urllib.parse.unquote(p) for p in clean_path.strip("/").split("/") if p]
    if len(parts) == 4 and parts[0] == "v1" and parts[1] == "repos" and parts[3] == "operational":
        ops_store = OperationalEvidenceStore(db_path)
        summary = ops_store.summarize_process_health(parts[2])
        return 200, {**summary, "history": ops_store.get_history(parts[2], limit=30)}
    return None


def handle_operational_post(clean_path: str, body: Dict[str, Any], db_path: Path) -> Optional[Tuple[int, Dict[str, Any]]]:
    """Handles `POST /v1/operational` reinforcement ingestion for `service_api.py`."""
    if clean_path.rstrip("/") != "/v1/operational":
        return None
    repo_name = str(body.get("repoName") or "").strip()
    if not repo_name:
        raise ValueError("Missing required field `repoName`.")
    normalized = normalize_operational_telemetry(body)

    static_val = body.get("staticScore")
    if static_val is None:
        runs = SQLiteScoreStore(db_path=resolve_db_path(db_path)).get_repo_history(repo_name, limit=1)
        static_score = float(runs[-1]["staticScore"]) if runs else 7.0
    else:
        static_score = float(static_val)

    ops_store = OperationalEvidenceStore(db_path)
    hist = ops_store.get_history(repo_name, limit=10)
    reinforcement = compute_closed_loop_reinforcement(static_score, normalized, hist)
    sid = ops_store.record_snapshot(repo_name, normalized, reinforcement)
    return 201, {"ok": True, "snapshotId": sid, "repoName": repo_name, "normalized": normalized, "reinforcement": reinforcement}
