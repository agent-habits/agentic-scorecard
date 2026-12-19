"""
Local SQLite Scoring Service Query API & PR Non-Regression Gate (,;/).

Pure Python stdlib `http.server` + `sqlite3` service exposing:
  - `GET  /v1/health`
  - `GET  /v1/repos`
  - `GET  /v1/repos/<name>/history`
  - `GET  /v1/repos/<name>/components`
  - `POST /v1/runs`
  - `POST /v1/pr-gate`
Also provides deterministic PR non-regression gating (`evaluate_pr_non_regression_gate`) that stays
standalone without history and honors `VERSION_BREAK_ACCEPTABLE_LOSS` and `INTENTIONAL_NEW_FEATURE_DIP`.
"""

from __future__ import annotations

import functools
import gzip
import http.server
import json
import sqlite3
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional

from .enterprise_governance import handle_enterprise_get, handle_enterprise_post
from .hybrid_ingestion import handle_ingest_get, handle_ingest_post
from .ops_reinforcement import handle_operational_get, handle_operational_post
from .score_store import SQLiteScoreStore, resolve_db_path
from .versioning import compare_versioned_runs, format_subtle_trend_note


def query_portfolio_from_db(db_path: str | Path) -> Dict[str, Any]:
    """Queries latest completed run per repository stored inside a SQLiteScoreStore DB."""
    dbp = resolve_db_path(db_path)
    store = SQLiteScoreStore(db_path=dbp)
    with store._conn() as c:
        rows = c.execute(
            """
            SELECT run_id, repo_name, repo_path, branch, commit_sha, profile, scan_strategy,
                   static_score, live_score, hybrid_score, tier, verdict,
                   schema_version, rubric_version, rubric_fingerprint, created_at
            FROM runs WHERE status = 'COMPLETED' ORDER BY rowid DESC
            """
        ).fetchall()
    latest: Dict[str, Dict[str, Any]] = {}
    counts: Dict[str, int] = {}
    for r in rows:
        name = str(r["repo_name"])
        counts[name] = counts.get(name, 0) + 1
        if name not in latest:
            latest[name] = {
                "repoName": name,
                "repoPath": r["repo_path"],
                "latestRunId": r["run_id"],
                "branch": r["branch"],
                "commitSha": r["commit_sha"],
                "profile": r["profile"],
                "staticScore": r["static_score"],
                "liveScore": r["live_score"],
                "hybridScore": r["hybrid_score"],
                "tier": r["tier"],
                "verdict": r["verdict"],
                "schemaVersion": r["schema_version"],
                "rubricVersion": r["rubric_version"],
                "rubricFingerprint": r["rubric_fingerprint"],
                "createdAt": r["created_at"],
            }
    items = [{**v, "runsCount": counts[k]} for k, v in sorted(latest.items())]
    return {"dbPath": str(dbp).replace("\\", "/"), "repositoriesCount": len(items), "repositories": items}


def query_repo_components_from_db(db_path: str | Path, repo_name: str) -> Dict[str, Any]:
    """Returns persisted component scores for the latest completed run of `repo_name`."""
    store = SQLiteScoreStore(db_path=resolve_db_path(db_path))
    with store._conn() as c:
        run_row = c.execute(
            "SELECT run_id, created_at FROM runs WHERE repo_name = ? AND status = 'COMPLETED' ORDER BY rowid DESC LIMIT 1",
            (repo_name,),
        ).fetchone()
        if not run_row:
            return {"repoName": repo_name, "runId": None, "components": []}
        comps = c.execute(
            "SELECT component_id, path, maturity, score, allow_score_dip, tags_json FROM component_scores WHERE run_id = ? ORDER BY component_id",
            (run_row["run_id"],),
        ).fetchall()
    out: List[Dict[str, Any]] = []
    for cm in comps:
        try:
            tags = json.loads(cm["tags_json"] or "[]")
        except json.JSONDecodeError:
            tags = []
        out.append({
            "componentId": cm["component_id"],
            "path": cm["path"],
            "maturity": cm["maturity"],
            "score": cm["score"],
            "allowScoreDip": bool(cm["allow_score_dip"]),
            "tags": tags,
        })
    return {"repoName": repo_name, "runId": run_row["run_id"], "createdAt": run_row["created_at"], "components": out}


def evaluate_pr_non_regression_gate(
    dossier: Dict[str, Any],
    *,
    db_path: str | Path | None = None,
    base_branch: str = "main",
    min_score: float = 6.5,
    block_on_regression: bool = True,
    exclude_run_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Evaluates deterministic PR non-regression & gatekeeper verdict with concise PR comment output."""
    comp = dossier.get("comprehensiveReport") or dossier
    csum = comp.get("summary") or {}
    live_sc = ((dossier.get("liveLlmEvaluation") or {}).get("scores") or {}).get("hybridCompositeScore")
    score = float(live_sc if live_sc is not None else csum.get("finalScore") or 0.0)
    target_sc = float(csum.get("projectedFutureScore") or score)
    gk_passed = bool(csum.get("gatekeepersPassed", True))
    failed_gks = list(csum.get("failedGatekeepers") or [])
    repo_name = str(dossier.get("repoName") or Path(dossier.get("targetRepo") or ".").name)

    crit_map = {
        cr["id"]: float(cr.get("score", 0.0))
        for d in (comp.get("disciplines") or [])
        for dom in (d.get("domains") or [])
        for cat in (dom.get("categories") or [])
        for cr in (cat.get("criteria") or [])
        if isinstance(cr, dict) and cr.get("id")
    }
    disc_map = {d["id"]: float(d.get("score", 0.0)) for d in (comp.get("disciplines") or []) if isinstance(d, dict) and d.get("id")}
    dip_comps = (dossier.get("componentAudit") or {}).get("intentionalDipComponents") or []

    if db_path:
        store = SQLiteScoreStore(db_path=resolve_db_path(db_path))
        comparison = store.compare_against_baseline(
            repo_name, score, base_branch=base_branch, exclude_run_id=exclude_run_id or dossier.get("sqliteRunId"),
            current_criteria_scores=crit_map, current_version_envelope=dossier.get("versionMetadata") or {},
            intentional_dip_components=dip_comps, current_disciplines=disc_map,
        )
    else:
        comparison = dict(dossier.get("prRegressionCheck") or {"baselineFound": False, "comparability": "STANDALONE", "delta": 0.0, "regressionDetected": False, "status": "NO_PRIOR_BASELINE"})

    reasons: List[str] = []
    if score < float(min_score):
        reasons.append(f"Score {score:.2f} < minimumPassScore {float(min_score):.2f}")
    if not gk_passed:
        reasons.append(f"Failed {len(failed_gks)} gatekeeper criterion(s)")
    if block_on_regression and comparison.get("regressionDetected"):
        reasons.append(f"Score regression detected (delta {float(comparison.get('delta') or 0.0):+.2f})")

    status = str(comparison.get("status") or "NO_PRIOR_BASELINE")
    if reasons:
        verdict, exit_code = "BLOCK", 1
    elif status in ("VERSION_BREAK_ACCEPTABLE_LOSS", "INTENTIONAL_NEW_FEATURE_DIP"):
        verdict, exit_code = "PASS_WITH_ADVISORY", 0
    else:
        verdict, exit_code = "PASS", 0

    note = format_subtle_trend_note(comparison)
    focus = [f"- **{it.get('itemId')}** (`{it.get('priority')}`): {it.get('title')}" for it in (dossier.get("improvementItems") or [])[:5]]
    comment_lines = [
        f"### Agentic Scorecard PR Gate — `{verdict}` ({repo_name})",
        f"- **Score → Target:** `{score:.2f} → {target_sc:.2f} / 10` (`+{max(0.0, round(target_sc - score, 2)):.2f}`)",
        f"- **Gatekeepers:** `{'PASSED' if gk_passed else f'FAILED ({len(failed_gks)})'}`",
        f"- **Baseline:** `{status}` (`{comparison.get('comparability', 'STANDALONE')}`, Δ `{float(comparison.get('delta') or 0.0):+.2f}`)",
    ]
    if note:
        comment_lines.append(f"- _{note}_")
    if reasons:
        comment_lines.extend(["", "**Blocking Reasons:**", *[f"- {r}" for r in reasons]])
    if focus:
        comment_lines.extend(["", "**Top Focus Items:**", *focus])

    return {
        "gateId": "repo-scoring-pr-gate", "repoName": repo_name, "verdict": verdict, "passed": exit_code == 0,
        "exitCode": exit_code, "score": round(score, 2), "minScore": float(min_score),
        "gatekeepersPassed": gk_passed, "blockingReasons": reasons, "comparison": comparison,
        "prCommentMarkdown": "\n".join(comment_lines) + "\n",
    }


class _ScoringApiHandler(http.server.BaseHTTPRequestHandler):
    def __init__(self, *args: Any, db_path: Path, **kwargs: Any) -> None:
        self.db_path = db_path
        super().__init__(*args, **kwargs)

    def _send_json(self, code: int, payload: Dict[str, Any]) -> None:
        raw = (json.dumps(payload, indent=2) + "\n").encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_json_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length > 0 else b"{}"
        if self.headers.get("Content-Encoding", "").lower() == "gzip" and raw:
            raw = gzip.decompress(raw)
        data = json.loads(raw.decode("utf-8")) if raw else {}
        return data if isinstance(data, dict) else {}

    def do_GET(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        clean = parsed.path.rstrip("/") or "/"
        qs = urllib.parse.parse_qs(parsed.query)
        ingest_resp = handle_ingest_get(clean, self.db_path) or handle_operational_get(clean, self.db_path) or handle_enterprise_get(clean, self.headers, self.db_path)
        if ingest_resp is not None:
            return self._send_json(ingest_resp[0], ingest_resp[1])
        store = SQLiteScoreStore(db_path=self.db_path)
        if clean == "/v1/health":
            return self._send_json(200, {"status": "ok", "dbPath": str(self.db_path).replace("\\", "/"), "schemaVersion": 2})
        if clean == "/v1/repos":
            return self._send_json(200, query_portfolio_from_db(self.db_path))
        parts = [urllib.parse.unquote(p) for p in clean.split("/") if p]
        if len(parts) == 4 and parts[0] == "v1" and parts[1] == "repos" and parts[3] == "history":
            limit = int((qs.get("limit") or ["30"])[0])
            return self._send_json(200, {"repoName": parts[2], "runs": store.get_repo_history(parts[2], limit=limit)})
        if len(parts) == 4 and parts[0] == "v1" and parts[1] == "repos" and parts[3] == "components":
            return self._send_json(200, query_repo_components_from_db(self.db_path, parts[2]))
        self._send_json(404, {"error": "Endpoint not found", "path": clean})

    def do_POST(self) -> None:  # noqa: N802
        clean = urllib.parse.urlparse(self.path).path.rstrip("/")
        try:
            body = self._read_json_body()
        except Exception as exc:
            return self._send_json(400, {"error": f"Invalid JSON payload: {exc}"})
        if clean == "/v1/runs":
            dossier = body.get("dossier") if isinstance(body.get("dossier"), dict) else body
            target = dossier.get("targetRepo") or body.get("targetRepo") or dossier.get("repoName") or "unknown"
            store = SQLiteScoreStore(db_path=self.db_path)
            run_id = store.save_full_run(target, dossier, scan_strategy=str(body.get("scanStrategy") or "dual-cross"))
            return self._send_json(201, {"runId": run_id, "repoName": dossier.get("repoName") or Path(str(target)).name, "versionMetadata": dossier.get("versionMetadata")})
        if clean == "/v1/pr-gate":
            dossier = body.get("dossier") if isinstance(body.get("dossier"), dict) else body
            res = evaluate_pr_non_regression_gate(
                dossier, db_path=self.db_path, base_branch=str(body.get("baseBranch") or "main"),
                min_score=float(body.get("minScore") or 6.5), block_on_regression=bool(body.get("blockOnRegression", True)),
            )
            return self._send_json(200, res)
        try:
            delegated = handle_ingest_post(clean, body, self.db_path) or handle_operational_post(clean, body, self.db_path) or handle_enterprise_post(clean, body, self.headers, self.db_path)
            if delegated is not None:
                return self._send_json(delegated[0], delegated[1])
        except ValueError as exc:
            return self._send_json(400, {"ok": False, "error": str(exc)})
        self._send_json(404, {"error": "Endpoint not found", "path": clean})

    def log_message(self, format: str, *args: Any) -> None:
        return None


def compute_run_diff_from_db(db_path: str | Path, repo_name: str) -> Dict[str, Any]:
    """Computes side-by-side criterion diff between the two most recent completed runs in SQLite."""
    store = SQLiteScoreStore(db_path=resolve_db_path(db_path))
    hist = store.get_repo_history(repo_name, limit=10)
    if len(hist) < 2:
        return {"hasDiff": False, "repoName": repo_name, "status": "INSUFFICIENT_HISTORY", "note": "Run at least two evaluations to view criterion diffs."}
    prev, curr = hist[-2], hist[-1]
    with store._conn() as c:
        p_rows = c.execute("SELECT criterion_id, score FROM criterion_scores WHERE run_id = ?", (prev["runId"],)).fetchall()
        c_rows = c.execute("SELECT criterion_id, score FROM criterion_scores WHERE run_id = ?", (curr["runId"],)).fetchall()
    prev_crit = {r["criterion_id"]: float(r["score"]) for r in p_rows}
    curr_crit = {r["criterion_id"]: float(r["score"]) for r in c_rows}
    prev["criterionScores"], curr["criterionScores"] = prev_crit, curr_crit
    prev["versionMetadata"] = {k: prev.get(k) for k in ("schemaVersion", "rubricVersion", "rubricFingerprint") if prev.get(k)}
    curr["versionMetadata"] = {k: curr.get(k) for k in ("schemaVersion", "rubricVersion", "rubricFingerprint") if curr.get(k)}
    cmp = compare_versioned_runs(prev, curr)
    improved, regressed, unchanged = [], [], 0
    for cid in sorted(set(prev_crit) & set(curr_crit)):
        delta = round(curr_crit[cid] - prev_crit[cid], 2)
        item = {"criterionId": cid, "prevScore": prev_crit[cid], "currScore": curr_crit[cid], "delta": delta}
        if delta > 0.05:
            improved.append(item)
        elif delta < -0.05:
            regressed.append(item)
        else:
            unchanged += 1
    improved.sort(key=lambda x: -x["delta"])
    regressed.sort(key=lambda x: x["delta"])
    return {
        "hasDiff": True, "repoName": repo_name,
        "prevRun": {"runId": prev["runId"], "commitSha": prev.get("commitSha"), "score": cmp.get("baselineScore"), "createdAt": prev.get("createdAt")},
        "currRun": {"runId": curr["runId"], "commitSha": curr.get("commitSha"), "score": cmp.get("currentScore"), "createdAt": curr.get("createdAt")},
        "overallDelta": cmp.get("delta", 0.0), "comparability": cmp.get("comparability", "DIRECT"), "status": cmp.get("status", "STABLE"),
        "subtleNote": format_subtle_trend_note(cmp), "improvedCriteria": improved[:12], "regressedCriteria": regressed[:12],
        "addedCriteria": cmp.get("addedIds") or [], "droppedCriteria": cmp.get("droppedIds") or [], "unchangedCount": unchanged,
    }


def create_scoring_api_server(db_path: str | Path, host: str = "127.0.0.1", port: int = 8766) -> http.server.ThreadingHTTPServer:
    """Creates a ThreadingHTTPServer bound to `(host, port)` backed by `db_path`."""
    dbp = resolve_db_path(db_path)
    SQLiteScoreStore(db_path=dbp)
    handler = functools.partial(_ScoringApiHandler, db_path=dbp)
    return http.server.ThreadingHTTPServer((host, int(port)), handler)


def serve_scoring_api(db_path: str | Path, host: str = "127.0.0.1", port: int = 8766) -> None:
    """Starts the local SQLite Scoring Service HTTP API (Ctrl+C to stop)."""
    with create_scoring_api_server(db_path, host=host, port=port) as httpd:
        print(f"Serving Agentic Scorecard API at http://{host}:{port}/v1/health (DB: {db_path})")
        httpd.serve_forever()
