"""Payload builders for the versioned Portal JSON API v1 (`/api/v1/*`).

All responses carry `apiVersion: "1.0"`, `generatedAt`, and `source`
(`saved-run` | `live` | `cache`). Keeps `api_v1.py` focused strictly on HTTP routing.
"""

from __future__ import annotations

import difflib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .finding_state import load_finding_states
from .findings import normalize_repo_findings
from .posture_workbench import build_rubric_explorer_catalog, get_repo_posture_config, update_repo_posture_config
from .repo_config import ensure_repo_scoring_workspace
from .rubric_store import RubricStore
from .score_store import SQLiteScoreStore
from .service_api import compute_run_diff_from_db
from .verdicts import normalize_verdict

API_VERSION = "1.0"
HABIT_TITLES: List[tuple[str, str]] = [
    ("habits.h1-clearly-bounded-role", "H1 — Clearly Bounded Role"),
    ("habits.h2-embedded-in-workflows", "H2 — Embedded in Workflows"),
    ("habits.h3-explicit-constraints", "H3 — Explicit Constraints"),
    ("habits.h4-defers-irreversibility", "H4 — Defers Irreversibility"),
    ("habits.h5-optimizes-for-system-outcomes", "H5 — Optimizes for System Outcomes"),
    ("habits.h6-progress-through-structure", "H6 — Progress Through Structure"),
    ("habits.h7-visible-accountability", "H7 — Visible Accountability"),
]


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def envelope(payload: Dict[str, Any], *, source: str = "saved-run") -> Dict[str, Any]:
    """Wraps a JSON payload with the standard API v1 envelope fields."""
    return {
        "apiVersion": API_VERSION,
        "generatedAt": utc_now_iso(),
        "source": source,
        **payload,
    }


def _repo_last_scanned(entry: Dict[str, Any]) -> Optional[str]:
    rep_dir = Path(entry["reportsDir"])
    jf = rep_dir / f"{entry['root'].name}-feedback-report.json"
    if not jf.is_file():
        return None
    try:
        return datetime.fromtimestamp(jf.stat().st_mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except OSError:
        return None


def _entry_findings(entry: Dict[str, Any]) -> List[Dict[str, Any]]:
    dossier = entry["dossier"]
    slug = str(entry.get("slug") or dossier.get("repoName") or entry["root"].name)
    states = load_finding_states(entry["root"])
    return normalize_repo_findings(slug, dossier, state_map=states)


def build_portfolio_v1(entries: List[Dict[str, Any]], *, min_score: float = 6.5) -> Dict[str, Any]:
    """Builds `GET /api/v1/portfolio` payload with verdict line, repo rows, top findings & heatmap."""
    repos: List[Dict[str, Any]] = []
    all_findings: List[Dict[str, Any]] = []
    heatmap: List[Dict[str, Any]] = []
    scores: List[float] = []
    worst_verdict = "pass"
    rank = {"pass": 0, "pass_advisory": 1, "stale": 2, "hold": 3, "block": 4, "not_scanned": 5}

    for entry in entries:
        d = entry["dossier"]
        slug = str(entry.get("slug") or d.get("repoName") or entry["root"].name)
        csum = (d.get("comprehensiveReport") or {}).get("summary") or {}
        last_at = _repo_last_scanned(entry)
        verdict = normalize_verdict(csum, last_scanned_at=last_at, min_score=min_score)
        if rank.get(verdict["verdict"], 0) > rank.get(worst_verdict, 0):
            worst_verdict = verdict["verdict"]
        if verdict["score"] is not None:
            scores.append(float(verdict["score"]))
        fnds = _entry_findings(entry)
        all_findings.extend(fnds)
        open_fnds = [f for f in fnds if f["status"] == "open"]
        open_cnt = len(open_fnds)
        crit_cnt = sum(1 for f in open_fnds if f["severity"] in ("critical", "high"))
        sev_counts = {sev: sum(1 for f in open_fnds if f["severity"] == sev) for sev in ("critical", "high", "medium", "low")}
        hist_scores = [
            round(float(h.get("hybridScore") if h.get("hybridScore") is not None else h.get("staticScore")), 2)
            for h in (d.get("historyRuns") or [])[-10:]
            if (h.get("hybridScore") is not None or h.get("staticScore") is not None)
        ]
        if not hist_scores and verdict["score"] is not None:
            hist_scores = [round(float(verdict["score"]), 2)]
        delta = round(hist_scores[-1] - hist_scores[-2], 2) if len(hist_scores) >= 2 else None
        repos.append({
            "repoName": slug,
            "path": str(entry["root"]).replace("\\", "/"),
            "verdict": verdict,
            "score": verdict["score"],
            "delta": delta,
            "trendScores": hist_scores,
            "severityCounts": sev_counts,
            "tier": csum.get("tier"),
            "lastScannedAt": last_at,
            "openFindings": open_cnt,
            "highOrCriticalFindings": crit_cnt,
            "componentCount": int((d.get("componentAudit") or {}).get("componentCount") or 0),
            "anomalyCount": int((d.get("componentAudit") or {}).get("anomalyCount") or 0),
            "rubricFingerprint": (d.get("versionMetadata") or {}).get("rubricFingerprint", ""),
        })
        disc_scores = {
            str(disc.get("id")): round(float(disc.get("score") or 0.0), 2)
            for disc in (d.get("comprehensiveReport") or {}).get("disciplines") or []
        }
        heatmap.append({"repoName": slug, "disciplines": disc_scores})

    all_findings.sort(key=lambda x: (-{"critical": 4, "high": 3, "medium": 2, "low": 1}.get(x["severity"], 0), -x["priorityIndex"], x["id"]))
    avg_score = round(sum(scores) / len(scores), 2) if scores else None
    overall_verdict = normalize_verdict(
        {"finalScore": avg_score, "gatekeepersPassed": worst_verdict != "block", "gateAction": "BLOCK" if worst_verdict == "block" else ("HOLD" if worst_verdict == "hold" else "PASS")}
        if avg_score is not None
        else None,
        min_score=min_score,
    )
    return envelope({
        "verdict": overall_verdict,
        "repos": repos,
        "topFindings": all_findings[:10],
        "heatmap": heatmap,
    }, source="saved-run")


def build_repo_summary_v1(entry: Dict[str, Any], *, min_score: float = 6.5) -> Dict[str, Any]:
    """Builds `GET /api/v1/repos/:repo` payload."""
    d = entry["dossier"]
    csum = (d.get("comprehensiveReport") or {}).get("summary") or {}
    last_at = _repo_last_scanned(entry)
    verdict = normalize_verdict(csum, last_scanned_at=last_at, min_score=min_score)
    fnds = _entry_findings(entry)
    counts = {"total": len(fnds), "open": sum(1 for f in fnds if f["status"] == "open"), "critical": sum(1 for f in fnds if f["severity"] == "critical"), "high": sum(1 for f in fnds if f["severity"] == "high")}
    disciplines = [
        {"id": disc.get("id"), "title": disc.get("title"), "score": disc.get("score"), "weight": disc.get("weight"), "tier": disc.get("tier")}
        for disc in (d.get("comprehensiveReport") or {}).get("disciplines") or []
    ]
    trend = [
        {"runId": h.get("runId"), "score": h.get("hybridScore") if h.get("hybridScore") is not None else h.get("staticScore"), "createdAt": h.get("createdAt")}
        for h in (d.get("historyRuns") or [])
    ]
    return envelope({
        "repoName": str(entry.get("slug") or d.get("repoName") or entry["root"].name),
        "repoPath": str(entry["root"]).replace("\\", "/"),
        "lastScannedAt": last_at,
        "verdict": verdict,
        "summary": csum,
        "disciplines": disciplines,
        "trend": trend,
        "findingCounts": counts,
        "versionMetadata": d.get("versionMetadata") or {},
    }, source="saved-run")


def build_scorecard_tree_v1(entry: Dict[str, Any]) -> Dict[str, Any]:
    """Builds `GET /api/v1/repos/:repo/scorecard` full 4-level tree."""
    comp = entry["dossier"].get("comprehensiveReport") or {}
    return envelope({"repoName": entry["dossier"].get("repoName"), "summary": comp.get("summary") or {}, "disciplines": comp.get("disciplines") or []}, source="saved-run")


def build_criterion_detail_v1(entry: Dict[str, Any], criterion_id: str, repo_root: Path) -> Optional[Dict[str, Any]]:
    """Builds `GET /api/v1/repos/:repo/criteria/:id` combining saved result + YAML rubric definition."""
    result_hit = None
    disc_id = ""
    for disc in (entry["dossier"].get("comprehensiveReport") or {}).get("disciplines") or []:
        for dom in disc.get("domains") or []:
            for cat in dom.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    if cr.get("id") == criterion_id:
                        result_hit = cr
                        disc_id = str(disc.get("id") or "")
                        break
    defn = None
    root_dir = Path(__file__).resolve().parents[3]
    store = RubricStore(root_dir)
    for d_meta in store.registry().get("disciplines") or []:
        loaded = store.load_discipline(d_meta["id"], tier="full-catalog")
        for dom in loaded.get("domains") or []:
            for cat in dom.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    if cr.get("id") == criterion_id:
                        defn = cr
                        disc_id = disc_id or d_meta["id"]
                        break
    if result_hit is None and defn is None:
        return None
    return envelope({
        "repoName": entry["dossier"].get("repoName"),
        "criterionId": criterion_id,
        "disciplineId": disc_id,
        "result": result_hit,
        "definition": defn,
        "configPath": get_repo_posture_config(repo_root).get("configPath"),
    }, source="saved-run")


def build_components_v1(entry: Dict[str, Any]) -> Dict[str, Any]:
    """Builds `GET /api/v1/repos/:repo/components` with deduplicated component anomalies."""
    ca = entry["dossier"].get("componentAudit") or {}
    return envelope({
        "repoName": entry["dossier"].get("repoName"),
        "componentCount": int(ca.get("componentCount") or 0),
        "anomalyCount": int(ca.get("anomalyCount") or 0),
        "components": ca.get("components") or [],
        "anomalies": ca.get("anomalies") or [],
    }, source="saved-run")


def build_history_v1(repo_root: Path, limit: int = 30) -> Dict[str, Any]:
    """Builds `GET /api/v1/repos/:repo/history` from the repo's SQLite store."""
    db_path = ensure_repo_scoring_workspace(repo_root)["dbPath"]
    runs = SQLiteScoreStore(db_path=db_path).get_repo_history(repo_root.name, limit=limit)
    return envelope({"repoName": repo_root.name, "runs": runs}, source="saved-run")


def build_run_diff_v1(repo_root: Path, run_a: str, run_b: str) -> Dict[str, Any]:
    """Builds `GET /api/v1/repos/:repo/runs/:a/diff/:b`."""
    db_path = ensure_repo_scoring_workspace(repo_root)["dbPath"]
    diff = compute_run_diff_from_db(db_path, repo_root.name)
    return envelope({"requestedRuns": [run_a, run_b], **diff}, source="saved-run")


def preview_config_diff_v1(repo_root: Path, updates: Dict[str, Any]) -> Dict[str, Any]:
    """Returns a unified diff preview before applying config updates via `PUT /api/v1/repos/:repo/config`."""
    current = get_repo_posture_config(repo_root)
    merged = {**current}
    for key, val in (updates or {}).items():
        if key in ("profile", "scoringStrictness", "planningHorizon", "minimumPassScore", "blockOnRegression", "disabledDisciplines", "enabledDisciplines", "excludePaths", "maxFileLines"):
            merged[key] = val
    before = json.dumps({k: current.get(k) for k in ("profile", "scoringStrictness", "planningHorizon", "minimumPassScore", "blockOnRegression", "disabledDisciplines", "enabledDisciplines", "excludePaths", "maxFileLines")}, indent=2, sort_keys=True).splitlines(keepends=True)
    after = json.dumps({k: merged.get(k) for k in ("profile", "scoringStrictness", "planningHorizon", "minimumPassScore", "blockOnRegression", "disabledDisciplines", "enabledDisciplines", "excludePaths", "maxFileLines")}, indent=2, sort_keys=True).splitlines(keepends=True)
    diff_txt = "".join(difflib.unified_diff(before, after, fromfile="current-config.json", tofile="proposed-config.json"))
    return envelope({"repoName": repo_root.name, "configPath": current.get("configPath"), "diff": diff_txt, "proposed": merged}, source="live")


def apply_config_v1(repo_root: Path, updates: Dict[str, Any]) -> Dict[str, Any]:
    """Applies posture configuration changes directly to the repo config file."""
    return envelope(update_repo_posture_config(repo_root, updates), source="live")


def build_policy_catalog_v1(tier: str = "full-catalog", repo_root: Optional[Path] = None) -> Dict[str, Any]:
    """Builds `GET /api/v1/policy/catalog?tier=` reflecting all 21 disciplines / 169 criteria."""
    root = repo_root or Path(__file__).resolve().parents[3]
    store = RubricStore(Path(__file__).resolve().parents[3])
    pack = store.load_tier_pack(tier if tier in ("lite", "standard", "comprehensive", "full-catalog") else "full-catalog", use_disk_cache=True)
    total_crit = sum(len(cat.get("criteria") or []) for d in pack.get("disciplines") or [] for dm in d.get("domains") or [] for cat in dm.get("categories") or [])
    cat_meta = build_rubric_explorer_catalog(root)
    return envelope({
        "tier": tier,
        "disciplineCount": len(pack.get("disciplines") or []),
        "totalCriteria": total_crit,
        "registryDisciplines": cat_meta.get("disciplines") or [],
    }, source="cache")


def build_habits_matrix_v1(entries: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Builds `GET /api/v1/habits` Seven Habits x repos matrix with attribution & ops flags."""
    descriptions = {
        "habits.h1-clearly-bounded-role": "Agents operate within clearly bounded scope, role, and blast radius.",
        "habits.h2-embedded-in-workflows": "Agents plug into deterministic repo workflows, PR checks, and CI signals.",
        "habits.h3-explicit-constraints": "Explicit written guardrails, permission boundaries, and lint gates constrain agents.",
        "habits.h4-defers-irreversibility": "Irreversible or high-risk actions defer to human sign-off or dry-run previews.",
        "habits.h5-optimizes-for-system-outcomes": "Agents optimize for whole-system outcomes rather than local patch speed.",
        "habits.h6-progress-through-structure": "Progress compounds through versioned schemas, playbooks, and structured records.",
        "habits.h7-visible-accountability": "Every score, decision, and change remains traceable and auditable over time.",
    }
    ops_habits = {"habits.h5-optimizes-for-system-outcomes", "habits.h7-visible-accountability"}
    rows: List[Dict[str, Any]] = []
    for hid, htitle in HABIT_TITLES:
        by_repo: Dict[str, Optional[float]] = {}
        crit_cnt = 0
        for entry in entries:
            d = entry["dossier"]
            slug = str(entry.get("slug") or d.get("repoName") or entry["root"].name)
            score = None
            for disc in (d.get("comprehensiveReport") or {}).get("disciplines") or []:
                if disc.get("id") == "agent-habits":
                    for dom in disc.get("domains") or []:
                        if dom.get("id") == hid:
                            score = round(float(dom.get("score") or 0.0), 2)
                            crit_cnt = max(crit_cnt, sum(len(cat.get("criteria") or []) for cat in dom.get("categories") or []))
            by_repo[slug] = score
        rows.append({
            "habitId": hid,
            "title": htitle,
            "description": descriptions.get(hid, ""),
            "url": "https://agent-habits.github.io",
            "needsOperationalData": hid in ops_habits,
            "criteriaCount": crit_cnt or 2,
            "repos": by_repo,
        })
    return envelope({"habits": rows, "repoCount": len(entries)}, source="saved-run")
