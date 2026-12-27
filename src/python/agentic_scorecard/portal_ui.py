"""
Command Center Interactive Multi-Repo Governance Portal Renderer.

Purpose:
  Renders the standalone zero-CDN 8-view Obsidian/Light Governance Portal HTML,
  inlining CSS/JS from `src/portal/assets/` and the brand SVG from `docs/assets/brand/`.

Architecture:
  - Fails loudly with `FileNotFoundError` if any required portal asset is missing or
    empty (never masks broken styling behind a minimal fallback stylesheet).
  - Embeds sanitized JSON telemetry in `<script id="portal-data">` and self-audits
    both baseline UX (`8` checks) and Command Center UX (`12` checks) before returning.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any, Dict, List

from .portal_views import build_matrix_anomalies_and_habits_views, build_overview_and_repos_views
from .ui_auditor import audit_command_center_surface, audit_ui_surface_quality
from .workbench_views import render_integrations_hub_view, render_rubric_studio_view

_ROOT = Path(__file__).resolve().parents[3]


def _portal_version() -> str:
    from . import __version__

    return __version__


def _esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""), quote=True)


def _read_portal_asset(filename: str) -> str:
    p = _ROOT / "src" / "portal" / "assets" / filename
    if not p.is_file():
        raise FileNotFoundError(
            f"Missing required portal asset: {p}. Run from the repository root or reinstall the package."
        )
    content = p.read_text(encoding="utf-8")
    if not content.strip():
        raise FileNotFoundError(f"Required portal asset is empty: {p}.")
    return content


def _read_brand_mark() -> str:
    p = _ROOT / "docs" / "assets" / "brand" / "agentic-scorecard-mark.svg"
    if p.is_file():
        return p.read_text(encoding="utf-8")
    return '<svg viewBox="0 0 64 64" width="32" height="32" role="img" aria-label="Agentic Scorecard Emblem"><polygon points="32,4 56,18 56,46 32,60 8,46 8,18" fill="#0f1318" stroke="#2dd4bf" stroke-width="3"/></svg>'


def _build_portal_payload(dossiers: List[Dict[str, Any]]) -> str:
    """Builds compact, jargon-free client JSON payload for Inspector Drawer & Command Palette."""
    items = []
    for d in dossiers:
        cs = d["comprehensiveReport"]["summary"]
        ca = d.get("componentAudit") or {}
        st = float(cs["finalScore"])
        fut = float(cs.get("projectedFutureScore") or st)
        items.append({
            "repoName": d["repoName"],
            "staticScore": st,
            "targetScore": fut,
            "potentialGain": round(max(0.0, fut - st), 2),
            "tier": cs.get("tier", "C"),
            "gateAction": cs.get("gateAction", "EVALUATED"),
            "gatekeepersPassed": bool(cs.get("gatekeepersPassed")),
            "failedGatekeepers": list(cs.get("failedGatekeepers") or [])[:6],
            "rubricFingerprint": (d.get("versionMetadata") or {}).get("rubricFingerprint", ""),
            "historyScores": [float(h.get("hybridScore") if h.get("hybridScore") is not None else h.get("staticScore") or 0.0) for h in (d.get("historyRuns") or [])],
            "components": [{"id": c["id"], "maturity": c["maturity"], "score": c["score"]} for c in (ca.get("components") or [])[:12]],
            "topImprovements": [{"itemId": it.get("itemId"), "priority": it.get("priority"), "title": it.get("title")} for it in (d.get("improvementItems") or [])[:5]],
        })
    return json.dumps({"repos": items}, separators=(",", ":")).replace("</", "<\\/")


def render_portfolio_portal_html(entries: List[Dict[str, Any]], site_audit: Dict[str, Any] | None = None) -> str:
    """Renders standalone zero-CDN Command Center Governance Portal with embedded self-audit."""
    dossiers = [e["dossier"] for e in entries]
    n = max(1, len(dossiers))
    avg_static = sum(d["comprehensiveReport"]["summary"]["finalScore"] for d in dossiers) / n
    hybs = [float((d.get("liveLlmEvaluation") or {}).get("scores", {}).get("hybridCompositeScore") or d["comprehensiveReport"]["summary"]["finalScore"]) for d in dossiers]
    avg_hyb = sum(hybs) / n
    tot_lines = sum((d.get("fullContentScan") or {}).get("totalLinesScanned", 0) for d in dossiers)
    tot_files = sum((d.get("fullContentScan") or {}).get("totalFiles", 0) for d in dossiers)
    failing_gk = sum(len(d["comprehensiveReport"]["summary"].get("failedGatekeepers") or []) for d in dossiers)
    tot_comps = sum(int((d.get("componentAudit") or {}).get("componentCount") or 0) for d in dossiers)
    tot_anoms = sum(int((d.get("componentAudit") or {}).get("anomalyCount") or 0) for d in dossiers)
    ci_rates = [float((d.get("liveOperationalEvidence") or {}).get("ciActions", {}).get("passRatePct")) for d in dossiers if (d.get("liveOperationalEvidence") or {}).get("ciActions", {}).get("passRatePct") is not None]
    avg_ci = f"{round(sum(ci_rates) / len(ci_rates), 1)}%" if ci_rates else "N/A"

    portal_comp = None
    for d in dossiers:
        for c in (d.get("componentAudit") or {}).get("components") or []:
            if c.get("id") == "src/portal":
                portal_comp = c
                break

    stats = {
        "avgStatic": avg_static, "avgHybrid": avg_hyb, "totalLines": tot_lines, "totalFiles": tot_files,
        "failingGk": failing_gk, "totalComponents": tot_comps, "totalAnomalies": tot_anoms, "avgCi": avg_ci,
    }
    overview_html, repos_html = build_overview_and_repos_views(dossiers, stats)
    rest_views_html = (
        build_matrix_anomalies_and_habits_views(dossiers, "__CMD_CHECKS__", site_audit, portal_comp)
        + render_rubric_studio_view(dossiers)
        + render_integrations_hub_view(dossiers)
    )
    css_txt = _read_portal_asset("command-center.css")
    wb_js = _read_portal_asset("command-center-workbench.js")
    js_txt = (_read_portal_asset("command-center.js") + "\n" + wb_js).replace("</script>", "<\\/script>")
    brand_svg = _read_brand_mark()
    payload_json = _build_portal_payload(dossiers)
    p_ver = _portal_version()

    page = f"""<!DOCTYPE html><html lang="en" data-theme="dark" data-portal-version="{_esc(p_ver)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Agentic Scorecard Command Center — Agent Habits Governance Workspace Portal</title><link rel="icon" type="image/svg+xml" href="/favicon.ico"/><style>{css_txt}</style></head><body>
<div class="shell">
  <aside class="rail" aria-label="Command Center sidebar navigation">
    <div class="brand"><div class="brand-mark">{brand_svg}</div><div class="brand-meta"><b>Agentic Scorecard</b><span>Rubric Command Center</span></div></div>
    <div class="nav-sec">Console Views</div>
    <nav class="rail-nav" role="navigation" aria-label="Console view switcher">
      <button class="rail-btn active" data-view="overview" onclick="showView('overview', this)"><span>Posture Overview</span><span class="rail-cnt">{len(dossiers)}</span></button>
      <button class="rail-btn" data-view="repos" onclick="showView('repos', this)"><span>Repositories</span><span class="rail-cnt">{len(dossiers)}</span></button>
      <button class="rail-btn" data-view="matrix" onclick="showView('matrix', this)"><span>Discipline Matrix</span></button>
      <button class="rail-btn" data-view="rubrics" onclick="showView('rubrics', this)"><span>Rubrics &amp; Config</span></button>
      <button class="rail-btn" data-view="anomalies" onclick="showView('anomalies', this)"><span>Components &amp; Anomalies</span><span class="rail-cnt">{tot_anoms}</span></button>
      <button class="rail-btn" data-view="habits" onclick="showView('habits', this)"><span>Agent Habits &amp; Ops</span></button>
      <button class="rail-btn" data-view="integrations" onclick="showView('integrations', this)"><span>CI &amp; Integrations</span></button>
      <button class="rail-btn" data-view="portal-meta" onclick="showView('portal-meta', this)"><span>Portal Sub-Project</span><span class="rail-cnt">UX</span></button>
    </nav>
    <div class="rail-foot">
      <div><span class="eco-badge">Agent Habits Ecosystem</span></div>
      <div>Storage: <code>.repo-scoring/</code></div>
      <div>Avg Posture: <b class="num">{avg_static:.2f} / 10</b></div>
      <a class="btn xs ghost" href="/site/index.html" style="margin-top:4px">Open Static Docs Site →</a>
    </div>
  </aside>
  <div class="main-col">
    <header class="cmdbar" role="banner">
      <div class="crumb"><span class="dot" aria-hidden="true"></span><span id="cmd-crumb">Agentic Scorecard / Posture Overview</span></div>
      <div class="cmd-actions">
        <button class="kbd-btn" onclick="openPalette()" aria-label="Open Command Palette">Search / Run Action <kbd>Ctrl+K</kbd></button>
        <button class="btn xs ghost" onclick="downloadOfflineZip()" aria-label="Download Air-Gapped Offline ZIP">Offline ZIP</button>
        <button class="btn xs ghost" onclick="toggleTheme()" aria-label="Toggle dark and light theme">◐ Theme</button>
        <button class="btn xs" onclick="window.print()">Print / PDF</button>
      </div>
    </header>
    <main class="viewport" role="main">{overview_html}{repos_html}{rest_views_html}</main>
  </div>
</div>
<div id="drawer-backdrop" class="drawer-backdrop" onclick="closeInspector()"></div>
<aside id="inspector-drawer" class="drawer" role="dialog" aria-modal="true" aria-labelledby="drawer-title">
  <div class="drawer-hdr"><h3 id="drawer-title" style="margin:0">Repository Inspector</h3><button class="btn xs ghost" onclick="closeInspector()" aria-label="Close inspector">✕ Esc</button></div>
  <div id="drawer-body" class="drawer-body"></div>
</aside>
<div id="pal-backdrop" class="pal-backdrop" onclick="closePalette()"></div>
<div id="cmd-palette" class="pal-modal" role="dialog" aria-modal="true" aria-label="Command Palette">
  <input id="pal-input" type="search" aria-label="Type a repository, view, or command" placeholder="Type repo, view, PR gate, re-scan, theme..."/>
  <div id="pal-list" class="pal-list"></div>
</div>
<div id="toast-stack" class="toasts" aria-live="polite"></div>
<script id="portal-data" type="application/json">{payload_json}</script>
<script>{js_txt}</script></body></html>"""

    p_audit = audit_ui_surface_quality(page, "local-portal-ui")
    c_audit = audit_command_center_surface(page, "command-center-portal")
    p_checks = "".join(f"<li>{'✅' if c['passed'] else '⚠️'} {_esc(c['label'])}</li>" for c in p_audit["checks"])
    c_checks = "".join(f"<li>{'✅' if c['passed'] else '⚠️'} {_esc(c['label'])}</li>" for c in c_audit["checks"])
    return (
        page.replace("__PORTAL_UI_SCORE__", f"{p_audit['score']:.2f}/10 ({p_audit['grade']})")
        .replace("__PORTAL_UI_CHECKS__", p_checks)
        .replace("__CMD_SCORE__", f"{c_audit['score']:.2f}/10 ({c_audit['grade']})")
        .replace("__CMD_CHECKS__", c_checks)
    )
