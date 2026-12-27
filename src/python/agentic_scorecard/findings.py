"""Unified finding normalization, deduplication, querying, and export helpers.

Transforms gatekeeper failures, criterion gaps, component anomalies (deduplicating
parent/child overlapping hits), structural lint violations, and operational gaps
into one canonical `Finding` shape with stable SHA-1 identifiers.
"""

from __future__ import annotations

import csv
import hashlib
import io
from collections import Counter
from typing import Any, Dict, List, Optional

SEVERITY_RANK: Dict[str, int] = {"critical": 4, "high": 3, "medium": 2, "low": 1}
_EFFORT_ORDER = {"S": 1, "M": 2, "L": 3}


def compute_finding_id(repo: str, ftype: str, rule_id: str, path: str = "", line_bucket: int = 0) -> str:
    """Computes a deterministic SHA-1 identifier (`fnd-<16 hex chars>`)."""
    norm_path = str(path or "").replace("\\", "/").strip("/")
    raw = f"{repo}|{ftype}|{rule_id}|{norm_path}|{int(line_bucket)}"
    return f"fnd-{hashlib.sha1(raw.encode('utf-8')).hexdigest()[:16]}"


def _severity_from_score(score: float, *, weight: float = 1.0, is_gatekeeper: bool = False) -> str:
    if is_gatekeeper and score < 5.0:
        return "critical"
    if score < 5.0 or (score < 6.0 and weight >= 1.2):
        return "high"
    if score < 7.2:
        return "medium"
    return "low"


def _effort_from_gap(gap: float) -> str:
    if gap <= 1.2:
        return "S"
    if gap <= 2.5:
        return "M"
    return "L"


def _apply_state(item: Dict[str, Any], state_map: Dict[str, Any]) -> Dict[str, Any]:
    st = state_map.get(item["id"]) or {}
    item["status"] = str(st.get("status") or "open")
    item["statusReason"] = str(st.get("reason") or "")
    return item


def _base_actions(ftype: str, path: str = "") -> List[Dict[str, Any]]:
    actions = [
        {"id": "accept_risk", "label": "Accept risk", "requiresReason": True},
        {"id": "dismiss", "label": "Dismiss", "requiresReason": True},
        {"id": "export", "label": "Export draft", "requiresReason": False},
    ]
    if ftype == "component_anomaly" and path:
        actions.append({"id": "config_preview", "label": "Preview config fix", "requiresReason": False, "path": path})
    return actions


def _dedupe_component_anomalies(anomalies: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Drops parent-component anomaly hits when a more specific child shares the same code."""
    normalized = []
    for a in anomalies:
        code = str(a.get("code") or a.get("type") or "ANOMALY")
        comp_path = str(a.get("path") or a.get("componentId") or "").replace("\\", "/").strip("/")
        normalized.append((code, comp_path, a))
    kept: List[Dict[str, Any]] = []
    for code, comp_path, a in normalized:
        if comp_path and any(
            oc == code and op != comp_path and op.startswith(comp_path + "/")
            for oc, op, _ in normalized
        ):
            continue
        kept.append(a)
    return kept


def _make_finding(
    repo_slug: str,
    ftype: str,
    rule_id: str,
    title: str,
    *,
    severity: str,
    discipline_id: str = "",
    path: str = "",
    line_bucket: int = 0,
    score: Optional[float] = None,
    target_score: Optional[float] = None,
    priority_index: float = 0.0,
    effort: str = "S",
    estimated_gain: float = 0.0,
    evidence: Optional[List[str]] = None,
    remediation: str = "",
    state_map: Dict[str, Any],
) -> Dict[str, Any]:
    fid = compute_finding_id(repo_slug, ftype, rule_id, path, line_bucket)
    norm_path = str(path or "").replace("\\", "/").strip("/")
    item: Dict[str, Any] = {
        "id": fid,
        "repo": repo_slug,
        "type": ftype,
        "severity": severity,
        "status": "open",
        "statusReason": "",
        "ruleId": rule_id,
        "title": title,
        "disciplineId": discipline_id,
        "path": norm_path,
        "lineBucket": int(line_bucket),
        "score": round(float(score), 2) if score is not None else None,
        "targetScore": round(float(target_score), 2) if target_score is not None else None,
        "priorityIndex": round(float(priority_index), 2),
        "effort": effort,
        "estimatedGain": round(max(0.0, float(estimated_gain)), 2),
        "evidence": [str(e) for e in (evidence or []) if str(e).strip()],
        "remediation": str(remediation or ""),
        "actions": _base_actions(ftype, norm_path),
    }
    return _apply_state(item, state_map)


def normalize_repo_findings(
    repo_slug: str,
    dossier: Dict[str, Any],
    state_map: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """Normalizes all gap/failure signals inside a repo dossier into unified `Finding` items."""
    smap = dict((state_map or {}).get("states") if isinstance(state_map, dict) and "states" in state_map else (state_map or {}))
    comp = dossier.get("comprehensiveReport") or {}
    summary = comp.get("summary") or {}
    findings: List[Dict[str, Any]] = []
    seen_ids = set()

    def _add(item: Dict[str, Any]) -> None:
        if item["id"] not in seen_ids:
            seen_ids.add(item["id"])
            findings.append(item)

    # 1. Required-check / gatekeeper failures
    for gk in summary.get("failedGatekeepers") or []:
        rule_id = gk.get("criterionId") or gk.get("id") if isinstance(gk, dict) else str(gk)
        sc = float(gk.get("score")) if isinstance(gk, dict) and gk.get("score") is not None else 0.0
        _add(_make_finding(
            repo_slug, "required_check", str(rule_id), f"Required check failed: {rule_id}",
            severity="critical", score=sc, target_score=5.0, priority_index=10.0,
            effort="M", estimated_gain=round(max(0.5, 5.0 - sc), 2),
            evidence=[f"Gatekeeper criterion `{rule_id}` failed the minimum passing bar."],
            remediation=f"Remediate gatekeeper `{rule_id}` and re-run verification.",
            state_map=smap,
        ))

    # 2. Criterion gaps + external operational gaps
    for disc in comp.get("disciplines") or []:
        did = str(disc.get("id") or "")
        dw = float(disc.get("weight") or 1.0)
        for dom in disc.get("domains") or []:
            for cat in dom.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    cid = str(cr.get("id") or "")
                    sc = float(cr.get("score") if cr.get("score") is not None else 10.0)
                    ev_src = str(cr.get("evidenceSource") or "internal-repo")
                    if ev_src == "external-operational" and sc < 8.5:
                        gap = round(max(0.0, 8.5 - sc), 2)
                        _add(_make_finding(
                            repo_slug, "operational_gap", cid, str(cr.get("title") or cid),
                            severity="low" if sc >= 6.5 else "medium", discipline_id=did,
                            score=sc, target_score=8.5, priority_index=round(gap * dw * 0.8, 2),
                            effort="M", estimated_gain=round(gap * 0.2, 2),
                            evidence=list(cr.get("evidence") or [])[:3],
                            remediation=f"Connect operational telemetry feed for `{cid}`.",
                            state_map=smap,
                        ))
                        continue
                    if sc >= 8.5:
                        continue
                    target = round(min(10.0, sc + min(1.5, max(0.5, 9.0 - sc))), 2)
                    gap = round(max(0.0, target - sc), 2)
                    detractors = [
                        d.get("issue") if isinstance(d, dict) else str(d)
                        for d in (cr.get("detractors") or [])[:3]
                    ]
                    nxt = cr.get("nextSteps") or []
                    rem = str(nxt[0].get("action") if nxt and isinstance(nxt[0], dict) else (nxt[0] if nxt else ""))
                    _add(_make_finding(
                        repo_slug, "criterion_gap", cid, str(cr.get("title") or cid),
                        severity=_severity_from_score(sc, weight=dw, is_gatekeeper=bool(cr.get("isGatekeeper"))),
                        discipline_id=did, score=sc, target_score=target,
                        priority_index=round((10.0 - sc) * dw, 2),
                        effort=_effort_from_gap(10.0 - sc),
                        estimated_gain=round(gap * (dw / 10.0), 2),
                        evidence=(list(cr.get("evidence") or [])[:2] + detractors)[:4],
                        remediation=rem or f"Improve `{cid}` toward {target:.1f}/10.",
                        state_map=smap,
                    ))

    # 3. Component anomalies (de-duplicated across parent/child paths)
    raw_anoms = list((dossier.get("componentAudit") or {}).get("anomalies") or [])
    for an in _dedupe_component_anomalies(raw_anoms):
        code = str(an.get("code") or an.get("type") or "COMPONENT_ANOMALY")
        path = str(an.get("path") or an.get("componentId") or "")
        sev_raw = str(an.get("severity") or "medium").lower()
        sev = sev_raw if sev_raw in SEVERITY_RANK else ("high" if sev_raw == "major" else "medium")
        msg = str(an.get("message") or an.get("detail") or f"{code} on {path}")
        _add(_make_finding(
            repo_slug, "component_anomaly", code, f"{code}: {path or repo_slug}",
            severity=sev, path=path, priority_index=round(SEVERITY_RANK[sev] * 1.8, 2),
            effort="S", estimated_gain=0.15, evidence=[msg],
            remediation=str(an.get("suggestion") or an.get("action") or f"Triage component `{path}` in config."),
            state_map=smap,
        ))

    # 4. Optional structural lint violations
    lint_v = (dossier.get("structuralLint") or {}).get("violations") or {}
    for bucket, entries in lint_v.items():
        if not isinstance(entries, list):
            continue
        for ent in entries[:20]:
            p = str(ent.get("file") or ent.get("path") or "") if isinstance(ent, dict) else ""
            msg = str(ent.get("message") or ent.get("issue") or ent) if isinstance(ent, dict) else str(ent)
            ln = int(ent.get("line") or 0) if isinstance(ent, dict) and str(ent.get("line") or "").isdigit() else 0
            _add(_make_finding(
                repo_slug, "structural_lint", f"lint:{bucket}", f"Structural lint ({bucket}): {p or msg[:48]}",
                severity="high" if bucket in ("astLintIssues", "jsonErrors") else "medium",
                path=p, line_bucket=(ln // 20) * 20, priority_index=5.5,
                effort="S", estimated_gain=0.2, evidence=[msg],
                remediation=f"Resolve `{bucket}` violation in `{p or repo_slug}`.",
                state_map=smap,
            ))

    findings.sort(key=lambda x: (-SEVERITY_RANK.get(x["severity"], 0), -x["priorityIndex"], x["id"]))
    return findings


def query_findings(
    findings: List[Dict[str, Any]],
    *,
    repo: Optional[str] = None,
    severity: Optional[str] = None,
    ftype: Optional[str] = None,
    status: Optional[str] = None,
    q: Optional[str] = None,
    sort: str = "priority",
    page: int = 1,
    page_size: int = 50,
) -> Dict[str, Any]:
    """Filters, facets, sorts, and paginates a list of normalized `Finding` records."""
    needle = str(q or "").strip().lower()
    matched: List[Dict[str, Any]] = []
    for f in findings:
        if repo and f["repo"] != repo:
            continue
        if severity and f["severity"] != severity:
            continue
        if ftype and f["type"] != ftype:
            continue
        if status and f["status"] != status:
            continue
        if needle and needle not in f"{f['id']} {f['title']} {f['ruleId']} {f['path']} {f['remediation']}".lower():
            continue
        matched.append(f)

    facets = {
        "repo": dict(Counter(f["repo"] for f in findings)),
        "severity": dict(Counter(f["severity"] for f in findings)),
        "type": dict(Counter(f["type"] for f in findings)),
        "status": dict(Counter(f["status"] for f in findings)),
    }
    if sort == "severity":
        matched.sort(key=lambda x: (-SEVERITY_RANK.get(x["severity"], 0), -x["priorityIndex"], x["id"]))
    elif sort == "gain":
        matched.sort(key=lambda x: (-x["estimatedGain"], -x["priorityIndex"], x["id"]))
    elif sort == "effort":
        matched.sort(key=lambda x: (_EFFORT_ORDER.get(x["effort"], 9), -x["priorityIndex"], x["id"]))
    else:
        matched.sort(key=lambda x: (-x["priorityIndex"], -SEVERITY_RANK.get(x["severity"], 0), x["id"]))

    pg = max(1, int(page))
    ps = max(1, min(200, int(page_size)))
    start = (pg - 1) * ps
    return {"items": matched[start:start + ps], "total": len(matched), "page": pg, "pageSize": ps, "facets": facets}


def export_findings(findings: List[Dict[str, Any]], fmt: str = "markdown") -> Any:
    """Exports findings as `markdown`, `csv`, or dry-run GitHub `issues` draft list."""
    mode = str(fmt or "markdown").lower()
    if mode == "csv":
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["id", "repo", "type", "severity", "status", "ruleId", "path", "score", "priorityIndex", "effort", "title", "remediation"])
        for f in findings:
            writer.writerow([f["id"], f["repo"], f["type"], f["severity"], f["status"], f["ruleId"], f["path"], f["score"], f["priorityIndex"], f["effort"], f["title"], f["remediation"]])
        return buf.getvalue()
    if mode == "issues":
        return [
            {
                "title": f"[{f['severity'].upper()}] {f['title']} ({f['repo']})",
                "labels": ["agentic-scorecard", f"severity:{f['severity']}", f"type:{f['type']}"],
                "body": f"**Finding ID:** `{f['id']}`\n**Rule:** `{f['ruleId']}`\n**Path:** `{f['path'] or '(repo)'}`\n\n### Remediation\n{f['remediation']}\n\n### Evidence\n" + "\n".join(f"- {e}" for e in f["evidence"]),
                "dryRun": True,
            }
            for f in findings
        ]
    lines = ["# Agentic Scorecard — Findings Export", "", "| ID | Repo | Severity | Status | Type | Rule | Remediation |", "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |"]
    for f in findings:
        lines.append(f"| `{f['id']}` | `{f['repo']}` | `{f['severity']}` | `{f['status']}` | `{f['type']}` | `{f['ruleId']}` | {f['remediation'].replace('|', '/')} |")
    return "\n".join(lines) + "\n"


__all__ = [
    "SEVERITY_RANK",
    "compute_finding_id",
    "export_findings",
    "normalize_repo_findings",
    "query_findings",
]
