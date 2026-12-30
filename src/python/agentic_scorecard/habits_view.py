"""Rich Agent Habits detail builder for `/api/v1/habits` & `/api/v1/repos/:repo/habits`.

Hydrates every habit (H1..H7) with:
  - per-repo scores (never hiding H5/H7 behind `needsOperationalData`),
  - live read-only fallback for newly added H5 & H7 repo-readiness probes when older
    saved dossiers predate them,
  - full criterion breakdown (score, evidence, detractors, nextSteps, evidenceSource),
  - open findings scoped to that habit domain,
  - plain-English `whySummary` explaining *why* a habit is Practiced or what Needs work.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from .agent_habits_catalog import AGENT_HABITS_VERBATIM
from .finding_state import load_finding_states
from .findings import normalize_repo_findings
from .probes_habits import evaluate_habit_readiness_probes
from .rubric_store import RubricStore

_OPS_NOTES = {
    "habits.h5-optimizes-for-system-outcomes": "Repo readiness & handoff configs are scored now. Connecting live runtime telemetry in Settings → Integrations adds outcome proof (rollback rate, cycle time) for 9+.",
    "habits.h7-visible-accountability": "Ownership, traceability & audit-config readiness are scored now. Connecting live operational audit feeds in Settings → Integrations adds runtime decision traces for 9+.",
}
_READINESS_CRIT_TO_HABIT = {
    "habits.h5.outcome-config-and-planning": "habits.h5-optimizes-for-system-outcomes",
    "habits.h7.accountability-config-and-planning": "habits.h7-visible-accountability",
}


def _dedupe(items: List[str], limit: int = 3) -> List[str]:
    out: List[str] = []
    seen = set()
    for raw in items:
        s = str(raw or "").strip()
        if s and s.lower() not in seen:
            seen.add(s.lower())
            out.append(s)
        if len(out) >= limit:
            break
    return out


def _as_str_list(val: Any) -> List[str]:
    if isinstance(val, list):
        return [str(x).strip() for x in val if str(x).strip()]
    return [str(val).strip()] if isinstance(val, str) and val.strip() else []


def _detractor_texts(val: Any) -> List[str]:
    out: List[str] = []
    for d in (val if isinstance(val, list) else []):
        txt = str(d.get("issue") or d.get("title") or "").strip() if isinstance(d, dict) else str(d or "").strip()
        if txt:
            out.append(txt)
    return out


def _next_step_texts(val: Any) -> List[str]:
    out: List[str] = []
    for s in (val if isinstance(val, list) else []):
        txt = str(s.get("action") or s.get("step") or "").strip() if isinstance(s, dict) else str(s or "").strip()
        if txt:
            out.append(txt)
    return out


def _load_habit_defs() -> Dict[str, List[Dict[str, Any]]]:
    store = RubricStore(Path(__file__).resolve().parents[3])
    disc = store.load_discipline("agent-habits", tier="full-catalog")
    out: Dict[str, List[Dict[str, Any]]] = {}
    for dom in disc.get("domains") or []:
        crits = [cr for cat in dom.get("categories") or [] for cr in cat.get("criteria") or []]
        out[str(dom["id"])] = crits
    return out


def _extract_saved_habit_data(dossier: Dict[str, Any]) -> tuple[Dict[str, float], Dict[str, Dict[str, Any]]]:
    dom_scores: Dict[str, float] = {}
    crit_hits: Dict[str, Dict[str, Any]] = {}
    for disc in (dossier.get("comprehensiveReport") or {}).get("disciplines") or []:
        if disc.get("id") != "agent-habits":
            continue
        for dom in disc.get("domains") or []:
            hid = str(dom.get("id") or "")
            if dom.get("score") is not None:
                dom_scores[hid] = round(float(dom["score"]), 2)
            for cat in dom.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    cid = str(cr.get("id") or "")
                    if cid:
                        crit_hits[cid] = {
                            "score": round(float(cr["score"]), 2) if cr.get("score") is not None else None,
                            "evidence": _as_str_list(cr.get("evidence")),
                            "detractors": _detractor_texts(cr.get("detractors")),
                            "nextSteps": _next_step_texts(cr.get("nextSteps")),
                            "isGatekeeper": bool(cr.get("isGatekeeper")),
                            "evidenceSource": str(cr.get("evidenceSource") or "internal-repo"),
                        }
    return dom_scores, crit_hits


def _build_why_summary(status: str, avg: Optional[float], criteria: List[Dict[str, Any]], findings_cnt: int, practiced_n: int, needs_work_n: int, repo_count: int) -> str:
    if avg is None:
        return "No repository-level criteria have been evaluated for this habit yet."
    internal = [c for c in criteria if c["evidenceSource"] != "external-operational" and c["avgScore"] is not None]
    internal.sort(key=lambda c: float(c["avgScore"] or 0.0))
    if status == "practiced":
        top = internal[-1] if internal else None
        ev = f" Top driver: {top['title']} ({top['avgScore']:.2f})." if top else ""
        scope = f"{practiced_n}/{repo_count} repos >= 7.0." if repo_count > 1 else (top["evidence"][0] if (top and top["evidence"]) else "Criteria meet the 7.0 practiced target.")
        return f"Practiced (avg {avg:.2f}/10). {scope}{ev}".strip()
    weak = internal[0] if internal else None
    gap = f" {weak['detractors'][0]}" if (weak and weak["detractors"]) else (f" Weakest: {weak['title']} ({weak['avgScore']:.2f})." if weak else "")
    scope = f"{needs_work_n}/{repo_count} repos below 7.0." if repo_count > 1 else f"Score {avg:.2f}/10 is below 7.0."
    f_note = f" {findings_cnt} open finding{'s' if findings_cnt != 1 else ''} linked." if findings_cnt > 0 else ""
    return f"Needs work: {scope}{gap}{f_note}".strip()


def build_habits_matrix_v1(entries: List[Dict[str, Any]], *, envelope_fn: Callable[..., Dict[str, Any]]) -> Dict[str, Any]:
    """Builds detailed `GET /api/v1/habits` & `GET /api/v1/repos/:repo/habits` payloads."""
    habit_defs = _load_habit_defs()
    per_repo: Dict[str, Dict[str, Any]] = {}
    findings_by_habit: Dict[str, List[Dict[str, Any]]] = {}

    for entry in entries:
        d = entry["dossier"]
        root = Path(entry["root"])
        slug = str(entry.get("slug") or d.get("repoName") or root.name)
        dom_scores, crit_hits = _extract_saved_habit_data(d)
        # Read-only readiness fallback for older dossiers missing H5/H7 readiness criteria
        if any(cid not in crit_hits for cid in _READINESS_CRIT_TO_HABIT):
            fb = evaluate_habit_readiness_probes(root)
            for cid, res in fb.items():
                if cid not in crit_hits:
                    crit_hits[cid] = {
                        "score": round(float(res["score"]), 2),
                        "evidence": _as_str_list(res.get("evidence")),
                        "detractors": _detractor_texts(res.get("detractors")),
                        "nextSteps": _next_step_texts(res.get("nextSteps")),
                        "isGatekeeper": False,
                        "evidenceSource": "internal-repo",
                    }
        per_repo[slug] = {"domScores": dom_scores, "critHits": crit_hits}
        fnds = normalize_repo_findings(slug, d, state_map=load_finding_states(root))
        for f in fnds:
            dom_id = str(f.get("domainId") or "")
            if f.get("status") == "open" and dom_id.startswith("habits."):
                ps = f.get("plainSummary") if isinstance(f.get("plainSummary"), dict) else {}
                findings_by_habit.setdefault(dom_id, []).append({
                    "id": f.get("id"), "repo": slug,
                    "title": ps.get("headline") or f.get("title") or f.get("ruleId"),
                    "whatWeFound": ps.get("whatWeFound") or "",
                    "whatToDo": ps.get("whatToDo") or f.get("remediation") or "",
                    "severity": f.get("severity"), "status": f.get("status"),
                    "valueLabel": f.get("valueLabel"), "effortLabel": f.get("effortLabel"),
                    "scoreDelta": f.get("scoreDelta"), "estimatedGain": f.get("estimatedGain"),
                    "roiScore": float(f.get("roiScore") or 0.0),
                    "priorityIndex": float(f.get("priorityIndex") or 0.0),
                    "criterionId": f.get("criterionId") or f.get("ruleId"),
                })

    rows: List[Dict[str, Any]] = []
    for num, short_title, hid, url, desc in AGENT_HABITS_VERBATIM:
        defs = habit_defs.get(hid) or []
        int_defs = [cr for cr in defs if cr.get("evidenceSource") != "external-operational"]
        ext_defs = [cr for cr in defs if cr.get("evidenceSource") == "external-operational"]
        by_repo: Dict[str, Optional[float]] = {}
        for slug, info in per_repo.items():
            # Include fallback readiness criteria in domain score when hydrated live
            int_scores = [info["critHits"][cr["id"]]["score"] for cr in int_defs if cr["id"] in info["critHits"] and info["critHits"][cr["id"]]["score"] is not None]
            if hid in _OPS_NOTES and int_scores:
                by_repo[slug] = round(sum(int_scores) / len(int_scores), 2)
            elif hid in info["domScores"]:
                by_repo[slug] = info["domScores"][hid]
            elif int_scores:
                by_repo[slug] = round(sum(int_scores) / len(int_scores), 2)
            else:
                by_repo[slug] = None

        crit_rows: List[Dict[str, Any]] = []
        for cr in defs:
            cid = str(cr["id"])
            ev_src = str(cr.get("evidenceSource") or "internal-repo")
            repo_scores: Dict[str, Optional[float]] = {}
            ev_pool, det_pool, nxt_pool = [], [], []
            for slug, info in per_repo.items():
                hit = info["critHits"].get(cid)
                repo_scores[slug] = hit["score"] if hit else None
                if hit:
                    ev_pool.extend(hit["evidence"])
                    det_pool.extend(hit["detractors"])
                    nxt_pool.extend(hit["nextSteps"])
            vals = [v for v in repo_scores.values() if v is not None]
            c_avg = round(sum(vals) / len(vals), 2) if vals else None
            c_status = "awaiting_ops" if (ev_src == "external-operational" and c_avg is None) else ("practiced" if (c_avg is not None and c_avg >= 7.0) else ("needs_work" if c_avg is not None else "awaiting_ops"))
            crit_rows.append({
                "id": cid, "title": str(cr.get("title") or cid), "evidenceSource": ev_src,
                "isGatekeeper": bool(cr.get("isGatekeeper")),
                "avgScore": c_avg, "minScore": min(vals) if vals else None, "maxScore": max(vals) if vals else None,
                "status": c_status,
                "operationalNote": str(cr.get("operationalNote") or ""),
                "evidence": _dedupe(ev_pool, 3),
                "detractors": _dedupe(det_pool, 3),
                "nextSteps": _dedupe(nxt_pool or _as_str_list(cr.get("improvementPlaybook")), 3),
                "repoScores": repo_scores,
            })

        vals = [v for v in by_repo.values() if v is not None]
        avg_sc = round(sum(vals) / len(vals), 2) if vals else None
        practiced_n = sum(1 for v in vals if v >= 7.0)
        needs_work_n = sum(1 for v in vals if v < 7.0)
        status = "practiced" if (avg_sc is not None and avg_sc >= 7.0) else ("needs_work" if avg_sc is not None else "not_scored")
        status_label = {"practiced": "Practiced", "needs_work": "Needs work", "not_scored": "Not scored"}[status]
        h_fnds = sorted(findings_by_habit.get(hid) or [], key=lambda x: (-x["roiScore"], -x["priorityIndex"], str(x["id"])))
        rows.append({
            "habitId": hid, "habitNumber": num, "title": f"H{num} — {short_title}", "description": desc, "url": url,
            "repos": by_repo, "avgScore": avg_sc, "minScore": min(vals) if vals else None, "maxScore": max(vals) if vals else None,
            "practicedCount": practiced_n, "needsWorkCount": needs_work_n,
            "status": status, "statusLabel": status_label,
            "needsOperationalData": avg_sc is None,
            "hasOperationalTrack": bool(ext_defs),
            "operationalNote": _OPS_NOTES.get(hid, ""),
            "whySummary": _build_why_summary(status, avg_sc, crit_rows, len(h_fnds), practiced_n, needs_work_n, len(vals)),
            "criteriaCount": len(crit_rows), "internalCriteriaCount": len(int_defs), "externalCriteriaCount": len(ext_defs),
            "criteria": crit_rows, "findingsCount": len(h_fnds), "findings": h_fnds[:10],
        })
    return envelope_fn({"habits": rows, "repoCount": len(entries)}, source="saved-run")


__all__ = ["build_habits_matrix_v1"]
