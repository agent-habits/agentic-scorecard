"""
Zero-Dependency Embedded SQLite ScoreStore & Resumable Chunk Cache.

Stores evaluation runs, 4-level discipline/criterion scores, and per-chunk SHA-256
progress caches strictly inside the target repo's `.repo-scoring/scores.db`
(unless `--db-path` is explicitly overridden) without mutating Git working trees.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import subprocess
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

from .telemetry_adapters import persist_artifact_scores_sqlite
from .versioning import compare_versioned_runs


def resolve_db_path(db_path: str | Path | None = None, target_dir: str | Path | None = None) -> Path:
    """Resolves per-repo SQLite DB path, defaulting strictly to `<target_dir>/.repo-scoring/scores.db`."""
    if db_path:
        p = Path(db_path).expanduser().resolve()
    else:
        from .repo_config import ensure_repo_scoring_workspace
        p = Path(ensure_repo_scoring_workspace(target_dir or ".")["dbPath"]).resolve()
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _git_meta(root: Path) -> Dict[str, str]:
    branch, sha = "unknown", "unknown"
    if not root.exists():
        return {"branch": branch, "commitSha": sha}
    b = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=str(root), capture_output=True, text=True, check=False)
    if b.returncode == 0 and b.stdout.strip():
        branch = b.stdout.strip()
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=str(root), capture_output=True, text=True, check=False)
    if c.returncode == 0 and c.stdout.strip():
        sha = c.stdout.strip()
    return {"branch": branch, "commitSha": sha}


class SQLiteScoreStore:
    """Pure-stdlib SQLite store for resumable chunk caches and longitudinal score runs."""

    def __init__(self, db_path: str | Path | None = None, target_dir: str | Path | None = None) -> None:
        self.db_path = resolve_db_path(db_path, target_dir=target_dir)
        self._init_schema()

    @contextmanager
    def _conn(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._conn() as c:
            c.executescript(
                """
                CREATE TABLE IF NOT EXISTS runs (
                    run_id TEXT PRIMARY KEY,
                    repo_name TEXT NOT NULL,
                    repo_path TEXT NOT NULL,
                    branch TEXT,
                    commit_sha TEXT,
                    profile TEXT,
                    scan_strategy TEXT,
                    status TEXT,
                    rubric_fingerprint TEXT,
                    static_score REAL,
                    live_score REAL,
                    hybrid_score REAL,
                    tier TEXT,
                    verdict TEXT,
                    files_scanned INTEGER DEFAULT 0,
                    chunks_scanned INTEGER DEFAULT 0,
                    created_at TEXT NOT NULL,
                    completed_at TEXT,
                    summary_json TEXT
                );
                CREATE TABLE IF NOT EXISTS file_chunk_cache (
                    cache_key TEXT PRIMARY KEY,
                    file_sha256 TEXT NOT NULL,
                    chunk_index INTEGER NOT NULL,
                    total_chunks INTEGER NOT NULL,
                    model TEXT NOT NULL,
                    pass_mode TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    start_line INTEGER,
                    end_line INTEGER,
                    char_count INTEGER,
                    digest_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS discipline_scores (
                    run_id TEXT NOT NULL,
                    discipline_id TEXT NOT NULL,
                    title TEXT,
                    score REAL NOT NULL,
                    PRIMARY KEY (run_id, discipline_id)
                );
                CREATE TABLE IF NOT EXISTS criterion_scores (
                    run_id TEXT NOT NULL,
                    criterion_id TEXT NOT NULL,
                    discipline_id TEXT,
                    score REAL NOT NULL,
                    is_gatekeeper INTEGER DEFAULT 0,
                    PRIMARY KEY (run_id, criterion_id)
                );
                CREATE TABLE IF NOT EXISTS component_scores (
                    run_id TEXT NOT NULL,
                    component_id TEXT NOT NULL,
                    path TEXT NOT NULL,
                    maturity TEXT NOT NULL,
                    score REAL NOT NULL,
                    allow_score_dip INTEGER DEFAULT 0,
                    tags_json TEXT,
                    PRIMARY KEY (run_id, component_id)
                );
                CREATE TABLE IF NOT EXISTS artifact_scores (run_id TEXT NOT NULL, roster_id TEXT NOT NULL, artifact_id TEXT NOT NULL, title TEXT, score REAL NOT NULL, passed INTEGER DEFAULT 1, metrics_json TEXT, PRIMARY KEY (run_id, roster_id, artifact_id));
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version INTEGER PRIMARY KEY,
                    applied_at TEXT NOT NULL,
                    note TEXT
                );
                """
            )
            cols = {r[1] for r in c.execute("PRAGMA table_info(runs)").fetchall()}
            for col_name, col_type in (("schema_version", "TEXT"), ("rubric_version", "TEXT"), ("version_envelope_json", "TEXT")):
                if col_name not in cols:
                    c.execute(f"ALTER TABLE runs ADD COLUMN {col_name} {col_type}")
            c.execute("INSERT OR IGNORE INTO schema_migrations (version, applied_at, note) VALUES (?, ?, ?)", (2, _utc_now(), "v2 version envelope + component_scores"))
            c.execute("INSERT OR IGNORE INTO schema_migrations (version, applied_at, note) VALUES (?, ?, ?)", (3, _utc_now(), "v3 artifact_scores content roster"))

    @staticmethod
    def make_cache_key(file_sha256: str, chunk_index: int, model: str, pass_mode: str) -> str:
        raw = f"{file_sha256}:{chunk_index}:{model}:{pass_mode}".encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def get_cached_chunk(self, file_sha256: str, chunk_index: int, model: str, pass_mode: str) -> Optional[Dict[str, Any]]:
        key = self.make_cache_key(file_sha256, chunk_index, model, pass_mode)
        with self._conn() as c:
            row = c.execute("SELECT digest_json FROM file_chunk_cache WHERE cache_key = ?", (key,)).fetchone()
            return json.loads(row["digest_json"]) if row else None

    def put_cached_chunk(
        self,
        file_sha256: str,
        chunk_index: int,
        total_chunks: int,
        model: str,
        pass_mode: str,
        file_path: str,
        start_line: int,
        end_line: int,
        char_count: int,
        digest: Dict[str, Any],
    ) -> None:
        key = self.make_cache_key(file_sha256, chunk_index, model, pass_mode)
        with self._conn() as c:
            c.execute(
                """
                INSERT OR REPLACE INTO file_chunk_cache
                (cache_key, file_sha256, chunk_index, total_chunks, model, pass_mode, file_path, start_line, end_line, char_count, digest_json, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (key, file_sha256, chunk_index, total_chunks, model, pass_mode, file_path, start_line, end_line, char_count, json.dumps(digest), _utc_now()),
            )

    def start_run(self, target_dir: str | Path, profile: str = "comprehensive", scan_strategy: str = "dual-cross", rubric_fingerprint: str = "") -> str:
        root = Path(target_dir).resolve()
        gm = _git_meta(root)
        run_id = f"run-{uuid.uuid4().hex[:12]}"
        with self._conn() as c:
            c.execute(
                """
                INSERT INTO runs (run_id, repo_name, repo_path, branch, commit_sha, profile, scan_strategy, status, rubric_fingerprint, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'IN_PROGRESS', ?, ?)
                """,
                (run_id, root.name, str(root).replace("\\", "/"), gm["branch"], gm["commitSha"], profile, scan_strategy, rubric_fingerprint, _utc_now()),
            )
        return run_id

    def complete_run(self, run_id: str, **fields: Any) -> None:
        with self._conn() as c:
            c.execute(
                """
                UPDATE runs SET status='COMPLETED', static_score=?, live_score=?, hybrid_score=?, tier=?, verdict=?,
                    files_scanned=?, chunks_scanned=?, completed_at=?, summary_json=?
                WHERE run_id=?
                """,
                (
                    fields.get("static_score"), fields.get("live_score"), fields.get("hybrid_score"),
                    fields.get("tier"), fields.get("verdict"), fields.get("files_scanned", 0),
                    fields.get("chunks_scanned", 0), _utc_now(), json.dumps(fields.get("summary") or {}), run_id,
                ),
            )

    def save_full_run(self, target_dir: str | Path, dossier: Dict[str, Any], scan_strategy: str = "dual-cross") -> str:
        """Persists a complete dossier/report snapshot into runs, discipline_scores, and criterion_scores."""
        comp = dossier.get("comprehensiveReport") or dossier
        comp_sum = comp.get("summary") or {}
        live = dossier.get("liveLlmEvaluation") or {}
        live_sc = live.get("scores") or {}
        full_scan = dossier.get("fullContentScan") or {}

        static_sc = float(comp_sum.get("finalScore") or 0.0)
        live_sc_val = float(live_sc["liveOllamaCalibratedScore"]) if "liveOllamaCalibratedScore" in live_sc else None
        hybrid_sc = float(live_sc.get("hybridCompositeScore") or static_sc)
        tier = str(live_sc.get("tier") or comp_sum.get("tier") or "B")
        verdict = str(comp_sum.get("gateAction") or comp_sum.get("tierLabel") or "EVALUATED")
        ver = dossier.get("versionMetadata") or {}
        fp = str(ver.get("rubricFingerprint") or (dossier.get("planLock") or {}).get("rubricFingerprint") or "")

        from .scan_history import build_run_telemetry_summary
        run_id = self.start_run(target_dir, profile=comp_sum.get("profile", "comprehensive"), scan_strategy=scan_strategy, rubric_fingerprint=fp)
        self.complete_run(
            run_id,
            static_score=static_sc,
            live_score=live_sc_val,
            hybrid_score=hybrid_sc,
            tier=tier,
            verdict=verdict,
            files_scanned=int(full_scan.get("totalFiles") or (dossier.get("sreObservability") or {}).get("coverage", {}).get("authoredEvaluatedFiles", 0)),
            chunks_scanned=int(full_scan.get("totalChunks") or 0),
            summary=build_run_telemetry_summary(dossier),
        )
        with self._conn() as c:
            c.execute("UPDATE runs SET schema_version=?, rubric_version=?, version_envelope_json=? WHERE run_id=?", (ver.get("schemaVersion"), ver.get("rubricVersion"), json.dumps(ver) if ver else None, run_id))
            for d in comp.get("disciplines") or []:
                c.execute("INSERT OR REPLACE INTO discipline_scores (run_id, discipline_id, title, score) VALUES (?, ?, ?, ?)", (run_id, d["id"], d.get("title", d["id"]), float(d["score"])))
                for dom_obj in d.get("domains") or []:
                    for cat in dom_obj.get("categories") or []:
                        for cr in cat.get("criteria") or []:
                            c.execute("INSERT OR REPLACE INTO criterion_scores (run_id, criterion_id, discipline_id, score, is_gatekeeper) VALUES (?, ?, ?, ?, ?)", (run_id, cr["id"], d["id"], float(cr.get("score", 0.0)), 1 if cr.get("isGatekeeper") else 0))
            for cm in (dossier.get("componentAudit") or {}).get("components") or []:
                c.execute("INSERT OR REPLACE INTO component_scores (run_id, component_id, path, maturity, score, allow_score_dip, tags_json) VALUES (?, ?, ?, ?, ?, ?, ?)", (run_id, cm["id"], cm["path"], cm.get("maturity", "unclassified"), float(cm.get("score", 0.0)), 1 if cm.get("allowScoreDip") else 0, json.dumps(cm.get("tags") or [])))
            persist_artifact_scores_sqlite(c, run_id, dossier.get("contentRoster"))
        return run_id

    def get_repo_history(self, repo_name_or_path: str, limit: int = 30) -> List[Dict[str, Any]]:
        """Returns chronological completed run records plus discipline breakdown for longitudinal graphs."""
        key = str(repo_name_or_path).replace("\\", "/")
        name = Path(key).name if "/" in key else key
        with self._conn() as c:
            rows = c.execute(
                "SELECT * FROM runs WHERE (repo_name = ? OR repo_path = ?) AND status = 'COMPLETED' ORDER BY rowid DESC LIMIT ?",
                (name, key, int(limit)),
            ).fetchall()
            out: List[Dict[str, Any]] = []
            for r in reversed(rows):
                d_rows = c.execute("SELECT discipline_id, score FROM discipline_scores WHERE run_id = ?", (r["run_id"],)).fetchall()
                out.append({
                    "runId": r["run_id"],
                    "repoName": r["repo_name"],
                    "branch": r["branch"],
                    "commitSha": r["commit_sha"],
                    "profile": r["profile"],
                    "scanStrategy": r["scan_strategy"],
                    "staticScore": r["static_score"],
                    "liveScore": r["live_score"],
                    "hybridScore": r["hybrid_score"],
                    "tier": r["tier"],
                    "verdict": r["verdict"],
                    "filesScanned": r["files_scanned"],
                    "chunksScanned": r["chunks_scanned"],
                    "createdAt": r["created_at"],
                    "schemaVersion": r["schema_version"] if "schema_version" in r.keys() else None,
                    "rubricVersion": r["rubric_version"] if "rubric_version" in r.keys() else None,
                    "rubricFingerprint": r["rubric_fingerprint"] if "rubric_fingerprint" in r.keys() else None,
                    "disciplines": {dr["discipline_id"]: dr["score"] for dr in d_rows},
                })
            return out

    def compare_against_baseline(
        self,
        repo_name_or_path: str,
        current_score: float,
        base_branch: str = "main",
        exclude_run_id: str | None = None,
        current_criteria_scores: Dict[str, float] | None = None,
        current_version_envelope: Dict[str, Any] | None = None,
        rename_map: Dict[str, str] | None = None,
        intentional_dip_components: List[Dict[str, Any]] | None = None,
        current_disciplines: Dict[str, float] | None = None,
    ) -> Dict[str, Any]:
        """Checks current score against latest baseline run with cross-version migration & dip tolerance."""
        hist = [h for h in self.get_repo_history(repo_name_or_path, limit=25) if h["runId"] != exclude_run_id]
        base_runs = [h for h in hist if h.get("branch") == base_branch] or hist
        curr_run = {
            "currentScore": float(current_score),
            "versionMetadata": current_version_envelope or {},
            "criterionScores": current_criteria_scores or {},
            "disciplines": current_disciplines or {},
        }
        if not base_runs:
            return compare_versioned_runs(None, curr_run, rename_map=rename_map, intentional_dip_components=intentional_dip_components)
        prev = dict(base_runs[-1])
        with self._conn() as c:
            c_rows = c.execute("SELECT criterion_id, score FROM criterion_scores WHERE run_id = ?", (prev["runId"],)).fetchall()
        prev["criterionScores"] = {cr["criterion_id"]: cr["score"] for cr in c_rows}
        prev["versionMetadata"] = {k: prev.get(k) for k in ("schemaVersion", "rubricVersion", "rubricFingerprint") if prev.get(k)}
        return compare_versioned_runs(prev, curr_run, rename_map=rename_map, intentional_dip_components=intentional_dip_components)
