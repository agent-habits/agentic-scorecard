"""Hierarchical Discipline/Domain Present-vs-Future Scorecard & Portable Backlog Exporter."""
from __future__ import annotations

import csv
import io
import re
from typing import Any, Dict, List, Set, Tuple

from .calibration import HORIZON_PRESETS, compute_realistic_criterion_target, select_sprint_criteria_ids

_CID_RE = re.compile(r"^\[([a-z0-9._-]+)\]\s*")


def _status_for(score: float, is_gk: bool = False, gk_pass: bool = True) -> str:
    if is_gk and not gk_pass:
        return "FAIL_GATE"
    return "PASS" if score >= 8.5 else "NEEDS_WORK" if score >= 7.0 else "ACTION_REQUIRED"


def _index_meta(rubric_pack: Dict[str, Any] | None) -> Dict[str, Dict[str, Any]]:
    meta: Dict[str, Dict[str, Any]] = {}
    for d in (rubric_pack or {}).get("disciplines") or []:
        for dom in d.get("domains") or []:
            for cat in dom.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    meta[cr["id"]] = {
                        "industryStandards": list(cr.get("industryStandards") or cat.get("industryStandards") or dom.get("industryStandards") or d.get("industryStandards") or []),
                        "improvementPlaybook": list(cr.get("improvementPlaybook") or cat.get("improvementPlaybook") or dom.get("improvementPlaybook") or d.get("improvementPlaybook") or []),
                        "actionItemTemplates": list(cr.get("actionItemTemplates") or cat.get("actionItemTemplates") or dom.get("actionItemTemplates") or d.get("actionItemTemplates") or []),
                        "agentInstructions": str(cr.get("agentInstructions") or cat.get("agentInstructions") or dom.get("agentInstructions") or d.get("agentInstructions") or ""),
                    }
    return meta


def _wavg(nodes: List[Dict[str, Any]], key: str) -> float:
    w = sum(float(n.get("weight", 1.0)) for n in nodes) or 1.0
    return round(min(10.0, sum(float(n.get(key, 0.0)) * float(n.get("weight", 1.0)) for n in nodes) / w), 2)


def _project_with_horizon(disciplines: List[Dict[str, Any]], flat_crits: List[Dict[str, Any]], horizon: str) -> Dict[str, Any]:
    sel = select_sprint_criteria_ids(flat_crits, horizon=horizon)
    d_nodes = []
    for d in disciplines:
        dom_nodes = []
        for dm in d.get("domains") or []:
            cat_nodes = []
            for cat in dm.get("categories") or []:
                c_nodes = [{"weight": float(cr.get("weight", 1.0)), "presentScore": cr["presentScore"], "futureScore": compute_realistic_criterion_target(cr["presentScore"], horizon)[0] if cr["id"] in sel else cr["presentScore"]} for cr in cat.get("criteria") or []]
                cat_nodes.append({"weight": float(cat.get("weight", 1.0)), "presentScore": _wavg(c_nodes, "presentScore"), "futureScore": _wavg(c_nodes, "futureScore")})
            dom_nodes.append({"weight": float(dm.get("weight", 1.0)), "presentScore": _wavg(cat_nodes, "presentScore"), "futureScore": _wavg(cat_nodes, "futureScore")})
        d_nodes.append({"weight": float(d.get("weight", 1.0)), "presentScore": _wavg(dom_nodes, "presentScore"), "futureScore": _wavg(dom_nodes, "futureScore")})
    pres = _wavg(d_nodes, "presentScore") if d_nodes else 0.0
    fut = _wavg(d_nodes, "futureScore") if d_nodes else pres
    return {"futureScore": fut, "gain": round(max(0.0, fut - pres), 2), "itemsCount": len(sel)}


def build_hierarchical_scorecard(comp_report: Dict[str, Any], rubric_pack: Dict[str, Any] | None = None, horizon: str = "next-step") -> Dict[str, Any]:
    """Enriches Disciplines -> Domains -> Categories -> Criteria with achievable horizon targets."""
    meta = _index_meta(rubric_pack)
    h_cfg = HORIZON_PRESETS.get(horizon, HORIZON_PRESETS["next-step"])
    raw_discs = comp_report.get("disciplines") or []
    flat_crits: List[Dict[str, Any]] = []
    for d in raw_discs:
        for dm in d.get("domains") or []:
            for cat in dm.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    flat_crits.append({"id": cr["id"], "score": float(cr.get("score", 5.0)), "weight": float(cr.get("weight", 1.0)), "isGatekeeper": bool(cr.get("isGatekeeper")), "gatekeeperPassed": bool(cr.get("gatekeeperPassed", True))})
    sel_ids: Set[str] = select_sprint_criteria_ids(flat_crits, horizon=horizon)

    out_discs: List[Dict[str, Any]] = []
    total_domains, total_criteria, actionable = 0, 0, 0
    for d in raw_discs:
        out_doms: List[Dict[str, Any]] = []
        for dom in d.get("domains") or []:
            total_domains += 1
            out_cats: List[Dict[str, Any]] = []
            for cat in dom.get("categories") or []:
                out_crits: List[Dict[str, Any]] = []
                for cr in cat.get("criteria") or []:
                    total_criteria += 1
                    pres = round(float(cr.get("score", 5.0)), 2)
                    in_sprint = cr["id"] in sel_ids
                    fut, gain = compute_realistic_criterion_target(pres, horizon=horizon) if in_sprint else (pres, 0.0)
                    if pres < 8.5:
                        actionable += 1
                    is_gk, gk_pass = bool(cr.get("isGatekeeper")), bool(cr.get("gatekeeperPassed", True))
                    m = meta.get(cr["id"], {})
                    dets, ns = cr.get("detractors") or [], cr.get("nextSteps") or []
                    out_crits.append({
                        "id": cr["id"], "title": cr["title"], "weight": float(cr.get("weight", 1.0)),
                        "minRequiredScore": float(cr.get("minRequiredScore", 5.0)),
                        "isGatekeeper": is_gk, "gatekeeperPassed": gk_pass, "inActiveSprint": in_sprint,
                        "score": pres, "presentScore": pres, "futureScore": fut, "potentialDelta": gain,
                        "status": _status_for(pres, is_gk, gk_pass),
                        "evidence": str((cr.get("evidence") or [""])[0]),
                        "evidenceItems": [str(e) for e in (cr.get("evidence") or []) if str(e).strip()],
                        "detractors": [d if isinstance(d, dict) else {"issue": str(d)} for d in (dets[:8])],
                        "issue": str(dets[0].get("issue", "")) if dets else "",
                        "recommendedAction": str(ns[0].get("action", "")) if ns else "",
                        "nextSteps": [n if isinstance(n, dict) else {"action": str(n)} for n in (ns[:5])],
                        "industryStandards": m.get("industryStandards", []),
                        "improvementPlaybook": m.get("improvementPlaybook", []),
                        "agentInstructions": m.get("agentInstructions", ""),
                    })
                c_pres, c_fut = _wavg(out_crits, "presentScore"), _wavg(out_crits, "futureScore")
                c_fail = any(c["status"] == "FAIL_GATE" for c in out_crits)
                out_cats.append({
                    "id": cat["id"], "title": cat["title"], "weight": float(cat.get("weight", 1.0)),
                    "criteriaCount": len(out_crits), "score": c_pres, "presentScore": c_pres,
                    "futureScore": c_fut, "potentialDelta": round(max(0.0, c_fut - c_pres), 2),
                    "status": "FAIL_GATE" if c_fail else _status_for(c_pres), "criteria": out_crits,
                })
            dm_pres, dm_fut = _wavg(out_cats, "presentScore"), _wavg(out_cats, "futureScore")
            dm_fail = any(c["status"] == "FAIL_GATE" for c in out_cats)
            out_doms.append({
                "id": dom["id"], "title": dom["title"], "weight": float(dom.get("weight", 1.0)),
                "criteriaCount": sum(c["criteriaCount"] for c in out_cats),
                "score": dm_pres, "presentScore": dm_pres, "futureScore": dm_fut,
                "potentialDelta": round(max(0.0, dm_fut - dm_pres), 2),
                "status": "FAIL_GATE" if dm_fail else _status_for(dm_pres), "categories": out_cats,
            })
        ds_pres, ds_fut = _wavg(out_doms, "presentScore"), _wavg(out_doms, "futureScore")
        ds_fail = any(dm["status"] == "FAIL_GATE" for dm in out_doms)
        out_discs.append({
            "id": d["id"], "title": d["title"], "weight": float(d.get("weight", 1.0)),
            "personaRole": d.get("personaRole", "Discipline Chair"),
            "criteriaCount": sum(dm["criteriaCount"] for dm in out_doms),
            "score": ds_pres, "presentScore": ds_pres, "futureScore": ds_fut,
            "potentialDelta": round(max(0.0, ds_fut - ds_pres), 2),
            "status": "FAIL_GATE" if ds_fail else _status_for(ds_pres), "domains": out_doms,
        })

    tot_pres = float((comp_report.get("summary") or {}).get("finalScore") or _wavg(out_discs, "presentScore"))
    tot_fut = _wavg(out_discs, "futureScore") if out_discs else tot_pres
    h_sums = {h: _project_with_horizon(out_discs, flat_crits, h) for h in ("conservative", "next-step", "quarterly", "aaa-north-star")}
    return {
        "disciplines": out_discs, "projectedFutureScore": tot_fut, "potentialGain": round(max(0.0, tot_fut - tot_pres), 2),
        "horizon": horizon, "horizonLabel": h_cfg["label"], "activeSprintCount": len(sel_ids), "horizonSummaries": h_sums,
        "totalDomains": total_domains, "totalCriteria": total_criteria, "actionableCriteriaCount": actionable,
    }


def _bar(pres: float, fut: float) -> str:
    pw, fw = max(2, min(100, int(pres * 10))), max(2, min(100, int(fut * 10)))
    return f"<div style='position:relative;height:7px;background:#0f172a;border-radius:4px;min-width:90px;margin-top:3px'><div style='position:absolute;left:0;top:0;height:7px;width:{fw}%;background:rgba(16,185,129,.28);border-radius:4px'></div><div style='position:absolute;left:0;top:0;height:7px;width:{pw}%;background:#38bdf8;border-radius:4px'></div></div>"


def render_breakdown_tables_html(disciplines: List[Dict[str, Any]], summary: Dict[str, Any], esc: Any, horizon: str = "next-step", strictness: str = "enterprise-strict", horizon_summaries: Dict[str, Any] | None = None) -> str:
    """Renders clean, jargon-free Discipline & Domain Score -> Target breakdown tables."""
    pres = float(summary.get("finalScore", 0.0))
    fut = float(summary.get("projectedFutureScore") or pres)
    gain = round(max(0.0, fut - pres), 2)
    dom_cnt = sum(len(d.get("domains") or []) for d in disciplines)
    crit_cnt = sum(int(d.get("criteriaCount") or 0) for d in disciplines)
    focus_cnt = sum(1 for d in disciplines for dm in (d.get("domains") or []) for cat in (dm.get("categories") or []) for cr in (cat.get("criteria") or []) if cr.get("inActiveSprint"))

    dom_rows: List[str] = []
    disc_blocks: List[str] = []
    for d in disciplines:
        d_pres = float(d.get("presentScore", d.get("score", 0.0)))
        d_fut = float(d.get("futureScore", d_pres))
        d_gain = round(max(0.0, d_fut - d_pres), 2)
        crit_rows: List[str] = []
        for dm in d.get("domains") or []:
            st = dm.get("status", _status_for(float(dm.get("presentScore", dm.get("score", 0.0)))))
            cls = "ok" if st == "PASS" else "warn" if st == "NEEDS_WORK" else "bad"
            dom_rows.append(
                f"<tr><td><code>{esc(d['id'])}</code></td><td><b>{esc(dm['title'])}</b><br><small class='muted'>{esc(dm['id'])}</small></td>"
                f"<td>{dm.get('weight', 1.0)}x</td><td>{dm.get('criteriaCount', 0)}</td>"
                f"<td><b>{dm.get('presentScore', dm.get('score', 0.0)):.2f}</b>{_bar(float(dm.get('presentScore', 0)), float(dm.get('futureScore', 0)))}</td>"
                f"<td><b>{dm.get('futureScore', 0.0):.2f}</b></td><td><span class='pill ok'>+{dm.get('potentialDelta', 0.0):.2f}</span></td>"
                f"<td><span class='pill {cls}'>{esc(st)}</span></td></tr>"
            )
            for cat in dm.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    cp = float(cr.get("presentScore", cr.get("score", 0.0)))
                    cf = float(cr.get("futureScore", cp))
                    cg = round(max(0.0, cf - cp), 2)
                    cst = cr.get("status", _status_for(cp, bool(cr.get("isGatekeeper")), bool(cr.get("gatekeeperPassed", True))))
                    ccls = "ok" if cst == "PASS" else "warn" if cst == "NEEDS_WORK" else "bad"
                    stds = "".join(f"<span class='pill'>{esc(s)}</span> " for s in (cr.get("industryStandards") or [])[:3])
                    pb = "".join(f"<li>{esc(x)}</li>" for x in (cr.get("improvementPlaybook") or [])[:4])
                    pb_html = f"<details><summary>Playbook</summary><ol>{pb}</ol></details>" if pb else ""
                    act_flag, gk_flag, fail_flag, sp_flag = ("1" if cp < 8.5 else "0"), ("1" if cr.get("isGatekeeper") else "0"), ("1" if cst == "FAIL_GATE" else "0"), ("1" if cr.get("inActiveSprint") else "0")
                    sp_tag = " <span class='pill ok'>FOCUS</span>" if cr.get("inActiveSprint") else ""
                    crit_rows.append(
                        f"<tr class='bd-row' data-actionable='{act_flag}' data-gk='{gk_flag}' data-failed='{fail_flag}' data-sprint='{sp_flag}'>"
                        f"<td><b>{esc(dm['title'])}</b><br><small class='muted'>{esc(cat['title'])}</small></td>"
                        f"<td><code>{esc(cr['id'])}</code>{sp_tag}<br>{esc(cr['title'])}</td><td>{cr.get('weight', 1.0)}x</td><td>{cr.get('minRequiredScore', 5.0)}</td>"
                        f"<td><b>{cp:.2f}</b></td><td><b>{cf:.2f}</b></td><td>+{cg:.2f}</td>"
                        f"<td><span class='pill {ccls}'>{esc(cst)}</span></td>"
                        f"<td><div>{esc(cr.get('recommendedAction') or cr.get('evidence') or '')}</div><div>{stds}</div>{pb_html}</td></tr>"
                    )
        if not crit_rows:
            crit_rows.append("<tr><td colspan='9' class='muted'>Discipline summary loaded; run --feedback-report for criterion rows.</td></tr>")
        disc_blocks.append(
            f"<details class='disc-detail' open><summary><b>{esc(d['title'])}</b> (<code>{esc(d['id'])}</code>) — "
            f"Score <b>{d_pres:.2f}</b> → Target <b>{d_fut:.2f}</b> (<span class='pill ok'>+{d_gain:.2f}</span> · {len(d.get('domains') or [])} domains · {d.get('criteriaCount', 0)} criteria)</summary>"
            f"<table><thead><tr><th>Domain / Category</th><th>Criterion</th><th>Wt</th><th>Min</th><th>Score</th><th>Target</th><th>+Δ</th><th>Status</th><th>Action &amp; Playbook</th></tr></thead><tbody>{''.join(crit_rows)}</tbody></table></details>"
        )

    return (
        f"<div class='kpis'>"
        f"<div class='card'><small>Overall Score</small><b>{pres:.2f} / 10</b></div>"
        f"<div class='card'><small>Next Target</small><b>{fut:.2f} / 10 (+{gain:.2f})</b></div>"
        f"<div class='card'><small>Focus Items</small><b>{focus_cnt} / {crit_cnt} criteria</b></div>"
        f"<div class='card'><small>Rubric Scope</small><b>{len(disciplines)} Disc / {dom_cnt} Dom</b></div></div>"
        f"<div class='no-print' style='display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:10px 0'>"
        f"<input id='bd-q' type='search' aria-label='Filter breakdown table' placeholder='Filter discipline, domain, or criterion...' oninput=\"filterBreakdown()\" style='padding:7px 10px;border-radius:8px;border:1px solid var(--bd);background:var(--bg);color:var(--fg)'/>"
        f"<button onclick=\"filterBreakdown('ALL')\">All</button><button onclick=\"filterBreakdown('SPRINT')\">Focus Items</button>"
        f"<button onclick=\"filterBreakdown('ACTION')\">Needs Work</button>"
        f"<button onclick=\"filterBreakdown('GK')\">Gatekeepers</button><button onclick=\"filterBreakdown('FAIL')\">Failed Gates</button>"
        f"<button onclick=\"toggleDetails(true)\">Expand All</button><button onclick=\"toggleDetails(false)\">Collapse All</button>"
        f"<button onclick=\"printFullReport()\">Print / Save PDF</button>"
        f"<button onclick=\"dlFile('scorecard.csv', document.getElementById('raw-scorecard-csv').value, 'text/csv')\">Export CSV</button>"
        f"<button onclick=\"dlFile('BACKLOG_EXPORT.md', document.getElementById('raw-backlog-md').value, 'text/markdown')\">Export Backlog (.md)</button>"
        f"<button onclick=\"copyTextById('raw-backlog-md', this)\">Copy Backlog MD</button></div>"
        f"<h3>1. Discipline &amp; Domain Rollup</h3>"
        f'<table id="domain-rollup-tbl"><thead><tr><th>Discipline</th><th>Domain</th><th>Weight</th><th>Criteria</th><th>Score</th><th>Target</th><th>+Δ</th><th>Status</th></tr></thead><tbody>{"".join(dom_rows)}</tbody></table>'
        f"<h3>2. Detailed Breakdown by Discipline → Domain → Category → Criterion</h3>{''.join(disc_blocks)}"
    )


def _iter_criteria(dossier: Dict[str, Any]) -> List[Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any], Dict[str, Any]]]:
    rows: List[Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any], Dict[str, Any]]] = []
    for d in (dossier.get("comprehensiveReport") or {}).get("disciplines") or []:
        for dm in d.get("domains") or []:
            for cat in dm.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    rows.append((d, dm, cat, cr))
    return rows


def render_portable_backlog_markdown(dossier: Dict[str, Any]) -> str:
    """Renders clean, focused BACKLOG_EXPORT.md sized automatically by repo-score.config.json."""
    comp = dossier.get("comprehensiveReport") or {}
    csum, cal = comp.get("summary") or {}, dossier.get("calibration") or {}
    horizon = str(cal.get("horizon") or "next-step")
    cap = int(HORIZON_PRESETS.get(horizon, HORIZON_PRESETS["next-step"])["maxItems"])
    all_items = dossier.get("improvementItems") or []
    focus_items = all_items[:cap]
    deferred = max(0, len(all_items) - len(focus_items))
    pres, fut = float(csum.get("finalScore", 0.0)), float(csum.get("projectedFutureScore") or csum.get("finalScore", 0.0))
    dom_lines = [f"| `{d['id']}` | {dm['title']} | {dm.get('presentScore', dm.get('score', 0.0)):.2f} | {dm.get('futureScore', 0.0):.2f} | +{dm.get('potentialDelta', 0.0):.2f} | `{dm.get('status', 'OK')}` |" for d in comp.get("disciplines") or [] for dm in d.get("domains") or []]
    crit_by_id = {cr["id"]: (d, dm, cr) for d, dm, _, cr in _iter_criteria(dossier)}
    blocks: List[str] = []
    for it in focus_items:
        m = _CID_RE.match(str(it.get("title") or ""))
        cid = m.group(1) if m else ""
        ref = crit_by_id.get(cid)
        score_line = f"`{ref[2].get('presentScore', 0.0):.2f} -> {ref[2].get('futureScore', 0.0):.2f}` (`+{ref[2].get('potentialDelta', 0.0):.2f}`)" if ref else "See report"
        stds = ", ".join(it.get("industryStandards") or (ref[2].get("industryStandards") if ref else []) or []) or "Engineering Best Practice"
        steps = "\n".join(f"  {idx}. {st}" for idx, st in enumerate(it.get("improvementPlaybook") or [], 1)) or f"  1. {it.get('recommendedAction', '')}"
        blocks.append(
            f"- [ ] **{it['itemId']} [{it['priority']}]** ({it['area']}) — {it['title']}\n"
            f"  - **Score Impact**: {score_line} · **Standards**: `{stds}`\n"
            f"  - **Issue**: {it.get('issue', '')}\n"
            f"  - **Action Plan**:\n{steps}\n"
            f"  - **Acceptance**: {it.get('recommendedAction', '')}"
        )
    def_note = f"\n\n> *{deferred} additional items omitted from this pass; adjust limits in `repo-score.config.json` if needed.*\n" if deferred else "\n"
    return (
        f"# Governance Backlog — `{dossier.get('repoName', 'repo')}`\n\n"
        f"> **Score:** **{pres:.2f} / 10** → **Target:** **{fut:.2f} / 10** (**+{round(max(0.0, fut - pres), 2):.2f}**) · **Focus Items:** {len(focus_items)}\n"
        f"> **Archetypes:** `{', '.join(dossier.get('detectedArchetypes') or [])}`\n\n"
        f"## Discipline & Domain Scorecard\n\n"
        f"| Discipline | Domain | Score | Target | +Δ | Status |\n|:--- |:--- |:---: |:---: |:---: |:--- |\n"
        + ("\n".join(dom_lines) or "| *(no domains)* | — | — | — | — | — |")
        + "\n\n## Priority Backlog Items\n\n" + ("\n\n".join(blocks) or "- [ ] No backlog items generated.") + def_note
    )


def render_portable_backlog_json(dossier: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Returns structured JSON sprint backlog items capped by active planningHorizon."""
    horizon = str((dossier.get("calibration") or {}).get("horizon") or "next-step")
    cap = int(HORIZON_PRESETS.get(horizon, HORIZON_PRESETS["next-step"])["maxItems"])
    crit_by_id = {cr["id"]: (d, dm, cr) for d, dm, _, cr in _iter_criteria(dossier)}
    out: List[Dict[str, Any]] = []
    for it in (dossier.get("improvementItems") or [])[:cap]:
        m = _CID_RE.match(str(it.get("title") or ""))
        cid = m.group(1) if m else ""
        ref = crit_by_id.get(cid)
        out.append({
            "id": it["itemId"], "priority": it["priority"], "repoName": dossier.get("repoName"),
            "area": it["area"], "disciplineId": ref[0]["id"] if ref else it["area"],
            "domainId": ref[1]["id"] if ref else "", "criterionId": cid, "title": it["title"],
            "presentScore": ref[2]["presentScore"] if ref else None, "futureScore": ref[2]["futureScore"] if ref else None,
            "potentialDelta": ref[2]["potentialDelta"] if ref else None,
            "labels": ["repo-scoring", it["priority"], it["area"]],
            "industryStandards": it.get("industryStandards") or [],
            "playbookSteps": it.get("improvementPlaybook") or [],
            "recommendedAction": it.get("recommendedAction", ""),
        })
    return out


def render_scorecard_csv(dossier: Dict[str, Any]) -> str:
    """Exports full Discipline -> Domain -> Category -> Criterion scorecard with Present/Future/+Delta to CSV."""
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["DisciplineID", "Discipline", "DomainID", "Domain", "CategoryID", "Category", "CriterionID", "Criterion", "Weight", "MinRequired", "IsGatekeeper", "GatekeeperPassed", "PresentScore", "FutureScore", "PotentialDelta", "Status", "RecommendedAction", "IndustryStandards"])
    for d, dm, cat, cr in _iter_criteria(dossier):
        w.writerow([d["id"], d["title"], dm["id"], dm["title"], cat["id"], cat["title"], cr["id"], cr["title"], cr.get("weight", 1.0), cr.get("minRequiredScore", 5.0), cr.get("isGatekeeper", False), cr.get("gatekeeperPassed", True), cr.get("presentScore", cr.get("score", 0.0)), cr.get("futureScore", cr.get("score", 0.0)), cr.get("potentialDelta", 0.0), cr.get("status", ""), cr.get("recommendedAction", ""), "; ".join(cr.get("industryStandards") or [])])
    return buf.getvalue()
