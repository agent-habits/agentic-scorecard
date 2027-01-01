"""Machine-Readable Scoring Report Formatters (JSON, YAML, Pure-Scores CSV & Scorecard CSV).

Zero-dependency pure-Python stdlib module shared by CLI, API v1, MCP, and report
bundle writers. Emits strict UTF-8 LF output across every structured format.
"""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .rubric_breakdown import render_scorecard_csv
from .yaml_codec import dumps_yaml

SUPPORTED_EXPORT_FORMATS: Tuple[str, ...] = (
    "agent-md", "agent-json", "agent-yaml",
    "feedback-md",
    "backlog-md", "backlog-json", "backlog-yaml",
    "csv", "scores-csv", "json", "yaml", "html",
)

DIRECT_SCORE_FORMATS: Tuple[str, ...] = ("text", "json", "yaml", "csv", "scores-csv", "md")

SCORES_CSV_HEADERS: Tuple[str, ...] = (
    "RepoName", "Profile", "Strictness", "Level", "ParentID", "ID", "Title",
    "Weight", "MinRequired", "IsGatekeeper", "GatekeeperPassed",
    "Score", "FutureScore", "Delta", "Status",
)

_EXT_MAP: Dict[str, Dict[str, str]] = {
    "agent": {".json": "agent-json", ".yaml": "agent-yaml", ".yml": "agent-yaml", ".csv": "scores-csv", ".md": "agent-md"},
    "backlog": {".json": "backlog-json", ".yaml": "backlog-yaml", ".yml": "backlog-yaml", ".csv": "csv", ".md": "backlog-md"},
    "score": {".json": "json", ".yaml": "yaml", ".yml": "yaml", ".csv": "scores-csv", ".md": "md"},
}


def resolve_format(
    explicit_fmt: Optional[str],
    out_path: Optional[str | Path] = None,
    *,
    default: str = "md",
    kind: str = "agent",
) -> str:
    """Resolves explicit format names or auto-detects from output file extension."""
    raw = str(explicit_fmt or "").strip().lower()
    if raw == "yml":
        raw = "yaml"
    table = _EXT_MAP.get(kind, _EXT_MAP["score"])
    if raw:
        if raw in SUPPORTED_EXPORT_FORMATS or raw in ("text", "md"):
            if kind == "agent" and raw in ("md", "json", "yaml"):
                return f"agent-{raw}"
            if kind == "backlog" and raw in ("md", "json", "yaml"):
                return f"backlog-{raw}"
            if kind == "score" and raw == "md" and default == "feedback-md":
                return "feedback-md"
            return raw
        return raw
    if out_path is not None and str(out_path) not in ("", "-"):
        ext = Path(str(out_path)).suffix.lower()
        if ext in table:
            return table[ext]
    return default


def render_yaml_document(payload: Any, *, header: str = "Agentic Scorecard Machine-Readable Report") -> str:
    """Serializes any report payload into clean, LF-only 2-space commented YAML."""
    return dumps_yaml(payload, header_comment=header).replace("\r\n", "\n")


def _extract_report_and_meta(report_or_dossier: Dict[str, Any], repo_name: str = "") -> Tuple[Dict[str, Any], str, str, str]:
    is_dossier = isinstance(report_or_dossier.get("comprehensiveReport"), dict)
    rep = report_or_dossier["comprehensiveReport"] if is_dossier else report_or_dossier
    name = (
        repo_name
        or str(report_or_dossier.get("repoName") or "")
        or str((rep.get("targetRepo") or {}).get("name") or "")
        or "repo"
    )
    profile = str(rep.get("profile") or report_or_dossier.get("profile") or "")
    cal = report_or_dossier.get("calibration") or rep.get("calibration") or {}
    strictness = str(cal.get("strictness") or "")
    return rep, name, profile, strictness


def _status_for_row(score: float, is_gk: bool = False, gk_pass: bool = True, explicit: str = "") -> str:
    if explicit:
        return explicit
    if is_gk and not gk_pass:
        return "FAIL_GATE"
    return "PASS" if score >= 8.5 else "NEEDS_WORK" if score >= 7.0 else "ACTION_REQUIRED"


def _num_pair(node: Dict[str, Any]) -> Tuple[float, float, float]:
    pres = round(float(node.get("presentScore", node.get("score", 0.0)) or 0.0), 2)
    fut_raw = node.get("futureScore")
    fut = round(float(fut_raw), 2) if fut_raw is not None else pres
    delta_raw = node.get("potentialDelta")
    delta = round(float(delta_raw), 2) if delta_raw is not None else round(max(0.0, fut - pres), 2)
    return pres, fut, delta


def render_pure_scores_csv(report_or_dossier: Dict[str, Any], *, repo_name: str = "") -> str:
    """Exports pure hierarchical numeric scoring rows (15 RFC 4180 LF columns, zero prose)."""
    rep, name, profile, strictness = _extract_report_and_meta(report_or_dossier, repo_name=repo_name)
    csum = rep.get("summary") or {}
    s_pres = round(float(csum.get("finalScore", 0.0) or 0.0), 2)
    s_fut = round(float(csum.get("projectedFutureScore") if csum.get("projectedFutureScore") is not None else s_pres), 2)
    s_delta = round(float(csum.get("potentialGain") if csum.get("potentialGain") is not None else max(0.0, s_fut - s_pres)), 2)
    s_gk = bool(csum.get("gatekeepersPassed", True))
    s_status = str(csum.get("tier") or _status_for_row(s_pres, False, s_gk))

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(SCORES_CSV_HEADERS)
    w.writerow([name, profile, strictness, "summary", "", name, f"{name} Composite", 1.0, "", False, s_gk, s_pres, s_fut, s_delta, s_status])

    for d in rep.get("disciplines") or []:
        did = str(d.get("id") or "")
        dp, df, dd = _num_pair(d)
        w.writerow([name, profile, strictness, "discipline", name, did, str(d.get("title") or did), float(d.get("weight", 1.0) or 1.0), "", False, True, dp, df, dd, _status_for_row(dp, explicit=str(d.get("status") or ""))])
        for dm in d.get("domains") or []:
            dmid = str(dm.get("id") or "")
            mp, mf, md = _num_pair(dm)
            w.writerow([name, profile, strictness, "domain", did, dmid, str(dm.get("title") or dmid), float(dm.get("weight", 1.0) or 1.0), "", False, True, mp, mf, md, _status_for_row(mp, explicit=str(dm.get("status") or ""))])
            for cat in dm.get("categories") or []:
                cid = str(cat.get("id") or "")
                cp, cf, cd = _num_pair(cat)
                w.writerow([name, profile, strictness, "category", dmid, cid, str(cat.get("title") or cid), float(cat.get("weight", 1.0) or 1.0), "", False, True, cp, cf, cd, _status_for_row(cp, explicit=str(cat.get("status") or ""))])
                for cr in cat.get("criteria") or []:
                    crid = str(cr.get("id") or "")
                    rp, rf, rd = _num_pair(cr)
                    is_gk = bool(cr.get("isGatekeeper"))
                    gk_ok = bool(cr.get("gatekeeperPassed", True))
                    w.writerow([
                        name, profile, strictness, "criterion", cid, crid, str(cr.get("title") or crid),
                        float(cr.get("weight", 1.0) or 1.0), float(cr.get("minRequiredScore", 5.0) or 5.0),
                        is_gk, gk_ok, rp, rf, rd,
                        _status_for_row(rp, is_gk=is_gk, gk_pass=gk_ok, explicit=str(cr.get("status") or "")),
                    ])
    return buf.getvalue()


def render_criterion_scorecard_csv(report_or_dossier: Dict[str, Any]) -> str:
    """Exports the 18-column criterion scorecard CSV normalized to LF endings."""
    wrapped = report_or_dossier if isinstance(report_or_dossier.get("comprehensiveReport"), dict) else {"comprehensiveReport": report_or_dossier}
    return render_scorecard_csv(wrapped).replace("\r\n", "\n")


def _render_direct_markdown(report: Dict[str, Any], repo_name: str) -> str:
    csum = report.get("summary") or {}
    discs = report.get("disciplines") or []
    rows = "\n".join(
        f"| `{d.get('id')}` | {d.get('title')} | **{float(d.get('score', 0.0)):.2f}** | `{d.get('tier', '')}` |"
        for d in discs
    ) or "| *(none)* | — | — | — |"
    gks = csum.get("failedGatekeepers") or []
    gk_block = "\n".join(f"- {g}" for g in gks) or "- None"
    return (
        f"# Agentic Scorecard Report — `{repo_name}`\n\n"
        f"> **Score:** **{float(csum.get('finalScore', 0.0)):.2f} / 10.00 ({csum.get('tier', '—')}-Tier)** · "
        f"**Profile:** `{report.get('profile', 'comprehensive')}` · **Criteria:** `{csum.get('totalCriteria', 0)}`\n\n"
        f"## Disciplines\n\n| ID | Title | Score | Tier |\n|:--- |:--- |:---: |:---: |\n{rows}\n\n"
        f"## Failing Gatekeepers\n\n{gk_block}\n"
    )


def format_direct_score_report(report: Dict[str, Any], fmt: str, *, repo_name: str = "") -> str:
    """Formats a direct scoring report dict into json, yaml, scores-csv, csv, or md."""
    eff = str(fmt or "json").strip().lower()
    if eff == "yml":
        eff = "yaml"
    name = repo_name or str((report.get("targetRepo") or {}).get("name") or "repo")
    if eff == "json":
        return json.dumps(report, indent=2) + "\n"
    if eff == "yaml":
        return render_yaml_document(report, header=f"Agentic Scorecard Report — {name}")
    if eff == "scores-csv":
        return render_pure_scores_csv(report, repo_name=name)
    if eff == "csv":
        return render_criterion_scorecard_csv(report)
    if eff == "md":
        return _render_direct_markdown(report, name)
    raise ValueError(f"Unsupported direct report format '{fmt}'. Choose from: {', '.join(DIRECT_SCORE_FORMATS)}")


__all__ = [
    "DIRECT_SCORE_FORMATS", "SCORES_CSV_HEADERS", "SUPPORTED_EXPORT_FORMATS",
    "format_direct_score_report", "render_criterion_scorecard_csv",
    "render_pure_scores_csv", "render_yaml_document", "resolve_format",
]
