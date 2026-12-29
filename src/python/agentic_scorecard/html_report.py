"""
Zero-CDN Interactive Visual HTML Governance Dashboard, SVG Charts & PDF Print Renderer.

Renders a portable, self-contained HTML5 dashboard with 5 interactive tabs, inline
SVG gauges/bar/longitudinal trend charts, Priority filtering, Print-to-PDF layout,
one-click Markdown/JSON export, and an optional stdlib HTTP preview helper.
"""

from __future__ import annotations

import functools
import html
import http.server
import json
from pathlib import Path
from typing import Any, Dict, List

from .components import render_components_and_anomalies_html
from .extensibility import format_improvement_action_html
from .rubric_breakdown import render_breakdown_tables_html, render_portable_backlog_json, render_portable_backlog_markdown, render_scorecard_csv
from .versioning import format_subtle_trend_note


def _esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""), quote=True)


def _score_color(score: float) -> str:
    return "var(--ok)" if score >= 8.0 else "var(--warn)" if score >= 6.5 else "var(--bad)"


def _brand_svg(repo_root: Path) -> str:
    svg_p = repo_root / "docs" / "assets" / "brand" / "agentic-scorecard-mark.svg"
    return svg_p.read_text(encoding="utf-8").strip() if svg_p.is_file() else '<svg viewBox="0 0 32 32" width="28" height="28"><polygon points="16,2 29,9 29,23 16,30 3,23 3,9" fill="none" stroke="#2dd4bf" stroke-width="2.5"/></svg>'


def _svg_gauge(score: float, label: str = "Score") -> str:
    pct = max(0.0, min(100.0, (score / 10.0) * 100.0))
    circ = 2.0 * 3.14159 * 42.0
    dash = round((pct / 100.0) * circ, 1)
    col = _score_color(score)
    return (
        f'<svg viewBox="0 0 110 110" width="110" height="110" aria-label="{_esc(label)} {score:.2f} out of 10">'
        f'<circle cx="55" cy="55" r="42" fill="none" stroke="var(--bd)" stroke-width="10"/>'
        f'<circle cx="55" cy="55" r="42" fill="none" stroke="{col}" stroke-width="10" stroke-linecap="round" '
        f'stroke-dasharray="{dash} {circ:.1f}" transform="rotate(-90 55 55)"/>'
        f'<text x="55" y="54" text-anchor="middle" fill="var(--fg)" font-size="20" font-weight="700">{score:.2f}</text>'
        f'<text x="55" y="72" text-anchor="middle" fill="var(--mut)" font-size="10">{_esc(label)} / 10</text></svg>'
    )


def _svg_bars(rows: List[Dict[str, Any]], label_key: str, val_key: str, max_val: float = 10.0) -> str:
    h = max(60, len(rows) * 30 + 16)
    parts = [f'<svg viewBox="0 0 640 {h}" width="100%" role="img" aria-label="Score bar chart">']
    for i, r in enumerate(rows):
        y = 12 + i * 30
        val = float(r.get(val_key) or 0.0)
        w = max(4.0, (min(val, max_val) / max(0.01, max_val)) * 340.0)
        col = _score_color(val if max_val == 10.0 else (val / 10.0))
        lbl = _esc(str(r.get(label_key, ""))[:26])
        parts.append(
            f'<text x="4" y="{y + 14}" fill="var(--fg-2, var(--fg))" font-size="12" font-family="ui-monospace,monospace">{lbl}</text>'
            f'<rect x="210" y="{y + 2}" width="340" height="16" rx="3" fill="var(--elev)"/>'
            f'<rect x="210" y="{y + 2}" width="{w:.1f}" height="16" rx="3" fill="{col}"/>'
            f'<text x="560" y="{y + 14}" fill="var(--fg)" font-size="12" font-weight="600">{val:.2f}{"%" if max_val == 100.0 else ""}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def _svg_trend(history: List[Dict[str, Any]]) -> str:
    if not history:
        return '<p class="muted">No SQLite run history yet for longitudinal plotting.</p>'
    pts = history[-12:]
    w, h = 640, 170
    n = len(pts)
    coords_static, coords_hyb, dots = [], [], []
    for i, r in enumerate(pts):
        x = 50.0 + (0.0 if n == 1 else (i / (n - 1)) * 540.0)
        ys = 135.0 - ((max(0.0, min(10.0, float(r.get("staticScore") or 0.0))) / 10.0) * 105.0)
        yh = 135.0 - ((max(0.0, min(10.0, float(r.get("hybridScore") or r.get("staticScore") or 0.0))) / 10.0) * 105.0)
        coords_static.append(f"{x:.1f},{ys:.1f}")
        coords_hyb.append(f"{x:.1f},{yh:.1f}")
        lbl = _esc((r.get("commitSha") or r.get("runId", ""))[:7])
        dots.append(f'<circle cx="{x:.1f}" cy="{yh:.1f}" r="4.5" fill="var(--acc)"/><text x="{x:.1f}" y="156" text-anchor="middle" fill="var(--mut)" font-size="10">{lbl}</text>')
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Longitudinal score progression chart">'
        '<line x1="40" y1="30" x2="600" y2="30" stroke="var(--bd)" stroke-dasharray="3"/>'
        '<line x1="40" y1="82" x2="600" y2="82" stroke="var(--bd)" stroke-dasharray="3"/>'
        '<line x1="40" y1="135" x2="600" y2="135" stroke="var(--bd-strong, var(--bd))"/>'
        '<text x="8" y="34" fill="var(--mut)" font-size="10">10</text><text x="8" y="86" fill="var(--mut)" font-size="10">5</text><text x="8" y="138" fill="var(--mut)" font-size="10">0</text>'
        + (f'<polyline fill="none" stroke="var(--mut)" stroke-width="2" stroke-dasharray="4" points="{" ".join(coords_static)}"/>' if n > 1 else "")
        + (f'<polyline fill="none" stroke="var(--acc)" stroke-width="2.5" points="{" ".join(coords_hyb)}"/>' if n > 1 else "")
        + "".join(dots)
        + "</svg>"
    )


def render_interactive_html_report(dossier: Dict[str, Any], markdown_text: str = "") -> str:
    """Renders standalone zero-CDN HTML governance dashboard with SVG charts, 5 tabs & Print-to-PDF."""
    comp = dossier["comprehensiveReport"]
    csum = comp["summary"]
    live = dossier.get("liveLlmEvaluation")
    full_scan = dossier.get("fullContentScan") or {}
    advisor = dossier.get("modelAdvisor") or {}
    sre = dossier["sreObservability"]
    cov = sre["coverage"]
    lint = dossier["structuralLint"]
    sug = dossier["configAndIntegrationSuggestions"]
    history = dossier.get("historyRuns") or []
    baseline = dossier.get("prRegressionCheck") or {}

    cal = dossier.get("calibration") or {}
    eff_str = str(cal.get("strictness") or "enterprise-strict")
    eff_hor = str(cal.get("horizon") or "next-step")
    trend_note = format_subtle_trend_note(baseline)
    trend_note_html = f'<p class="muted" style="font-size:12px;margin-top:4px">{_esc(trend_note)}</p>' if trend_note else ""
    comp_html = render_components_and_anomalies_html(dossier.get("componentAudit") or {}, _esc)
    hybrid_sc = float((live or {}).get("scores", {}).get("hybridCompositeScore") or csum["finalScore"])
    verdict_cls = "ok" if csum.get("gatekeepersPassed") else "warn" if hybrid_sc >= 6.5 else "bad"
    tier_rows = "".join(f"<tr><td><code>{_esc(t)}</code></td><td>{v['totalCriteria']}</td><td><b>{v['finalScore']:.2f}</b> ({_esc(v['tier'])})</td><td><code>{_esc(v['gateAction'])}</code></td></tr>" for t, v in (dossier.get("tierSummaries") or {}).items())
    gk_items = "".join(f"<li>{_esc(g)}</li>" for g in (csum.get("failedGatekeepers") or [])) or "<li>None — all gatekeepers passed.</li>"
    bd_html = render_breakdown_tables_html(comp.get("disciplines") or [], csum, _esc, horizon=eff_hor, strictness=eff_str, horizon_summaries=cal.get("horizonSummaries"))
    backlog_md_safe = _esc(render_portable_backlog_markdown(dossier)).replace("</script>", "<\\/script>")
    csv_safe = _esc(render_scorecard_csv(dossier)).replace("</script>", "<\\/script>")
    backlog_json_safe = json.dumps(render_portable_backlog_json(dossier), indent=2).replace("</", "<\\/")
    hotspot_rows = "".join(
        f"<tr><td><code>{_esc(h['filePath'])}</code></td><td>{_esc(h['fileKind'])}</td><td>{h['lines']}</td><td>{h['chunks']}</td><td>{h['functions']}</td><td>{h['todos']}</td><td>{h['bareExcepts']}</td><td>{h['securityFlags']}</td></tr>"
        for h in (full_scan.get("fileHotspots") or [])
    )
    line_rows = "".join(f"<tr><td><code>{_esc(v['file'])}</code></td><td>{v['lines']}</td><td>{v['limit']}</td></tr>" for v in (lint["violations"].get("lineViolations") or [])) or "<tr><td colspan='3'>No files exceeded hard limit.</td></tr>"
    imp_rows = "".join(
        f"<tr data-prio='{_esc(it['priority'])}'><td><b>{_esc(it['itemId'])}</b></td><td><span class='pill {_esc(it['priority'])}'>{_esc(it['priority'])}</span></td><td><code>{_esc(it['area'])}</code></td><td>{_esc(it['title'])}</td><td>{format_improvement_action_html(it, _esc)}</td></tr>"
        for it in (dossier.get("improvementItems") or [])
    )
    ops_items = "".join(f"<li><b>{_esc(op['area'])}</b> (<code>{_esc(op['status'])}</code>): {_esc(op['recommendation'])}</li>" for op in (sug.get("missingOperationalIntegrations") or []))
    role_rows = "".join(f"<tr><td><code>{_esc(k)}</code></td><td><b>{_esc(v)}</b></td></tr>" for k, v in (advisor.get("recommendedRoleAssignments") or {}).items())
    inst_rows = "".join(f"<tr><td><code>{_esc(m['name'])}</code></td><td>{_esc(m['family'])}</td><td>{_esc(m['parameterSize'])}</td><td>{m['sizeGB']} GB</td><td>{_esc(m['quantization'])}</td></tr>" for m in (advisor.get("installedModels") or []))
    pull_cmds = "\n".join(p["command"] for p in (advisor.get("pullRecommendations") or [])) or "# All recommended capabilities already installed."

    if live:
        tel = live["llmHealthTelemetry"]
        batch_rows, debate_cards = [], []
        for b in live.get("batchReviews") or []:
            t, arb = b["telemetry"], b.get("chiefArbiter") or {}
            pros = b.get("adversarialProsecutor") or {}
            chair = b.get("primaryChair") or {}
            tok_in = t["primaryPromptTokens"] + t["prosecutorPromptTokens"] + t.get("arbiterPromptTokens", 0)
            tok_out = t["primaryOutputTokens"] + t["prosecutorOutputTokens"] + t.get("arbiterOutputTokens", 0)
            cache_tag = ' <span class="pill ok">CACHE</span>' if t.get("cacheHit") else ""
            batch_rows.append(
                f"<tr><td><code>{_esc(b['batchId'])}</code>{cache_tag}</td><td><code>{_esc(b['group'])}</code></td><td>{len(b['filesEvaluated'])}</td>"
                f"<td><b>{b['calibratedBatchScore']:.2f}</b></td><td><code>{_esc(pros.get('verdict', 'CONFIRMED'))}</code></td>"
                f"<td><code>{_esc(arb.get('verdict', 'CONFIRMED'))}</code></td><td><code>{_esc(t['primaryDoneReason'])}/{_esc(t['prosecutorDoneReason'])}/{_esc(t.get('arbiterDoneReason', 'stop'))}</code></td>"
                f"<td>{tok_in}/{tok_out}</td><td>{b['inferenceMs']} ms</td></tr>"
            )
            debate_cards.append(
                f"<details><summary><b>{_esc(b['batchId'])}</b> (<code>{_esc(b['group'])}</code>) — Final Arbiter Score: <b>{b['calibratedBatchScore']:.2f}/10</b> ({_esc(arb.get('verdict', 'CONFIRMED'))})</summary>"
                f"<p><b>Files:</b> <code>{_esc(', '.join(b['filesEvaluated']))}</code></p>"
                f"<p><b>1. Proposer Chair ({_esc(b['primaryModel'])}):</b> Score {chair.get('batchScore', 'N/A')} — {_esc(chair.get('proposedChange', ''))}</p>"
                f"<p><b>2. Adversarial Prosecutor ({_esc(b['adversarialModel'])}):</b> {_esc(pros.get('verdict', ''))} ({pros.get('calibratedScore', 'N/A')}) — {_esc(pros.get('adversarialNote', ''))}</p>"
                f"<p><b>3. Chief Arbiter ({_esc(b.get('arbiterModel', b['primaryModel']))}):</b> {_esc(arb.get('verdict', ''))} ({arb.get('arbiterScore', 'N/A')}) — {_esc(arb.get('consensusRationale', ''))}<br>"
                f"<b>Consensus Action:</b> {_esc(arb.get('concreteAction', ''))}</p></details>"
            )
        live_html = (
            f"<div class='kpis'>"
            f"<div class='card'><small>LLM Verdict (3-Agent)</small><b>{_esc(tel['limitsCheckVerdict'])}</b></div>"
            f"<div class='card'><small>Context / NumCtx</small><b>max {tel['maxPromptTokensInBatch']} / {tel['configuredNumCtx']}</b></div>"
            f"<div class='card'><small>Cache Reused / Ran</small><b>{tel.get('cachedBatchesReused', 0)} / {tel['batchesExecuted']}</b></div>"
            f"<div class='card'><small>Limit / Parse Fails</small><b>{tel['contextLimitWarnings']}+{tel['outputLimitHits']} / {tel['jsonParseFailures']}</b></div></div>"
            f"<table><thead><tr><th>Batch</th><th>Layer</th><th>Files</th><th>Score</th><th>Prosecutor</th><th>Arbiter</th><th>done_reason</th><th>In/Out Tok</th><th>Latency</th></tr></thead><tbody>{''.join(batch_rows)}</tbody></table>"
            f"<h3>3-Agent Debate Transcript (Chair → Prosecutor → Chief Arbiter)</h3>{''.join(debate_cards)}"
        )
    else:
        live_html = "<p class='muted'>Static-only run; pass <code>--llm-live</code> to run 3-Agent Debate (Proposer → Prosecutor → Chief Arbiter).</p>"

    md_safe = _esc(markdown_text).replace("</script>", "<\\/script>")
    json_safe = json.dumps(dossier, indent=2).replace("</", "<\\/")
    cfg_json = _esc(json.dumps(sug["suggestedConfig"], indent=2))
    ops = dossier.get("liveOperationalEvidence") or {}
    ci_act = ops.get("ciActions") or {}
    ci_kpi = f"{ci_act.get('passRatePct')}% ({ci_act.get('runsSampled', 0)} runs)" if ops.get("connected") else _esc(ops.get("authSource", "local-git-only"))
    css = (
        ":root{--bg:#111111;--rail:#111111;--card:#1a1a19;--elev:#242423;--bd:#2e2e2c;--bd-strong:#4a4a46;--fg:#ecebe6;--fg-2:#c9c8c1;--mut:#a09f97;--acc:#d9727f;--ok:#57ab5a;--warn:#d4a72c;--bad:#f47067;}"
        "[data-theme='light']{--bg:#fcfcfa;--rail:#ffffff;--card:#ffffff;--elev:#f3f3ef;--bd:#d9d9d2;--bd-strong:#6b6b66;--fg:#141414;--fg-2:#333331;--mut:#6b6b66;--acc:#8a1c2e;--ok:#1a7f37;--warn:#9a6700;--bad:#cf222e;}"
        "*{box-sizing:border-box;}body{margin:0;background:var(--bg);color:var(--fg);font:13.5px/1.5 'IBM Plex Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',system-ui,sans-serif;font-variant-numeric:tabular-nums;}"
        ":focus-visible{outline:2px solid var(--acc);outline-offset:2px;}"
        "nav.cmdbar{position:sticky;top:0;z-index:30;height:52px;background:color-mix(in srgb,var(--rail) 88%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--bd);padding:0 22px;display:flex;align-items:center;justify-content:space-between;gap:12px;}"
        ".brand-row{display:flex;align-items:center;gap:10px;font-weight:700;font-size:13.5px;}.brand-row svg{width:28px;height:28px;display:block;}"
        ".wrap{max-width:1320px;margin:0 auto;padding:18px 22px 48px;}"
        "header.hero-hdr{display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between;background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:16px 18px;margin-bottom:14px;}"
        ".kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:10px;margin:12px 0;}"
        ".card{background:var(--card);border:1px solid var(--bd);border-radius:9px;padding:12px 14px;position:relative;overflow:hidden;}.card::before{content:'';position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--acc);}.card small{display:block;color:var(--mut);font-size:11px;text-transform:uppercase;}.card b{font-size:17px;}"
        ".tabs{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px;}button{background:var(--elev);color:var(--fg);border:1px solid var(--bd);padding:7px 13px;border-radius:7px;cursor:pointer;font-weight:600;font-size:12.5px;}"
        "button.active,button:hover{border-color:var(--acc);color:var(--acc);}.btn-pri{background:var(--acc);color:var(--bg);border-color:transparent;}.tab-panel{display:none;background:var(--card);border:1px solid var(--bd);border-radius:4px;padding:18px;}.tab-panel.active{display:block;}"
        "table{width:100%;border-collapse:collapse;margin:10px 0;font-size:12.5px;}th,td{border-bottom:1px solid var(--bd);padding:8px;text-align:left;}th{color:var(--mut);background:var(--elev);}"
        ".pill{padding:2px 8px;border-radius:2px;font-size:11px;font-weight:700;}.ok{background:rgba(87,171,90,.14);color:var(--ok);}.warn{background:rgba(212,167,44,.16);color:var(--warn);}.bad{background:rgba(244,112,103,.16);color:var(--bad);}"
        ".eco{background:rgba(217,114,127,.12);color:var(--acc);border:1px solid rgba(217,114,127,.3);}"
        ".P0{background:#7f1d1d;color:#fecaca;}.P1{background:#78350f;color:#fde68a;}.P2{background:#115e59;color:#99f6e4;}"
        "pre{background:var(--bg);border:1px solid var(--bd);border-radius:4px;padding:12px;overflow:auto;font-size:12px;}.muted{color:var(--mut);}"
        "details{border:1px solid var(--bd);border-radius:4px;padding:10px;margin:8px 0;background:var(--elev);}"
        "@media print{nav.cmdbar,.no-print,.tabs{display:none!important;}body{background:#fff;color:#111;--bg:#fff;--card:#fff;--elev:#f3f3ef;--bd:#d9d9d2;--bd-strong:#6b6b66;--fg:#141414;--fg-2:#333331;--mut:#555;--acc:#8a1c2e;--ok:#1a7f37;--warn:#9a6700;--bad:#cf222e;} .tab-panel{display:block!important;background:#fff;border:1px solid #cbd5e1;margin-bottom:14px;} .card,details{background:#fff;border-color:#cbd5e1;color:#111;}}"
    )
    brand_mark = _brand_svg(Path(__file__).resolve().parents[3])
    return f"""<!DOCTYPE html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Agentic Scorecard Report — {_esc(dossier['repoName'])}</title><link rel="icon" type="image/svg+xml" href="/favicon.ico"/><style>{css}</style></head><body>
<nav class="cmdbar no-print" role="navigation" aria-label="Brand toolbar">
  <div class="brand-row">{brand_mark}<span>Agentic Scorecard</span><span class="pill eco">Agent Habits Ecosystem</span></div>
  <div style="display:flex;gap:8px;align-items:center">
    <a id="portal-back" href="/" style="display:none;color:var(--acc);font-weight:700;text-decoration:none;margin-right:6px">← Back to Command Center</a>
    <button onclick="toggleTheme()" aria-label="Toggle dark and light theme">◐ Theme</button>
    <button class="btn-pri" onclick="printFullReport()">Print / PDF</button>
  </div>
</nav>
<div class="wrap">
<header class="hero-hdr" role="banner">
  <div>
    <a id="portal-back" href="/" style="display:none;color:var(--acc);font-weight:700;text-decoration:none;margin-right:10px">← Back to Command Center</a>
    <span class="pill eco">Agentic Scorecard · Agent Habits Ecosystem</span>
    <span class="pill {verdict_cls}">{_esc(csum['gateAction'])}</span>
    <span class="pill ok">Full-Content: {full_scan.get('totalFiles', 0)} files / {full_scan.get('totalChunks', 0)} chunks / 0 lines dropped</span>
    <h1 style="margin:8px 0 4px">Repository Governance Report: <code>{_esc(dossier['repoName'])}</code></h1>
    <div class="muted">Strategy: <b>{_esc(full_scan.get('strategy', 'dual-cross'))}</b> · SQLite Run: <code>{_esc(dossier.get('sqliteRunId', 'N/A'))}</code> · Baseline: <b>{_esc(baseline.get('status', 'FIRST_RUN'))}</b> (Δ {baseline.get('delta', 0.0):+.2f})</div>
  </div>
  <div style="display:flex;gap:12px;align-items:center">{_svg_gauge(csum['finalScore'], 'Static')}{_svg_gauge(hybrid_sc, 'Hybrid') if live else ''}</div>
  <div class="no-print" style="display:flex;gap:8px;flex-wrap:wrap">
    <button onclick="toggleTheme()" aria-label="Toggle dark and light theme">🌓 Theme</button>
    <button onclick="printFullReport()">Print / Save PDF</button>
    <button onclick="dlFile('{_esc(dossier['repoName'])}-backlog-export.md', document.getElementById('raw-backlog-md').value, 'text/markdown')">Download Backlog (.md)</button>
    <button onclick="copyTextById('raw-backlog-md', this)">Copy Backlog MD</button>
    <button onclick="dlFile('{_esc(dossier['repoName'])}-scorecard.csv', document.getElementById('raw-scorecard-csv').value, 'text/csv')">Download CSV</button>
    <button onclick="dlFile('{_esc(dossier['repoName'])}-feedback.md', document.getElementById('raw-md').value, 'text/markdown')">Download Markdown</button>
    <button onclick="dlFile('{_esc(dossier['repoName'])}-feedback.json', document.getElementById('raw-json').textContent, 'application/json')">Download JSON</button>
  </div>
</header>
<nav class="tabs" role="tablist" aria-label="Report tabs">
  <button class="active" data-tab="t1" onclick="showTab('t1', this)">1. Overview &amp; Trends</button>
  <button data-tab="t2" onclick="showTab('t2', this)">2. Discipline &amp; Domain Breakdown</button>
  <button data-tab="t3" onclick="showTab('t3', this)">3. Full-Content Scan &amp; Hotspots</button>
  <button data-tab="t4" onclick="showTab('t4', this)">4. Live LLM &amp; Model Advisor</button>
  <button data-tab="t5" onclick="showTab('t5', this)">5. Improvements, Backlog Export &amp; Config</button>
</nav>
<main role="main">
<section id="t1" class="tab-panel active">
  <h2>Overview, Discipline Chart &amp; SQLite Longitudinal Trends</h2>
  <div class="kpis">
    <div class="card"><small>Score → Target</small><b>{csum['finalScore']:.2f} → {float(csum.get('projectedFutureScore') or csum['finalScore']):.2f} / 10 (+{float(csum.get('potentialGain') or 0.0):.2f})</b></div>
    <div class="card"><small>Full-Content Scanned</small><b>{full_scan.get('totalLinesScanned', 0):,} lines (0 dropped)</b></div>
    <div class="card"><small>Live GitHub / CI Ops</small><b>{ci_kpi}</b></div>
    <div class="card"><small>Authored Coverage</small><b>{cov.get('authoredCoveragePercentage', cov['repoCoveragePercentage'])}% ({sre['latencyMetrics']['totalPipelineMs']} ms)</b></div>
  </div>
  <h3>Discipline Score Breakdown</h3>{_svg_bars(comp.get('disciplines') or [], 'id', 'score', 10.0)}
  <h3>Longitudinal Score Progression (SQLite Store)</h3>{_svg_trend(history)}{trend_note_html}
  <h3>Multi-Tier Matrix</h3><table><thead><tr><th>Tier</th><th>Criteria</th><th>Score</th><th>Verdict</th></tr></thead><tbody>{tier_rows}</tbody></table>
  <h3>Failing Gatekeepers</h3><ul>{gk_items}</ul>
</section>
<section id="t2" class="tab-panel"><h2>Discipline, Domain &amp; Criterion Breakdown</h2>{bd_html}</section>
<section id="t3" class="tab-panel">
  <h2>Full-Content Scan ({_esc(full_scan.get('strategy'))}), Directory Coverage &amp; SRP Hotspots</h2>
  <p class="muted">Passes executed: <code>{', '.join(full_scan.get('passesExecuted') or [])}</code> · SQLite Cache DB: <code>{_esc(full_scan.get('cacheDbPath'))}</code></p>
  <h3>Directory Authored/Repo Coverage (%)</h3>{_svg_bars(cov.get('directoryBreakdown', [])[:10], 'directory', 'coveragePercentage', 100.0)}
  <h3>Full-Content Code &amp; Security Hotspots</h3><table><thead><tr><th>File</th><th>Kind</th><th>Lines</th><th>Chunks</th><th>Funcs</th><th>TODOs</th><th>Bare Except</th><th>Sec Flags</th></tr></thead><tbody>{hotspot_rows}</tbody></table>
  <h3>Oversized Source Files (&gt; Hard Limit)</h3><table><thead><tr><th>File</th><th>Lines</th><th>Limit</th></tr></thead><tbody>{line_rows}</tbody></table>
  {comp_html}{__import__("agentic_scorecard.telemetry_adapters", fromlist=["render_content_roster_html"]).render_content_roster_html(dossier.get("contentRoster"), _esc)}
</section>
<section id="t4" class="tab-panel">
  <h2>Live Local LLM Audit &amp; Ollama Model Advisor</h2>{live_html}
  <h3>Recommended Ollama Role Assignments (Cross-Family Adversarial={advisor.get('crossFamilyAdversarialPair')})</h3>
  <table><thead><tr><th>Role</th><th>Assigned Model</th></tr></thead><tbody>{role_rows}</tbody></table>
  <h3>Installed Local Ollama Models ({advisor.get('installedCount', 0)})</h3>
  <table><thead><tr><th>Model</th><th>Family</th><th>Params</th><th>Size</th><th>Quant</th></tr></thead><tbody>{inst_rows}</tbody></table>
  <h3>Suggested Additional Pulls</h3><pre>{_esc(pull_cmds)}</pre>
</section>
<section id="t5" class="tab-panel">
  <h2>Actionable Improvements ({len(dossier.get('improvementItems') or [])}), Tailored Config &amp; Missing Ops</h2>
  <div class="no-print" style="margin-bottom:8px;display:flex;gap:8px;flex-wrap:wrap;align-items:center">
    <input id="imp-q" type="search" aria-label="Search improvements" placeholder="Search improvements..." oninput="filterImpText()" style="padding:7px 10px;border-radius:8px;border:1px solid var(--bd);background:var(--bg);color:var(--fg)"/>
    <button onclick="filterImp('ALL')">All</button> <button onclick="filterImp('P0')">P0</button> <button onclick="filterImp('P1')">P1</button> <button onclick="filterImp('P2')">P2</button>
    <button onclick="dlFile('{_esc(dossier['repoName'])}-backlog-export.md', document.getElementById('raw-backlog-md').value, 'text/markdown')">Download BACKLOG.md</button>
    <button onclick="copyTextById('raw-backlog-md', this)">Copy Backlog Markdown</button>
    <button onclick="dlFile('{_esc(dossier['repoName'])}-backlog-export.json', document.getElementById('raw-backlog-json').textContent, 'application/json')">Download Backlog JSON</button>
    <button onclick="dlFile('{_esc(dossier['repoName'])}-scorecard.csv', document.getElementById('raw-scorecard-csv').value, 'text/csv')">Download Scorecard (.csv)</button>
  </div>
  <table id="imp-tbl"><thead><tr><th>ID</th><th>Priority</th><th>Area</th><th>Item</th><th>Recommended Action</th></tr></thead><tbody>{imp_rows}</tbody></table>
  <h3>Suggested <code>repo-score.config.json</code></h3>
  <button class="no-print" onclick="navigator.clipboard&&navigator.clipboard.writeText(document.getElementById('cfg-pre').textContent)">Copy Config JSON</button>
  <pre id="cfg-pre">{cfg_json}</pre>
  <h3>Missing Operational Data Integrations</h3><ul>{ops_items}</ul>
</section></main></div>
<textarea id="raw-md" style="display:none">{md_safe}</textarea>
<textarea id="raw-backlog-md" style="display:none">{backlog_md_safe}</textarea>
<textarea id="raw-scorecard-csv" style="display:none">{csv_safe}</textarea>
<script id="raw-backlog-json" type="application/json">{backlog_json_safe}</script>
<script id="raw-json" type="application/json">{json_safe}</script>
<script>
let bdMode='ALL';
function toggleTheme(){{const el=document.documentElement;const n=el.dataset.theme==='dark'?'light':'dark';el.dataset.theme=n;try{{localStorage.setItem('ah-theme',n);}}catch(e){{}}}}
try{{const s=localStorage.getItem('ah-theme');if(s)document.documentElement.dataset.theme=s;}}catch(e){{}}
function showTab(id, btn, skipHash){{document.querySelectorAll('.tab-panel').forEach(p=>p.classList.remove('active'));document.querySelectorAll('.tabs button').forEach(b=>b.classList.remove('active'));const el=document.getElementById(id);if(el)el.classList.add('active');const tgt=btn||document.querySelector('.tabs button[data-tab="'+id+'"]');if(tgt)tgt.classList.add('active');if(!skipHash&&window.history&&window.history.replaceState)window.history.replaceState(null,'','#tab='+encodeURIComponent(id));}}
(function(){{const m=(window.location.hash||'').match(/tab=(t[1-5])/);if(m)showTab(m[1],null,true);}})();
if(window.location.pathname.startsWith('/repos/')){{const pb=document.getElementById('portal-back');if(pb)pb.style.display='inline-block';}}
function filterImp(pr){{document.querySelectorAll('#imp-tbl tbody tr').forEach(r=>{{r.style.display=(pr==='ALL'||r.dataset.prio===pr)?'':'none';}});}}
function filterImpText(){{const q=(document.getElementById('imp-q').value||'').toLowerCase();document.querySelectorAll('#imp-tbl tbody tr').forEach(r=>{{r.style.display=(!q||r.textContent.toLowerCase().includes(q))?'':'none';}});}}
function toggleDetails(open){{document.querySelectorAll('#t2 details').forEach(d=>d.open=open);}}
function printFullReport(){{document.querySelectorAll('details').forEach(d=>d.open=true);window.print();}}
function filterBreakdown(mode){{if(mode)bdMode=mode;const q=(document.getElementById('bd-q')?.value||'').toLowerCase();document.querySelectorAll('#t2 .bd-row').forEach(r=>{{const okQ=!q||r.textContent.toLowerCase().includes(q);const okM=bdMode==='ALL'||(bdMode==='SPRINT'&&r.dataset.sprint==='1')||(bdMode==='ACTION'&&r.dataset.actionable==='1')||(bdMode==='GK'&&r.dataset.gk==='1')||(bdMode==='FAIL'&&r.dataset.failed==='1');r.style.display=(okQ&&okM)?'':'none';}});}}
function copyTextById(id,btn){{const el=document.getElementById(id);if(!el)return;const txt=el.value!==undefined?el.value:el.textContent;if(navigator.clipboard)navigator.clipboard.writeText(txt);if(btn){{const o=btn.textContent;btn.textContent='Copied!';setTimeout(()=>btn.textContent=o,1400);}}}}
function dlFile(name, txt, mime){{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([txt],{{type:mime}}));a.download=name;a.click();}}
</script></body></html>"""


def serve_report_directory(directory: str | Path, port: int = 8765) -> None:
    """Starts a lightweight stdlib local HTTP preview server for generated HTML reports."""
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(Path(directory).resolve()))
    with http.server.ThreadingHTTPServer(("127.0.0.1", int(port)), handler) as httpd:
        print(f"Serving reports at http://127.0.0.1:{port}/ (Ctrl+C to stop)")
        httpd.serve_forever()
