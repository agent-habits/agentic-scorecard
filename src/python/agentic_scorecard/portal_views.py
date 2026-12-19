"""
Modular View & Inline SVG Renderers for the Command Center Governance Portal.

Renders each of the 6 Command Center operational panes cleanly using pure Python stdlib
and zero external assets, keeping `portal_ui.py` focused on shell composition and auditing.
"""

from __future__ import annotations

import html
from typing import Any, Dict, List

from .agent_habits_catalog import render_portal_agent_habits_cards
from .scan_manager import render_scan_manager_panel_html


def _esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""), quote=True)


def _heat_style(score: float) -> str:
    if score >= 8.5:
        return "background:rgba(63,185,80,.18);color:var(--ok)"
    if score >= 7.5:
        return "background:rgba(88,166,255,.16);color:var(--acc)"
    if score >= 6.5:
        return "background:rgba(210,153,34,.18);color:var(--warn)"
    return "background:rgba(248,81,73,.18);color:var(--bad)"


def _score_color(score: float) -> str:
    return "var(--ok)" if score >= 8.5 else "var(--acc)" if score >= 7.2 else "var(--warn)" if score >= 6.5 else "var(--bad)"


def svg_posture_ring(score: float, label: str = "Posture") -> str:
    """Inline accessible circular posture gauge."""
    pct = max(0.0, min(100.0, (score / 10.0) * 100.0))
    circ = 2.0 * 3.14159 * 48.0
    dash = round((pct / 100.0) * circ, 1)
    col = _score_color(score)
    return (
        f'<svg viewBox="0 0 130 130" width="130" height="130" role="img" aria-label="{_esc(label)} {score:.2f} out of 10">'
        f'<circle cx="65" cy="65" r="48" fill="none" stroke="var(--track)" stroke-width="11"/>'
        f'<circle cx="65" cy="65" r="48" fill="none" stroke="{col}" stroke-width="11" stroke-linecap="round" '
        f'stroke-dasharray="{dash} {circ:.1f}" transform="rotate(-90 65 65)"/>'
        f'<text x="65" y="64" text-anchor="middle" fill="var(--fg)" font-size="22" font-weight="700" font-family="ui-monospace,monospace">{score:.2f}</text>'
        f'<text x="65" y="83" text-anchor="middle" fill="var(--fg-mut)" font-size="10.5">{_esc(label)} / 10</text></svg>'
    )


def svg_portfolio_bars(dossiers: List[Dict[str, Any]]) -> str:
    """Inline accessible multi-repo static vs hybrid posture bar chart."""
    h = max(84, len(dossiers) * 40 + 18)
    parts = [f'<svg viewBox="0 0 680 {h}" width="100%" role="img" aria-label="Portfolio static versus hybrid score bar chart">']
    for i, d in enumerate(dossiers):
        y = 12 + i * 40
        st = float(d["comprehensiveReport"]["summary"]["finalScore"])
        hy = float((d.get("liveLlmEvaluation") or {}).get("scores", {}).get("hybridCompositeScore") or st)
        ws, wh = max(4.0, (st / 10.0) * 350.0), max(4.0, (hy / 10.0) * 350.0)
        parts.append(
            f'<text x="4" y="{y + 14}" fill="var(--fg)" font-size="12.5" font-weight="600" font-family="ui-monospace,monospace">{_esc(d["repoName"][:22])}</text>'
            f'<rect x="200" y="{y}" width="350" height="11" rx="3" fill="var(--track)"/>'
            f'<rect x="200" y="{y}" width="{ws:.1f}" height="11" rx="3" fill="var(--acc)"/>'
            f'<text x="560" y="{y + 10}" fill="var(--fg-dim)" font-size="11" font-family="ui-monospace,monospace">Static {st:.2f}</text>'
            f'<rect x="200" y="{y + 15}" width="350" height="11" rx="3" fill="var(--track)"/>'
            f'<rect x="200" y="{y + 15}" width="{wh:.1f}" height="11" rx="3" fill="var(--ok)"/>'
            f'<text x="560" y="{y + 25}" fill="var(--ok)" font-size="11" font-family="ui-monospace,monospace">Hybrid {hy:.2f}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def build_overview_and_repos_views(dossiers: List[Dict[str, Any]], stats: Dict[str, Any]) -> tuple[str, str]:
    """Builds Overview (KPI strip + posture split + interactive table) and Repositories card view."""
    table_rows, cards = [], []
    for d in dossiers:
        cs = d["comprehensiveReport"]["summary"]
        fs = d.get("fullContentScan") or {}
        cov = d["sreObservability"]["coverage"]
        ca = d.get("componentAudit") or {}
        ops = d.get("liveOperationalEvidence") or {}
        live = d.get("liveLlmEvaluation")
        pr = d.get("prRegressionCheck") or {}
        st_val = float(cs["finalScore"])
        hy_val = float((live or {}).get("scores", {}).get("hybridCompositeScore") or st_val)
        fut_val = float(cs.get("projectedFutureScore") or st_val)
        gain_val = round(max(0.0, fut_val - st_val), 2)
        cov_val = float(cov.get("authoredCoveragePercentage", cov["repoCoveragePercentage"]))
        slug = _esc(d["repoName"])
        status_key = "PASS" if cs.get("gatekeepersPassed") else "BLOCKED"
        cls = "ok" if cs.get("gatekeepersPassed") else "warn" if st_val >= 6.5 else "bad"
        pct = max(4.0, min(100.0, st_val * 10.0))
        anom_cnt = int(ca.get("anomalyCount") or 0)
        comp_cnt = int(ca.get("componentCount") or 0)
        delta_val = float(pr.get("delta") or 0.0)
        ci_act = ops.get("ciActions") or {}
        ci_txt = f"{ci_act.get('passRatePct')}% ({ci_act.get('runsSampled', 0)})" if ops.get("connected") else _esc((ops.get("localGit") or {}).get("branch", "local"))

        table_rows.append(
            f'<tr class="click-row repo-row" data-name="{slug.lower()}" data-status="{status_key}" onclick="openInspector(\'{slug}\')">'
            f'<td><code>{slug}</code><div class="muted" style="font-size:11px">{_esc(", ".join(d.get("detectedArchetypes") or []))}</div></td>'
            f'<td><span class="pill {cls}">{_esc(cs["gateAction"])}</span></td>'
            f'<td class="num" style="white-space:nowrap"><span class="bar-track" style="width:62px"><span class="bar-fill" style="width:{pct:.0f}%;background:{_score_color(st_val)}"></span></span><b>{st_val:.2f}</b> → {fut_val:.2f} <span class="muted">(+{gain_val:.2f})</span></td>'
            f'<td class="num" style="white-space:nowrap">{delta_val:+.2f} <span class="muted">({_esc(pr.get("comparability", "STANDALONE"))})</span></td>'
            f'<td class="num" style="white-space:nowrap">{comp_cnt} <span class="pill {"warn" if anom_cnt else "ok"}">{anom_cnt} anom</span></td>'
            f'<td class="num">{cov_val:.1f}%</td>'
            f'<td class="mono" style="white-space:nowrap">{ci_txt}</td>'
            f'<td onclick="event.stopPropagation()" style="white-space:nowrap"><span style="display:inline-flex;gap:4px"><a class="btn xs ghost" href="/repos/{slug}/{slug}-feedback-report.html">5-Tab</a><button class="btn xs ghost" onclick="rescoreRepo(\'{slug}\', this)">↻</button></span></td></tr>'
        )

        arch_pills = "".join(f'<span class="pill mut">{_esc(a)}</span>' for a in (d.get("detectedArchetypes") or []))
        cards.append(
            f'<article class="repo-card" data-name="{slug.lower()}" data-status="{status_key}" data-static="{st_val}" data-hybrid="{hy_val}" data-cov="{cov_val}" data-lines="{fs.get("totalLinesScanned", 0)}">'
            f'<div class="row-top"><h3 style="margin:0"><code>{slug}</code></h3><span class="pill {cls}">{_esc(cs["gateAction"])}</span></div>'
            f'<div style="display:flex;flex-wrap:wrap;gap:4px">{arch_pills}</div>'
            f'<div class="metrics"><div><span>Score → Target</span><b>{st_val:.2f} → {fut_val:.2f} (+{gain_val:.2f})</b></div>'
            f'<div><span>Components</span><b>{comp_cnt} ({anom_cnt} anom)</b></div><div><span>Coverage</span><b>{cov_val:.1f}%</b></div></div>'
            f'<div class="muted mono" style="font-size:11.5px">{fs.get("totalFiles", 0)} files · {fs.get("totalLinesScanned", 0):,} lines · 0 dropped</div>'
            f'<div class="card-actions"><button class="btn xs" onclick="openInspector(\'{slug}\')">Inspect</button>'
            f'<a class="btn xs ghost" href="/repos/{slug}/{slug}-feedback-report.html">5-Tab Report</a>'
            f'<button class="btn xs ghost" onclick="runPrGate(\'{slug}\', this)">PR Gate</button>'
            f'<button class="btn xs ghost" onclick="runSyncPlan(\'{slug}\', this)">Sync</button>'
            f'<button class="btn xs ghost" onclick="rescoreRepo(\'{slug}\', this)">↻ Re-Scan</button>'
            f'<a class="btn xs ghost" href="/repos/{slug}/{slug}-backlog-export.md" download>Backlog</a>'
            f'<a class="btn xs ghost" href="/repos/{slug}/{slug}-scorecard.csv" download>CSV</a></div></article>'
        )

    overview_html = f"""
<section id="view-overview" class="view active" aria-label="Portfolio overview">
  <div class="view-hdr"><div><h1>Posture Overview</h1><p>Zero-copy assessment plane reading live SQLite runs &amp; components from each repo's <code>.repo-scoring/</code> workspace.</p></div>
  <div class="btn-group"><button class="btn xs" onclick="openScanManager()">+ Add Dir / Scan</button><button class="btn ghost xs" onclick="openPalette()">Quick Command <kbd>Ctrl+K</kbd></button></div></div>
  <div class="kpi-grid">
    <div class="kpi ok"><small>Workspaces Active</small><b>{len(dossiers)}</b><span class="sub">{stats['totalComponents']} subsystems indexed</span></div>
    <div class="kpi"><small>Portfolio Avg Score</small><b>{stats['avgStatic']:.2f} / 10</b><span class="sub">Hybrid avg {stats['avgHybrid']:.2f} / 10</span></div>
    <div class="kpi"><small>Zero-Drop Corpus</small><b>{stats['totalLines']:,}</b><span class="sub">Lines across {stats['totalFiles']} files</span></div>
    <div class="kpi {"bad" if stats['failingGk'] else "ok"}"><small>Failing Gatekeepers</small><b>{stats['failingGk']}</b><span class="sub">{stats['totalAnomalies']} structural anomalies</span></div>
    <div class="kpi"><small>Live GitHub CI Avg</small><b>{_esc(stats['avgCi'])}</b><span class="sub">Operational telemetry feed</span></div>
  </div>
  <div class="split">
    <div class="panel" style="display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;margin:0">
      <h3 style="margin:0 0 8px;font-size:13px;color:var(--fg-dim)">COMPOSITE POSTURE</h3>
      {svg_posture_ring(stats['avgStatic'], 'Portfolio')}
      <div class="muted mono" style="font-size:11.5px;margin-top:8px">Schema v1.3 · Portal UX __CMD_SCORE__</div>
    </div>
    <div class="panel" style="margin:0"><div class="panel-hdr"><h3>Static vs. Hybrid Posture</h3><span class="muted mono" style="font-size:11.5px">Target threshold ≥ 6.50</span></div>{svg_portfolio_bars(dossiers)}</div>
  </div>
  <div class="panel">
    <div class="panel-hdr"><h3>Repository Assessment Matrix</h3><span class="muted" style="font-size:12px">Click any row to open Slide-Over Inspector</span></div>
    <div class="tbl-wrap"><table><thead><tr><th>Repository</th><th>Gate Status</th><th>Score → Target</th><th>Baseline Δ</th><th>Subsystems</th><th>Coverage</th><th>CI / Branch</th><th>Actions</th></tr></thead><tbody>{"".join(table_rows)}</tbody></table></div>
  </div>
</section>"""

    repos_html = f"""
<section id="view-repos" class="view" aria-label="Workspace repositories">
  <div class="view-hdr"><div><h1>Workspace Repositories</h1><p>Register local directories, configure Ollama models, run PR gates or dry-run sync plans, and launch scans.</p></div></div>
  {render_scan_manager_panel_html(dossiers)}
  <nav class="toolbar" role="navigation" aria-label="Portfolio filter and sort controls">
    <div class="btn-group">
      <input id="q" type="search" aria-label="Filter repositories by name" placeholder="Filter repositories..." oninput="filterCards()"/>
      <button class="btn xs ghost on" data-status-btn onclick="setStatus('ALL', this)">All ({len(dossiers)})</button>
      <button class="btn xs ghost" data-status-btn onclick="setStatus('PASS', this)">PASS</button>
      <button class="btn xs ghost" data-status-btn onclick="setStatus('BLOCKED', this)">BLOCKED</button>
    </div>
    <div class="btn-group">
      <label for="sortSel" class="muted" style="font-size:12px">Sort:</label>
      <select id="sortSel" aria-label="Sort repositories" onchange="sortCards()">
        <option value="static">Static Score</option><option value="hybrid">Hybrid Score</option>
        <option value="cov">Authored Coverage</option><option value="lines">Lines Scanned</option>
      </select>
    </div>
  </nav>
  <div id="cards" class="cards">{"".join(cards)}</div>
</section>"""
    return overview_html, repos_html


def build_matrix_anomalies_and_habits_views(
    dossiers: List[Dict[str, Any]], cmd_checks_placeholder: str, site_audit: Dict[str, Any] | None, portal_comp: Dict[str, Any] | None
) -> str:
    """Builds Discipline Matrix, Components & Anomalies Triage, Agent Habits & Router, and Portal Sub-Project views."""
    disc_ids: List[str] = []
    for d in dossiers:
        for disc in d["comprehensiveReport"].get("disciplines") or []:
            if disc["id"] not in disc_ids:
                disc_ids.append(disc["id"])
    heat_hdr = "".join(f"<th>{_esc(d['repoName'])}</th>" for d in dossiers)
    heat_rows = []
    for did in disc_ids:
        cells = []
        for d in dossiers:
            sc_map = {x["id"]: float(x["score"]) for x in d["comprehensiveReport"].get("disciplines") or []}
            val = sc_map.get(did)
            cells.append(f'<td class="heat-cell" style="{_heat_style(val)}">{val:.2f}</td>' if val is not None else '<td class="heat-cell muted">—</td>')
        heat_rows.append(f"<tr><td><code>{_esc(did)}</code></td>{''.join(cells)}</tr>")

    anom_rows, comp_rows = [], []
    for d in dossiers:
        rname = d["repoName"]
        ca = d.get("componentAudit") or {}
        for c in (ca.get("components") or [])[:25]:
            cpath = _esc(c.get("path") or c.get("id"))
            comp_rows.append(
                f"<tr><td><code>{_esc(rname)}</code></td><td><code>{_esc(c['id'])}</code></td><td>{c.get('maturity')}</td>"
                f"<td class='num'><b>{float(c.get('score') or 0):.2f}</b></td><td><div class='triage-btns'>"
                f"<button class='btn xs ghost' onclick=\"runTriageAction('{_esc(rname)}','{cpath}','register',true,this)\">Pin</button>"
                f"<button class='btn xs ghost' onclick=\"runTriageAction('{_esc(rname)}','{cpath}','allow-dip',true,this)\">Allow Dip</button>"
                f"<button class='btn xs ghost' onclick=\"runTriageAction('{_esc(rname)}','{cpath}','exclude',true,this)\">Exclude</button></div></td></tr>"
            )
        for a in ca.get("anomalies") or []:
            sev = str(a.get("severity") or "info")
            cid = _esc(a["componentId"])
            anom_rows.append(
                f"<tr data-sev='{_esc(sev)}'><td><span class='pill {'warn' if sev=='warning' else 'ok'}'>{_esc(a['code'])}</span></td>"
                f"<td><code>{_esc(rname)}</code></td><td><code>{cid}</code></td><td>{_esc(a['message'])}</td><td>"
                f"<div class='triage-btns'><button class='btn xs' onclick=\"runTriageAction('{_esc(rname)}','{cid}','register',true,this)\">Register</button>"
                f"<button class='btn xs ghost' onclick=\"runTriageAction('{_esc(rname)}','{cid}','allow-dip',true,this)\">Allow Dip</button>"
                f"<button class='btn xs ghost' onclick=\"runTriageAction('{_esc(rname)}','{cid}','exclude',true,this)\">Exclude</button></div></td></tr>"
            )

    repo_opts = "".join(f"<option value='{_esc(d['repoName'])}'>{_esc(d['repoName'])}</option>" for d in dossiers)
    habit_cards = render_portal_agent_habits_cards(dossiers)
    site_txt = f"{site_audit['score']:.2f}/10 ({site_audit['grade']})" if site_audit else "N/A"
    site_list = "".join(f"<li>{'✅' if c['passed'] else '⚠️'} {_esc(c['label'])}</li>" for c in (site_audit or {}).get("checks", []))
    pcomp_html = (
        f"<div class='kpi ok'><small>src/portal/ Component Score</small><b>{float(portal_comp['score']):.2f} / 10</b>"
        f"<span class='sub'>Tags: {', '.join(portal_comp.get('tags') or [])} · {portal_comp.get('maturity')}</span></div>"
        if portal_comp else ""
    )

    return f"""
<section id="view-matrix" class="view" aria-label="Cross-repo discipline heatmap">
  <div class="view-hdr"><div><h2>Cross-Repo Discipline Heatmap</h2><p>Aligned comparison across all active core and extended domain-specific disciplines.</p></div></div>
  <div class="panel"><div class="tbl-wrap"><table><thead><tr><th>Discipline ID</th>{heat_hdr}</tr></thead><tbody>{"".join(heat_rows)}</tbody></table></div></div>
</section>
<section id="view-anomalies" class="view" aria-label="Components and anomalies">
  <div class="view-hdr"><div><h2>Components &amp; Anomaly Triage</h2><p>Zero-config architecture &amp; subsystem anomaly findings across all monitored repositories.</p></div></div>
  <nav class="toolbar" aria-label="Anomaly filters"><div class="btn-group">
    <input id="anom-q" type="search" aria-label="Search anomalies" placeholder="Filter anomalies..." oninput="filterAnomalies('ALL', this)"/>
    <button class="btn xs ghost on" data-anom-btn onclick="filterAnomalies('ALL', this)">All ({len(anom_rows)})</button>
    <button class="btn xs ghost" data-anom-btn onclick="filterAnomalies('warning', this)">Warnings</button>
    <button class="btn xs ghost" data-anom-btn onclick="filterAnomalies('info', this)">Info / Tolerated</button>
  </div></nav>
  <div class="panel"><div class="tbl-wrap"><table id="anom-tbl"><thead><tr><th>Anomaly Code</th><th>Repo</th><th>Component</th><th>Finding</th><th>Triage Action</th></tr></thead><tbody>{"".join(anom_rows) or "<tr><td colspan='5'>Zero anomalies detected.</td></tr>"}</tbody></table></div></div>
  <div class="panel"><div class="panel-hdr"><h3>Indexed Components &amp; Quick Posture Actions</h3><span class="muted" style="font-size:12px">Writes directly to <code>agentic-scorecard.config.json</code> and triggers immediate rescan</span></div>
  <div class="tbl-wrap"><table><thead><tr><th>Repo</th><th>Component</th><th>Maturity</th><th>Score</th><th>Actions</th></tr></thead><tbody>{"".join(comp_rows) or "<tr><td colspan='5'>No components indexed yet.</td></tr>"}</tbody></table></div></div>
</section>
<section id="view-habits" class="view" aria-label="Agent Habits and DevOps ops">
  <div class="view-hdr"><div><h2>Agent Habits Review &amp; DevOps Operations Console</h2><p>All 7 verbatim principles from <a href="https://agent-habits.github.io" target="_blank" rel="noopener">agent-habits.github.io</a> mapped 1:1 to <code>agent-habits</code> domains (separating <code>INTERNAL REPO</code> checks from <code>EXTERNAL OPS</code> telemetry).</p></div></div>
  <div class="habit-grid">{habit_cards}</div>
  <div class="panel">
    <div class="panel-hdr"><h3>Dynamic Model Router &amp; Live Gate Console</h3><div class="btn-group">
      <select id="route-repo" aria-label="Target repo">{repo_opts}</select>
      <select id="route-disc" aria-label="Discipline"><option value="engineering-design">engineering-design</option><option value="security">security</option><option value="reliability">reliability</option><option value="scientific-methodology">scientific-methodology</option></select>
      <select id="route-vram" aria-label="VRAM limit"><option value="">Unbounded VRAM</option><option value="8">8 GB VRAM</option><option value="16">16 GB VRAM</option><option value="24">24 GB VRAM</option></select>
      <button class="btn xs" onclick="refreshModelRoute()">Route Models</button>
      <button class="btn xs ghost" onclick="runPrGate(document.getElementById('route-repo').value, this)">Run PR Gate</button>
      <button class="btn xs ghost" onclick="runSyncPlan(document.getElementById('route-repo').value, this)">Dry-Run Sync Plan</button>
    </div></div>
    <div id="route-result" class="router-box"><div class="router-slot"><small>Status</small><span class="muted">Select a repository &amp; click <b>Route Models</b> to query live Ollama families.</span></div></div>
    <div id="ops-api-out" style="margin-top:10px"></div>
  </div>
</section>
<section id="view-portal-meta" class="view" aria-label="Portal sub-project UX self-score">
  <div class="view-hdr"><div><h2>Portal Sub-Project &amp; UX Self-Audit (<code>src/portal/</code>)</h2><p>Independent subsystem governance for the web server command center (`src/portal/README.md` &amp; `src/portal/ROADMAP.md`).</p></div></div>
  <div class="kpi-grid">{pcomp_html}
    <div class="kpi ok"><small>Command Center UX Score</small><b>__CMD_SCORE__</b><span class="sub">12-point Command Center audit</span></div>
    <div class="kpi"><small>Baseline Portal UI Audit</small><b>__PORTAL_UI_SCORE__</b><span class="sub">8-point WCAG &amp; layout check</span></div>
    <div class="kpi"><small>Static Site (docs/site/index.html)</small><b>{_esc(site_txt)}</b><span class="sub">Landing page UX check</span></div>
  </div>
  <div class="split">
    <div class="panel" style="margin:0"><div class="panel-hdr"><h3>12-Point Command Center UX Checks</h3></div><ul class="checklist">{cmd_checks_placeholder}</ul></div>
    <div class="panel" style="margin:0"><div class="panel-hdr"><h3>8-Point Baseline &amp; Static Site Checks</h3></div><ul class="checklist">__PORTAL_UI_CHECKS__</ul><hr style="border-color:var(--bd)"><ul class="checklist">{site_list or "<li>Inspect from repo root for docs/site/index.html checks.</li>"}</ul></div>
  </div>
</section>"""
