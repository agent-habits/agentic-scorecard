"""Coding-Agent Action Brief & Multi-Format Repository / Scan Report Exporter.

Generates self-contained Markdown and JSON briefs ready to feed directly into any coding
agent, listing prioritized actions (by Level-2 Specific Fix Action), reasoning/why,
observed evidence, affected files/criteria, playbook steps, verification commands, and
explicit links to Agent Habits & Agentic Scorecard for framework context.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .finding_aggregator import aggregate_findings_into_collectors
from .finding_state import load_finding_states
from .findings import normalize_repo_findings
from .findings_query import matches_filters
from .report_formats import SUPPORTED_EXPORT_FORMATS, render_criterion_scorecard_csv, render_pure_scores_csv, render_yaml_document
from .rubric_breakdown import render_portable_backlog_json, render_portable_backlog_markdown

AGENT_HABITS_URL = "https://agent-habits.github.io"
AGENT_HABITS_GUIDE_URL = "https://agent-habits.github.io/habits/"
AGENTIC_SCORECARD_SITE_URL = "https://agent-habits.github.io/agentic-scorecard/"
AGENTIC_SCORECARD_REPO_URL = "https://github.com/agent-habits/agentic-scorecard"

CONTEXT_LINKS = {
    "agentHabits": AGENT_HABITS_URL,
    "sevenHabits": AGENT_HABITS_GUIDE_URL,
    "agenticScorecardSite": AGENTIC_SCORECARD_SITE_URL,
    "agenticScorecardRepo": AGENTIC_SCORECARD_REPO_URL,
}

AGENT_OPERATING_GUIDANCE = [
    "Branch-first workflow: create a dedicated branch (`feat/<slug>` or `fix/<slug>`) before editing; never push directly to `main`.",
    "Atomic scoping for blind replay: keep each commit focused on one intent (`<= 12` non-generated files) with a clear Conventional Commit subject, blast radius, and rollback note.",
    "Fix failing gatekeepers and high-ROI quick wins first before lower-leverage polish items.",
    "Avoid collateral regressions: preserve single-responsibility file bounds (`<= 320` core / `<= 350` general lines), zero unnecessary dependencies, and secret hygiene.",
    "Re-verify after every logical change with the exact verification commands below and confirm the score does not regress.",
]


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _index_criteria(dossier: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    idx: Dict[str, Dict[str, Any]] = {}
    for d in (dossier.get("comprehensiveReport") or {}).get("disciplines") or []:
        for dm in d.get("domains") or []:
            for cat in dm.get("categories") or []:
                for cr in cat.get("criteria") or []:
                    cid = str(cr.get("id") or "")
                    if cid:
                        idx[cid] = cr
    return idx


def _priority_band(col: Dict[str, Any], has_gk: bool) -> str:
    if has_gk or col.get("maxSeverity") == "critical":
        return "P0"
    if col.get("valueBand") == "quick_win" or col.get("maxSeverity") == "high":
        return "P1"
    return "P2"


def _comp_scope_meta(dossier: Dict[str, Any], component_id: Optional[str]) -> Optional[Dict[str, Any]]:
    cid = str(component_id or "").strip()
    if not cid:
        return None
    rec = next((c for c in ((dossier.get("componentAudit") or {}).get("components") or []) if c.get("id") == cid or c.get("path") == cid), {})
    return {"id": str(rec.get("id") or cid), "path": str(rec.get("path") or cid), "maturity": str(rec.get("maturity") or "unclassified"), "score": rec.get("effectiveScore", rec.get("score")), "ancestors": list(rec.get("ancestors") or [])}


def build_coding_agent_brief_data(
    dossier: Dict[str, Any], *, repo_root: Optional[Path] = None,
    run_context: Optional[Dict[str, Any]] = None, hide_trivial: bool = True, max_actions: int = 15,
    component_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Builds structured coding-agent action brief payload from a repository dossier."""
    repo_name = str(dossier.get("repoName") or (repo_root.name if repo_root else "repo"))
    target_path = str(dossier.get("targetRepo") or (str(repo_root).replace("\\", "/") if repo_root else "."))
    comp = dossier.get("comprehensiveReport") or {}
    csum = comp.get("summary") or {}
    failed_gks = list(csum.get("failedGatekeepers") or [])
    failed_gk_ids = {str(g).split(" (", 1)[0].strip() for g in failed_gks}
    crit_idx = _index_criteria(dossier)
    c_scope = _comp_scope_meta(dossier, component_id)

    state_map = load_finding_states(repo_root) if (repo_root and repo_root.is_dir()) else None
    all_f = normalize_repo_findings(repo_name, dossier, state_map=state_map, repo_root=repo_root, include_resolved=False, persist_lifecycle=False)
    if c_scope:
        all_f = [f for f in all_f if matches_filters(f, components=[c_scope["id"]], include_descendants=True)]
    open_f = [f for f in all_f if f.get("status") == "open"]
    cap = max(1, min(50, int(max_actions)))
    col_res = aggregate_findings_into_collectors(all_f, mode="by_action", scope="repo", repo=repo_name, hide_trivial=hide_trivial, sort="roi", page_size=cap)

    prioritized: List[Dict[str, Any]] = []
    for rank, col in enumerate(col_res["items"], 1):
        cids = list(col.get("criteriaIds") or [])
        has_gk = any(cid in failed_gk_ids for cid in cids)
        why_parts: List[str] = []
        if col.get("actionSummary"):
            why_parts.append(str(col["actionSummary"]))
        if col.get("leverageNote"):
            why_parts.append(str(col["leverageNote"]))
        detractors: List[str] = []
        evidence: List[str] = []
        steps: List[str] = []
        standards: List[str] = []
        agent_notes: List[str] = []
        for cid in cids[:4]:
            cr = crit_idx.get(cid)
            if not cr:
                continue
            for det in (cr.get("detractors") or [])[:2]:
                txt = str(det.get("issue") if isinstance(det, dict) else det).strip()
                if txt and txt not in detractors:
                    detractors.append(txt)
            for ev in (cr.get("evidenceItems") or cr.get("evidence") or [])[:2]:
                txt = str(ev).strip()
                if txt and txt not in evidence:
                    evidence.append(txt)
            for ns in (cr.get("nextSteps") or [])[:2]:
                txt = str(ns.get("action") if isinstance(ns, dict) else ns).strip()
                if txt and txt not in steps:
                    steps.append(txt)
            for st in (cr.get("improvementPlaybook") or [])[:3]:
                txt = str(st).strip()
                if txt and txt not in steps:
                    steps.append(txt)
            for std in (cr.get("industryStandards") or [])[:3]:
                txt = str(std).strip()
                if txt and txt not in standards:
                    standards.append(txt)
            inst = str(cr.get("agentInstructions") or "").strip()
            if inst and inst not in agent_notes:
                agent_notes.append(inst)
        if not steps:
            for m in (col.get("members") or [])[:4]:
                rem = str(m.get("whatToDo") or m.get("remediation") or "").strip()
                if rem and rem not in steps:
                    steps.append(rem)
        if detractors:
            why_parts.append("Observed gap: " + "; ".join(detractors[:2]))
        targets = sorted({str(m.get("file") or m.get("path") or m.get("component") or "") for m in (col.get("members") or []) if (m.get("file") or m.get("path") or m.get("component")) and m.get("component") != "(repo-wide)"})[:10]
        if not evidence:
            evidence = [str(m.get("whatWeFound") or m.get("title") or "") for m in (col.get("members") or [])[:3] if (m.get("whatWeFound") or m.get("title"))]
        prioritized.append({
            "rank": rank, "actionArea": str(col.get("actionGroupTitle") or ""), "actionSubId": str(col.get("actionSubId") or col.get("key") or ""),
            "actionTitle": str(col.get("title") or ""), "priorityBand": _priority_band(col, has_gk),
            "effortLabel": str(col.get("effortLabel") or "Moderate fix"), "valueLabel": str(col.get("valueLabel") or "Medium value"),
            "compoundRoiScore": float(col.get("compoundRoiScore") or 0.0), "combinedEstimatedGain": float(col.get("combinedEstimatedGain") or 0.0),
            "memberCount": int(col.get("memberCount") or 0), "criteriaIds": cids, "hasGatekeeperGap": has_gk,
            "whyItMatters": " ".join(why_parts), "evidence": evidence[:5], "affectedTargets": targets,
            "steps": steps[:6], "standards": standards[:5], "agentInstructions": agent_notes[:2],
            "verification": "Re-run `python scorecard.py --target . --profile comprehensive --check --min-score 6.5` and confirm score improves with 0 new detractors.",
        })

    disc_rows = [
        {"id": str(d.get("id") or ""), "title": str(d.get("title") or d.get("id") or ""), "score": round(float(d.get("presentScore", d.get("score", 0.0))), 2), "futureScore": round(float(d.get("futureScore", d.get("score", 0.0))), 2), "delta": round(float(d.get("potentialDelta", 0.0)), 2), "status": str(d.get("status") or "")}
        for d in (comp.get("disciplines") or [])
    ]
    lint_v = ((dossier.get("structuralLint") or {}).get("violations") or {})
    line_v = [{"file": str(v.get("file") or ""), "lines": v.get("lines"), "limit": v.get("limit"), "kind": "oversized_file"} for v in (lint_v.get("lineViolations") or [])[:10]]
    comp_a = [{"file": str(a.get("path") or a.get("component") or ""), "detail": str(a.get("issue") or a.get("detail") or a.get("type") or ""), "kind": "component_anomaly"} for a in ((dossier.get("componentAudit") or {}).get("anomalies") or [])[:10]]
    ai_highlights = [
        {"group": str(b.get("group") or b.get("batchId") or ""), "score": b.get("calibratedBatchScore"), "verdict": str((b.get("adversarialProsecutor") or {}).get("verdict") or ""), "proposedChange": str((b.get("primaryChair") or {}).get("proposedChange") or ""), "note": str((b.get("adversarialProsecutor") or {}).get("adversarialNote") or "")[:240]}
        for b in ((dossier.get("liveLlmEvaluation") or {}).get("batchReviews") or [])[:8]
        if (b.get("primaryChair") or {}).get("proposedChange")
    ]
    comp_flag = f" --component {c_scope['id']}" if c_scope else ""
    return {
        "schemaVersion": "1.0", "reportType": "coding-agent-action-brief", "repoName": repo_name, "targetRepo": target_path,
        "componentScope": c_scope, "generatedAt": _utc_now(), "archetypes": list(dossier.get("detectedArchetypes") or ["software-engineering"]),
        "runContext": run_context, "contextLinks": dict(CONTEXT_LINKS),
        "posture": {
            "score": round(float(csum.get("finalScore") or 0.0), 2), "projectedFutureScore": round(float(csum.get("projectedFutureScore") or csum.get("finalScore") or 0.0), 2),
            "potentialGain": round(float(csum.get("potentialGain") or 0.0), 2), "tier": str(csum.get("tier") or "—"),
            "failedGatekeepers": failed_gks, "openFindingsCount": len(open_f),
            "hiddenTrivialCount": int((col_res.get("summary") or {}).get("hiddenTrivialCount") or 0), "disciplines": disc_rows,
        },
        "agentOperatingGuidance": list(AGENT_OPERATING_GUIDANCE), "prioritizedActions": prioritized,
        "structuralViolations": line_v + comp_a, "aiDebateHighlights": ai_highlights,
        "verificationCommands": [
            "python scorecard.py --target . --profile comprehensive --check --min-score 6.5",
            "python scorecard.py --target . --lint-structure --check",
            *([f"python scorecard.py --target . --score-components{comp_flag}"] if c_scope else []),
            f"python scorecard.py --target . --export-agent-report AGENT_BRIEF.md{comp_flag}",
            f"python scorecard.py --target . --export-agent-report AGENT_BRIEF.yaml --agent-report-format yaml{comp_flag}",
            "python scorecard.py --target . --profile comprehensive --format scores-csv -o scores.csv",
        ],
    }


def render_coding_agent_brief_markdown(
    dossier: Dict[str, Any], *, repo_root: Optional[Path] = None,
    run_context: Optional[Dict[str, Any]] = None, hide_trivial: bool = True, max_actions: int = 15,
    component_id: Optional[str] = None,
) -> str:
    """Renders a self-contained Markdown brief ready to feed directly into a coding agent."""
    b = build_coding_agent_brief_data(dossier, repo_root=repo_root, run_context=run_context, hide_trivial=hide_trivial, max_actions=max_actions, component_id=component_id)
    p, lk, rc, cs = b["posture"], b["contextLinks"], b.get("runContext"), b.get("componentScope")
    comp_line = f"\n> **Component Scope:** `{cs['id']}` (`{cs['path']}`) · Maturity `{cs['maturity']}`" + (f" · Ancestors `{ ' / '.join(cs['ancestors']) }`" if cs["ancestors"] else "") if cs else ""
    run_line = f"\n> **Scan Run:** `{rc.get('runId')}` · Mode `{rc.get('mode')}` · Branch `{rc.get('branch') or '—'}` · Δ `{rc.get('scoreDelta')}`" if rc else ""
    disc_tbl = "\n".join(f"| `{d['id']}` | {d['title']} | **{d['score']:.2f}** | {d['futureScore']:.2f} | `+{d['delta']:.2f}` | `{d['status']}` |" for d in p["disciplines"]) or "| *(none)* | — | — | — | — | — |"
    gk_md = "\n".join(f"- {g}" for g in p["failedGatekeepers"]) or "- None (all gatekeepers currently passing)"
    guide_md = "\n".join(f"{i}. {g}" for i, g in enumerate(b["agentOperatingGuidance"], 1))

    act_blocks: List[str] = []
    for a in b["prioritizedActions"]:
        gk_tag = " · **GATEKEEPER**" if a["hasGatekeeperGap"] else ""
        ev_md = "\n".join(f"  - {e}" for e in a["evidence"]) or "  - *(See criterion details in scorecard)*"
        tgt_md = ", ".join(f"`{t}`" for t in a["affectedTargets"]) if a["affectedTargets"] else "`(repo-wide)`"
        crit_md = ", ".join(f"`{c}`" for c in a["criteriaIds"][:6]) or "—"
        st_md = "\n".join(f"  {i}. {s}" for i, s in enumerate(a["steps"], 1)) or "  1. Address the observed gap and re-verify."
        std_line = f"\n- **Standards:** {', '.join(f'`{s}`' for s in a['standards'])}" if a["standards"] else ""
        note_line = f"\n- **Agent Guidance:** {' '.join(a['agentInstructions'])}" if a["agentInstructions"] else ""
        act_blocks.append(
            f"### {a['rank']}. [{a['priorityBand']}] {a['actionTitle']}{gk_tag}\n"
            f"- **Fix Area:** {a['actionArea']} (`{a['actionSubId']}`) · **Value:** {a['valueLabel']} · **Effort:** {a['effortLabel']} · **ROI:** `{a['compoundRoiScore']:.1f}×` · **Est. Gain:** `+{a['combinedEstimatedGain']:.2f}` ({a['memberCount']} findings)\n"
            f"- **Criteria:** {crit_md}\n- **Affected Files / Components:** {tgt_md}\n"
            f"- **Why / Reasoning:** {a['whyItMatters']}{std_line}{note_line}\n"
            f"- **Observed Evidence:**\n{ev_md}\n"
            f"- **Steps to Execute:**\n{st_md}\n"
            f"- **Acceptance / Verification:** {a['verification']}"
        )
    struct_sec = ""
    if b["structuralViolations"]:
        srows = "\n".join(f"| `{v['kind']}` | `{v['file']}` | {v.get('detail') or (str(v.get('lines')) + ' lines > ' + str(v.get('limit')))} |" for v in b["structuralViolations"])
        struct_sec = f"\n\n## Structural & Component Hygiene\n\n| Type | Path | Detail |\n|:--- |:--- |:--- |\n{srows}"
    ai_sec = ""
    if b["aiDebateHighlights"]:
        ablocks = "\n".join(f"- **`{h['group']}`** (score `{h['score']}`, verdict `{h['verdict']}`): {h['proposedChange']}" + (f" *(Challenger: {h['note']})*" if h["note"] else "") for h in b["aiDebateHighlights"])
        ai_sec = f"\n\n## AI Review Debate Highlights\n\n{ablocks}"
    vcmds = "\n".join(b["verificationCommands"])
    return (
        f"# Coding-Agent Action Brief — `{b['repoName']}`\n\n"
        f"> **Target:** `{b['targetRepo']}` · **Generated:** `{b['generatedAt']}` · **Archetypes:** `{', '.join(b['archetypes'])}`{comp_line}\n"
        f"> **Posture Score:** **{p['score']:.2f} / 10.00 ({p['tier']}-Tier)** → **Target:** **{p['projectedFutureScore']:.2f}** (`+{p['potentialGain']:.2f}`) · **Open Findings:** `{p['openFindingsCount']}` ({p['hiddenTrivialCount']} trivial omitted){run_line}\n\n"
        f"## Framework Context (Read First)\n\n"
        f"- **Agent Habits Home:** {lk['agentHabits']}\n"
        f"- **The 7 Agent Habits Guide:** {lk['sevenHabits']}\n"
        f"- **Agentic Scorecard Site:** {lk['agenticScorecardSite']}\n"
        f"- **Agentic Scorecard Source & Rubrics:** {lk['agenticScorecardRepo']}\n\n"
        f"## How to Use This Brief (Coding Agent Guardrails)\n\n{guide_md}\n\n"
        f"## Discipline Scorecard & Gatekeepers\n\n"
        f"| Discipline ID | Title | Score | Target | +Δ | Status |\n|:--- |:--- |:---: |:---: |:---: |:--- |\n{disc_tbl}\n\n"
        f"**Failing Gatekeepers:**\n{gk_md}\n\n"
        f"## Prioritized Action Plan ({len(act_blocks)} Specific Fix Actions)\n\n"
        + ("\n\n".join(act_blocks) or "No high-value open actions remain. Run verification commands to confirm posture.")
        + struct_sec + ai_sec
        + f"\n\n## Verification Commands\n\n```bash\n{vcmds}\n```\n"
    )


def export_repo_report(
    dossier: Dict[str, Any], *, fmt: str = "agent-md", repo_root: Optional[Path] = None,
    run_context: Optional[Dict[str, Any]] = None, hide_trivial: bool = True, max_actions: int = 15,
    component_id: Optional[str] = None, feedback_md_renderer: Any = None, html_renderer: Any = None,
) -> Dict[str, Any]:
    """Exports a repository or scan-run report in any supported format (`agent-md` default)."""
    norm_fmt = str(fmt or "agent-md").strip().lower()
    if norm_fmt not in SUPPORTED_EXPORT_FORMATS:
        raise ValueError(f"Unsupported export format '{fmt}'. Choose from: {', '.join(SUPPORTED_EXPORT_FORMATS)}")
    slug = str(dossier.get("repoName") or (repo_root.name if repo_root else "repo"))
    safe_comp = str(component_id).strip().replace("/", "-").replace(":", "-") if component_id else ""
    suffix = (f"-{safe_comp}" if safe_comp else "") + (f"-{run_context['runId']}" if (run_context and run_context.get("runId")) else "")
    brief = build_coding_agent_brief_data(dossier, repo_root=repo_root, run_context=run_context, hide_trivial=hide_trivial, max_actions=max_actions, component_id=component_id)
    if norm_fmt == "agent-md":
        content = render_coding_agent_brief_markdown(dossier, repo_root=repo_root, run_context=run_context, hide_trivial=hide_trivial, max_actions=max_actions, component_id=component_id)
        fname, mime = f"{slug}{suffix}-agent-brief.md", "text/markdown; charset=utf-8"
    elif norm_fmt == "agent-json":
        content, fname, mime = json.dumps(brief, indent=2) + "\n", f"{slug}{suffix}-agent-brief.json", "application/json; charset=utf-8"
    elif norm_fmt == "agent-yaml":
        content, fname, mime = render_yaml_document(brief, header=f"Agentic Scorecard Coding-Agent Action Brief — {slug}"), f"{slug}{suffix}-agent-brief.yaml", "application/yaml; charset=utf-8"
    elif norm_fmt == "backlog-md":
        content, fname, mime = render_portable_backlog_markdown(dossier), f"{slug}-backlog-export.md", "text/markdown; charset=utf-8"
    elif norm_fmt == "backlog-json":
        content, fname, mime = json.dumps(render_portable_backlog_json(dossier), indent=2) + "\n", f"{slug}-backlog-export.json", "application/json; charset=utf-8"
    elif norm_fmt == "backlog-yaml":
        content, fname, mime = render_yaml_document({"repoName": slug, "items": render_portable_backlog_json(dossier)}, header=f"Agentic Scorecard Portable Backlog — {slug}"), f"{slug}-backlog-export.yaml", "application/yaml; charset=utf-8"
    elif norm_fmt == "scores-csv":
        content, fname, mime = render_pure_scores_csv(dossier, repo_name=slug), f"{slug}{suffix}-scores.csv", "text/csv; charset=utf-8"
    elif norm_fmt == "csv":
        content, fname, mime = render_criterion_scorecard_csv(dossier), f"{slug}{suffix}-scorecard.csv", "text/csv; charset=utf-8"
    elif norm_fmt == "json":
        content, fname, mime = json.dumps(dossier, indent=2) + "\n", f"{slug}-feedback-report.json", "application/json; charset=utf-8"
    elif norm_fmt == "yaml":
        content, fname, mime = render_yaml_document(dossier, header=f"Agentic Scorecard Feedback Dossier — {slug}"), f"{slug}-feedback-report.yaml", "application/yaml; charset=utf-8"
    elif norm_fmt == "feedback-md":
        if feedback_md_renderer is None:
            raise ValueError("feedback_md_renderer is required for format 'feedback-md'.")
        content, fname, mime = feedback_md_renderer(dossier), f"{slug}-feedback-report.md", "text/markdown; charset=utf-8"
    else:
        if feedback_md_renderer is None or html_renderer is None:
            raise ValueError("feedback_md_renderer and html_renderer are required for format 'html'.")
        content, fname, mime = html_renderer(dossier, markdown_text=feedback_md_renderer(dossier)), f"{slug}-feedback-report.html", "text/html; charset=utf-8"
    return {
        "repoName": slug, "format": norm_fmt, "filename": fname, "mimeType": mime, "content": content,
        "meta": {"score": brief["posture"]["score"], "tier": brief["posture"]["tier"], "actionCount": len(brief["prioritizedActions"]), "findingCount": brief["posture"]["openFindingsCount"], "contextUrls": brief["contextLinks"]},
    }


__all__ = [
    "AGENT_HABITS_GUIDE_URL", "AGENT_HABITS_URL", "AGENTIC_SCORECARD_REPO_URL", "AGENTIC_SCORECARD_SITE_URL",
    "CONTEXT_LINKS", "SUPPORTED_EXPORT_FORMATS", "build_coding_agent_brief_data", "export_repo_report", "render_coding_agent_brief_markdown",
]
