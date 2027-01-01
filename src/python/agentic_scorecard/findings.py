"""Unified finding normalization, deduplication, querying, and export helpers.

Transforms gatekeeper failures, criterion gaps, component anomalies (deduplicating
parent/child overlapping hits), structural lint violations, and operational gaps
into one canonical `Finding` shape with stable SHA-1 identifiers.
"""

from __future__ import annotations

import csv
import hashlib
import io
import re
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

from .finding_explainer import CLEAN_CRITERION_TITLES
from .finding_lifecycle import reconcile_repo_findings_lifecycle
from .findings_query import enrich_repo_findings, query_findings_extended

SEVERITY_RANK: Dict[str, int] = {"critical": 4, "high": 3, "medium": 2, "low": 1}
_EFFORT_ORDER = {"S": 1, "M": 2, "L": 3}
_GK_PARSE_RE = re.compile(r"^([a-z][a-z0-9_.-]+)(?:\s*\(([^)]*)\))?(?::\s*scored\s*([\d.]+)\s*<\s*(?:required\s*)?([\d.]+))?", re.IGNORECASE)


def compute_finding_id(repo: str, ftype: str, rule_id: str, path: str = "", line_bucket: int = 0) -> str:
    """Computes a deterministic SHA-1 identifier (`fnd-<16 hex chars>`)."""
    norm_path = str(path or "").replace("\\", "/").strip("/")
    raw = f"{repo}|{ftype}|{rule_id}|{norm_path}|{int(line_bucket)}"
    return f"fnd-{hashlib.sha1(raw.encode('utf-8')).hexdigest()[:16]}"


def _severity_from_score(score: float, *, weight: float = 1.0, is_gatekeeper: bool = False) -> str:
    if is_gatekeeper and score < 5.0: return "critical"
    if score < 5.0 or (score < 6.0 and weight >= 1.2): return "high"
    return "medium" if score < 7.2 else "low"


def _effort_from_gap(gap: float) -> str:
    return "S" if gap <= 1.2 else ("M" if gap <= 2.5 else "L")


def _apply_state(item: Dict[str, Any], state_map: Dict[str, Any]) -> Dict[str, Any]:
    st = state_map.get(item["id"]) or {}
    item["status"] = str(st.get("status") or "open")
    item["statusReason"] = str(st.get("reason") or "")
    return item


def _as_str_list(val: Any, limit: int = 3) -> List[str]:
    if isinstance(val, str): return [val.strip()] if val.strip() else []
    if isinstance(val, (list, tuple)): return [str(x).strip() for x in val[:limit] if str(x).strip()]
    return [str(val).strip()] if val else []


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
        if comp_path and any(oc == code and op != comp_path and op.startswith(comp_path + "/") for oc, op, _ in normalized): continue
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
    estimated_gain: float = 0.0, evidence: Optional[List[str]] = None, remediation: str = "",
    next_steps: Optional[List[str]] = None, state_map: Dict[str, Any],
) -> Dict[str, Any]:
    fid = compute_finding_id(repo_slug, ftype, rule_id, path, line_bucket)
    norm_path = str(path or "").replace("\\", "/").strip("/")
    item: Dict[str, Any] = {
        "id": fid, "repo": repo_slug, "type": ftype, "severity": severity, "status": "open", "statusReason": "",
        "ruleId": rule_id, "title": title, "disciplineId": discipline_id, "path": norm_path,
        "lineBucket": int(line_bucket),
        "score": round(float(score), 2) if score is not None else None,
        "targetScore": round(float(target_score), 2) if target_score is not None else None,
        "priorityIndex": round(float(priority_index), 2), "effort": effort,
        "estimatedGain": round(max(0.0, float(estimated_gain)), 2),
        "evidence": [str(e) for e in (evidence or []) if str(e).strip()],
        "remediation": str(remediation or ""),
        "nextSteps": [str(s).strip() for s in (next_steps or []) if str(s).strip()],
        "actions": _base_actions(ftype, norm_path),
    }
    return _apply_state(item, state_map)


def normalize_repo_findings(
    repo_slug: str,
    dossier: Dict[str, Any],
    state_map: Optional[Dict[str, Any]] = None,
    *,
    repo_root: Optional[Any] = None,
    include_resolved: bool = False,
    persist_lifecycle: bool = False,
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

    # Index criteria once so required_check failures pull real scores, evidence & repo-specific next steps.
    crit_map: Dict[str, Tuple[str, float, Dict[str, Any]]] = {}
    for disc in comp.get("disciplines") or []:
        d_id, d_w = str(disc.get("id") or ""), float(disc.get("weight") or 1.0)
        for dom in disc.get("domains") or []:
            for cat in dom.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    c_id = str(cr.get("id") or "")
                    if c_id:
                        crit_map[c_id] = (d_id, d_w, cr)

    # 1. Required-check / gatekeeper failures (hydrate real repo evidence, never tautological jargon)
    for gk in summary.get("failedGatekeepers") or []:
        if isinstance(gk, dict):
            rule_id = str(gk.get("criterionId") or gk.get("id") or "").strip()
            parsed_sc = float(gk["score"]) if gk.get("score") is not None else None
            parsed_req = float(gk["minRequiredScore"]) if gk.get("minRequiredScore") is not None else None
            parsed_title = str(gk.get("title") or "").strip()
        else:
            raw_gk = str(gk).strip()
            m = _GK_PARSE_RE.match(raw_gk)
            rule_id = m.group(1).strip() if m else raw_gk
            parsed_title = (m.group(2) or "").strip() if m else ""
            parsed_sc = float(m.group(3)) if (m and m.group(3)) else None
            parsed_req = float(m.group(4)) if (m and m.group(4)) else None
        d_id, d_w, cr = crit_map.get(rule_id, ("", 1.0, {}))
        sc = parsed_sc if parsed_sc is not None else (float(cr["score"]) if cr.get("score") is not None else 0.0)
        target = parsed_req if parsed_req is not None else (float(cr["minRequiredScore"]) if cr.get("minRequiredScore") is not None else 6.5)
        title = CLEAN_CRITERION_TITLES.get(rule_id) or str(cr.get("title") or parsed_title or rule_id)
        cr_ev = _as_str_list(cr.get("evidence"), 6)
        raw_dets = cr.get("detractors")
        det_list = raw_dets if isinstance(raw_dets, list) else ([raw_dets] if raw_dets else [])
        cr_det = [d.get("issue") if isinstance(d, dict) else str(d) for d in det_list[:5]]
        ev_out = [e for e in (cr_ev + cr_det) if e] or [f"Scored {sc:.2f}/10 vs required baseline {target:.2f} in {repo_slug}."]
        nxt = cr.get("nextSteps") or []
        nxt_strs = [str(n.get("action") if isinstance(n, dict) else n).strip() for n in nxt[:5] if str(n.get("action") if isinstance(n, dict) else n).strip()]
        rem = nxt_strs[0] if nxt_strs else ""
        est_gain = round(max(0.15, max(0.4, target - sc) * (d_w / 10.0)), 2)
        _add(_make_finding(
            repo_slug, "required_check", rule_id, title,
            severity="critical" if sc < 5.0 else "high", discipline_id=d_id,
            score=sc, target_score=target, priority_index=round(max(7.0, (10.0 - sc) * max(1.0, d_w)), 2),
            effort=_effort_from_gap(max(0.5, target - sc)), estimated_gain=est_gain,
            evidence=ev_out, remediation=rem, next_steps=nxt_strs, state_map=smap,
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
                            evidence=_as_str_list(cr.get("evidence"), 3),
                            remediation=f"Connect operational telemetry feed for `{cid}`.",
                            state_map=smap,
                        ))
                        continue
                    if sc >= 8.5:
                        continue
                    target = round(min(10.0, sc + min(1.5, max(0.5, 9.0 - sc))), 2)
                    gap = round(max(0.0, target - sc), 2)
                    detractors = [d.get("issue") if isinstance(d, dict) else str(d) for d in (cr.get("detractors") or [])[:5]]
                    nxt = cr.get("nextSteps") or []
                    nxt_strs = [str(n.get("action") if isinstance(n, dict) else n).strip() for n in nxt[:5] if str(n.get("action") if isinstance(n, dict) else n).strip()]
                    rem = nxt_strs[0] if nxt_strs else ""
                    _add(_make_finding(
                        repo_slug, "criterion_gap", cid, str(cr.get("title") or cid),
                        severity=_severity_from_score(sc, weight=dw, is_gatekeeper=bool(cr.get("isGatekeeper"))),
                        discipline_id=did, score=sc, target_score=target,
                        priority_index=round((10.0 - sc) * dw, 2), effort=_effort_from_gap(10.0 - sc),
                        estimated_gain=round(gap * (dw / 10.0), 2),
                        evidence=(_as_str_list(cr.get("evidence"), 6) + detractors)[:10],
                        remediation=rem or f"Improve `{cid}` toward {target:.1f}/10.",
                        next_steps=nxt_strs, state_map=smap,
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

    enrich_repo_findings(findings, dossier)
    findings = reconcile_repo_findings_lifecycle(repo_root, repo_slug, dossier, findings, include_resolved=include_resolved, persist=persist_lifecycle, state_map=state_map)
    findings.sort(key=lambda x: (-SEVERITY_RANK.get(x["severity"], 0), -x["priorityIndex"], x["id"]))
    return findings


def query_findings(
    findings: List[Dict[str, Any]], *, repo: Optional[str] = None, severity: Optional[str] = None,
    ftype: Optional[str] = None, status: Optional[str] = None, q: Optional[str] = None,
    sort: str = "priority", page: int = 1, page_size: int = 50, **kwargs: Any,
) -> Dict[str, Any]:
    """Filters, facets, sorts, and paginates a list of normalized `Finding` records."""
    return query_findings_extended(findings, repo=repo, severity=severity, ftype=ftype, status=status, q=q, sort=sort, page=page, page_size=page_size, **kwargs)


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
