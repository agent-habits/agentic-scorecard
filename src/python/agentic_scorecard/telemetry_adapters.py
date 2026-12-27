"""
Native `telemetryAdapters` JSON Ingestion & First-Class `contentRoster` Artifact Scoring.

Provides safe, read-only, path-traversal-guarded ingestion for:
  1. `telemetryAdapters`: maps structured JSON telemetry metrics onto rubric criterion
     scores (`scoreField` or `passRateField` / `minPassRate`) with templated evidence,
     replacing coarse file-count heuristics when present.
  2. `contentRoster`: ingests per-artifact scores (e.g., levels, docs, endpoints,
     modules), computes roster rollup statistics, persists rows into SQLite `artifact_scores`
     (schema v3), and renders compact Markdown/HTML tables.
"""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from .repo_config import load_repo_config

_TEMPLATE_TOKEN_RE = re.compile(r"\{([A-Za-z0-9_.-]+)\}")


def _safe_resolve_under(root: Path, rel_path: str) -> Optional[Path]:
    """Resolves a relative path strictly inside `root`, rejecting traversal or absolute escapes."""
    raw = str(rel_path or "").strip()
    if not raw:
        return None
    p = Path(raw)
    if p.is_absolute():
        return None
    try:
        resolved_root = root.resolve()
        candidate = (resolved_root / p).resolve()
        if not candidate.is_relative_to(resolved_root):
            return None
        return candidate
    except (OSError, ValueError):
        return None


def _extract_dotted(data: Any, dotted: str) -> Any:
    cur = data
    for part in str(dotted or "").split("."):
        if not part:
            continue
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
            cur = cur[int(part)]
        else:
            return None
    return cur


def _format_evidence(template: str, payload: Any) -> str:
    def _sub(match: re.Match[str]) -> str:
        val = _extract_dotted(payload, match.group(1))
        return "n/a" if val is None else str(val)

    return _TEMPLATE_TOKEN_RE.sub(_sub, template or "").strip()


def _clamp_score(val: Any) -> Optional[float]:
    try:
        f = float(val)
    except (TypeError, ValueError):
        return None
    return round(min(10.0, max(1.0, f)), 2)


def _normalize_detractors(raw: Any, fallback_delta: float) -> List[Dict[str, Any]]:
    if not isinstance(raw, list):
        return []
    out: List[Dict[str, Any]] = []
    for item in raw:
        if isinstance(item, dict) and item.get("issue"):
            out.append({
                "severity": str(item.get("severity") or "minor"),
                "issue": str(item["issue"]),
                "impactPoints": round(float(item.get("impactPoints", fallback_delta)), 2),
            })
        elif isinstance(item, str) and item.strip():
            out.append({"severity": "minor", "issue": item.strip(), "impactPoints": round(fallback_delta, 2)})
    return out


def _normalize_next_steps(raw: Any, fallback_delta: float) -> List[Dict[str, Any]]:
    if not isinstance(raw, list):
        return []
    out: List[Dict[str, Any]] = []
    for item in raw:
        if isinstance(item, dict) and item.get("action"):
            out.append({
                "action": str(item["action"]),
                "expectedDelta": round(float(item.get("expectedDelta", fallback_delta)), 2),
                "targetScore": round(float(item.get("targetScore", 10.0)), 2),
            })
        elif isinstance(item, str) and item.strip():
            out.append({"action": item.strip(), "expectedDelta": round(fallback_delta, 2), "targetScore": 10.0})
    return out


def evaluate_telemetry_adapters(
    target_dir: str | Path,
    cfg: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Loads configured read-only JSON telemetry adapters and produces criterion probe overrides."""
    root = Path(target_dir).resolve()
    active_cfg = cfg if cfg is not None else load_repo_config(root)
    adapters = active_cfg.get("telemetryAdapters") or []
    if not isinstance(adapters, list) or not adapters:
        return {"adaptersConfigured": 0, "adaptersLoaded": [], "probeOverrides": {}, "errors": []}

    loaded: List[Dict[str, Any]] = []
    overrides: Dict[str, Dict[str, Any]] = {}
    errors: List[str] = []

    for ad in adapters:
        if not isinstance(ad, dict):
            continue
        ad_id = str(ad.get("id") or "adapter")
        rel = str(ad.get("path") or "")
        fp = _safe_resolve_under(root, rel)
        if fp is None:
            errors.append(f"Adapter `{ad_id}` rejected unsafe path `{rel}`.")
            continue
        if not fp.is_file():
            continue
        try:
            payload = json.loads(fp.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            errors.append(f"Adapter `{ad_id}` failed to parse `{rel}`: {exc}")
            continue

        mapped_count = 0
        for cid, spec in (ad.get("criteriaMap") or {}).items():
            if not isinstance(spec, dict):
                continue
            sc: Optional[float] = None
            if spec.get("scoreField"):
                sc = _clamp_score(_extract_dotted(payload, str(spec["scoreField"])))
            elif spec.get("passRateField"):
                pr = _extract_dotted(payload, str(spec["passRateField"]))
                try:
                    rate = float(pr)
                    if rate > 1.0:
                        rate /= 100.0
                    min_pr = float(spec.get("minPassRate", 0.8))
                    sc = _clamp_score(5.5 + (rate / max(0.01, min_pr)) * 3.0 if rate < min_pr else 8.5 + min(1.5, (rate - min_pr) * 5.0))
                except (TypeError, ValueError):
                    sc = None
            if sc is None:
                continue
            delta = round(max(0.0, 10.0 - sc), 2)
            ev_text = _format_evidence(str(spec.get("evidenceTemplate") or f"Ingested telemetry adapter `{ad_id}` (`{rel}`)."), payload)
            det = _normalize_detractors(_extract_dotted(payload, str(spec["detractorsField"])) if spec.get("detractorsField") else None, delta)
            nxt = _normalize_next_steps(_extract_dotted(payload, str(spec["nextStepsField"])) if spec.get("nextStepsField") else None, delta)
            overrides[str(cid)] = {"score": sc, "evidence": [ev_text], "detractors": det, "nextSteps": nxt}
            mapped_count += 1
        loaded.append({"id": ad_id, "path": rel, "criteriaMapped": mapped_count})

    return {"adaptersConfigured": len(adapters), "adaptersLoaded": loaded, "probeOverrides": overrides, "errors": errors}


def load_content_roster(
    target_dir: str | Path,
    cfg: Optional[Dict[str, Any]] = None,
) -> Optional[Dict[str, Any]]:
    """Loads optional `contentRoster` per-artifact telemetry JSON safely inside `target_dir`."""
    root = Path(target_dir).resolve()
    active_cfg = cfg if cfg is not None else load_repo_config(root)
    spec = active_cfg.get("contentRoster")
    if not isinstance(spec, dict) or not spec.get("telemetryPath"):
        return None
    fp = _safe_resolve_under(root, str(spec["telemetryPath"]))
    if fp is None or not fp.is_file():
        return None
    try:
        raw = json.loads(fp.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError, ValueError):
        return None
    raw_items = raw if isinstance(raw, list) else (raw.get("artifacts") or raw.get("items") or []) if isinstance(raw, dict) else []
    min_pass = float(spec.get("minPassScore", 6.5))
    artifacts: List[Dict[str, Any]] = []
    for idx, item in enumerate(raw_items):
        if not isinstance(item, dict):
            continue
        sc = _clamp_score(item.get("score"))
        if sc is None:
            continue
        aid = str(item.get("artifactId") or item.get("id") or f"artifact-{idx + 1}")
        passed = bool(item["passed"]) if "passed" in item else (sc >= min_pass)
        artifacts.append({
            "artifactId": aid,
            "title": str(item.get("title") or item.get("name") or aid),
            "group": str(item.get("group") or item.get("chapter") or ""),
            "score": sc,
            "passed": passed,
            "metrics": item.get("metrics") if isinstance(item.get("metrics"), dict) else {},
            "detractors": [str(x) for x in (item.get("detractors") or [])],
        })
    if not artifacts:
        return None
    scores = [a["score"] for a in artifacts]
    passing = sum(1 for a in artifacts if a["passed"])
    return {
        "rosterId": str(spec.get("id") or "artifacts"),
        "title": str(spec.get("title") or "Content Roster"),
        "telemetryPath": str(spec["telemetryPath"]),
        "minPassScore": min_pass,
        "artifactCount": len(artifacts),
        "averageScore": round(sum(scores) / len(scores), 2),
        "passingCount": passing,
        "failingCount": len(artifacts) - passing,
        "minScore": min(scores),
        "maxScore": max(scores),
        "artifacts": artifacts,
    }


def persist_artifact_scores_sqlite(conn: sqlite3.Connection, run_id: str, roster: Optional[Dict[str, Any]]) -> int:
    """Persists normalized `contentRoster` rows into `artifact_scores` (SQLite schema v3)."""
    if not roster:
        return 0
    rid = str(roster.get("rosterId") or "artifacts")
    rows = roster.get("artifacts") or []
    for art in rows:
        conn.execute(
            "INSERT OR REPLACE INTO artifact_scores (run_id, roster_id, artifact_id, title, score, passed, metrics_json) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (run_id, rid, art["artifactId"], art["title"], float(art["score"]), 1 if art["passed"] else 0, json.dumps(art.get("metrics") or {})),
        )
    return len(rows)


def render_content_roster_markdown(roster: Optional[Dict[str, Any]]) -> str:
    """Renders compact Markdown section for configured `contentRoster` artifacts."""
    if not roster:
        return ""
    lines = [
        f"### {roster['title']} (`{roster['passingCount']}/{roster['artifactCount']}` Passing · Avg `{roster['averageScore']:.2f}` / Min `{roster['minScore']:.2f}` / Max `{roster['maxScore']:.2f}`)",
        "",
        "| ID | Title | Group | Score | Status |",
        "|:--- |:--- |:--- |:---: |:---: |",
    ]
    for a in roster["artifacts"][:50]:
        lines.append(f"| `{a['artifactId']}` | {a['title']} | {a.get('group') or '—'} | **{a['score']:.2f}** | {'PASS' if a['passed'] else 'FAIL'} |")
    return "\n".join(lines)


def render_content_roster_html(roster: Optional[Dict[str, Any]], esc: Callable[[Any], str]) -> str:
    """Renders compact HTML table for configured `contentRoster` artifacts inside Tab 3."""
    if not roster:
        return ""
    rows = "".join(
        f"<tr><td><code>{esc(a['artifactId'])}</code></td><td>{esc(a['title'])}</td><td>{esc(a.get('group') or '—')}</td>"
        f"<td><b>{a['score']:.2f}</b></td><td><span class='pill {'ok' if a['passed'] else 'bad'}'>{'PASS' if a['passed'] else 'FAIL'}</span></td></tr>"
        for a in roster["artifacts"][:100]
    )
    return (
        f"<h3>{esc(roster['title'])} ({roster['passingCount']}/{roster['artifactCount']} passing · avg {roster['averageScore']:.2f})</h3>"
        f"<table><thead><tr><th>ID</th><th>Title</th><th>Group</th><th>Score</th><th>Status</th></tr></thead><tbody>{rows}</tbody></table>"
    )
