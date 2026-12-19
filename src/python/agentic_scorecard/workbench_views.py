"""Modular Ox-Security-Inspired Posture Workbench Views (Rubrics & Config Studio + CI & Integrations Hub)."""
from __future__ import annotations

import html
from typing import Any, Dict, List


def _esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""), quote=True)


def render_rubric_studio_view(dossiers: List[Dict[str, Any]]) -> str:
    """Renders `#view-rubrics`: interactive policy dials, discipline toggles, criterion drilldown & code diff viewer."""
    repo_opts = "".join(f"<option value='{_esc(d['repoName'])}'>{_esc(d['repoName'])}</option>" for d in dossiers)
    first_repo = _esc(dossiers[0]["repoName"]) if dossiers else ""
    return f"""
<section id="view-rubrics" class="view" aria-label="Rubrics and policy configuration studio">
  <div class="view-hdr">
    <div>
      <h1>Rubrics, Policy &amp; Posture Studio</h1>
      <p>Inspect all 20 disciplines &amp; 149 criteria, toggle auto-detected checks, edit config dials, inspect suggested diffs, and rescan.</p>
    </div>
    <div class="btn-group">
      <select id="wb-repo-sel" aria-label="Target repository for policy editing" onchange="loadRubricStudio(this.value)">{repo_opts}</select>
      <button class="btn xs ghost" onclick="loadRubricStudio()">Reload</button>
      <button class="btn xs ghost" onclick="saveRepoConfig(false, this)">Save Config</button>
      <button class="btn xs" onclick="saveRepoConfig(true, this)">Save &amp; Rescan</button>
    </div>
  </div>
  <div class="panel">
    <div class="panel-hdr"><h3>Evaluation Policy &amp; Threshold Dials</h3><span id="wb-cfg-path" class="pill mut">agentic-scorecard.config.json</span></div>
    <div class="workbench-bar">
      <label class="wb-field"><span>Tier Depth</span>
        <select id="wb-profile" aria-label="Tier depth">
          <option value="lite">Lite (9)</option>
          <option value="standard">Standard (46)</option>
          <option value="comprehensive" selected>Comprehensive (83)</option>
          <option value="full-catalog">Full Catalog (149)</option>
        </select>
      </label>
      <label class="wb-field"><span>Audit Strictness</span>
        <select id="wb-strict" aria-label="Audit strictness">
          <option value="strict" selected>Strict Calibration</option>
          <option value="balanced">Balanced</option>
          <option value="lenient">Lenient</option>
        </select>
      </label>
      <label class="wb-field"><span>Planning Scope</span>
        <select id="wb-horizon" aria-label="Planning scope">
          <option value="inc" selected>Incremental</option>
          <option value="cons">Conservative</option>
          <option value="sprint">Sprint Roadmap</option>
          <option value="star">North Star</option>
        </select>
      </label>
      <label class="wb-field"><span>Min Pass Score</span>
        <input id="wb-min-score" type="number" step="0.1" min="1" max="10" value="6.5" aria-label="Minimum pass score"/>
      </label>
      <label class="wb-field"><span>Max Module Lines</span>
        <input id="wb-max-lines" type="number" step="10" min="100" max="1000" value="350" aria-label="Max module lines"/>
      </label>
      <label class="wb-check"><input id="wb-autodetect" type="checkbox" checked/> <span>Auto-Detected Rules</span></label>
      <label class="wb-check"><input id="wb-block-reg" type="checkbox" checked/> <span>Block Regressions</span></label>
    </div>
    <div id="wb-arch-tags" class="chips" style="margin-top:8px"></div>
  </div>
  <div class="workbench-grid">
    <div class="panel" style="margin:0">
      <div class="panel-hdr">
        <h3>Disciplines &amp; Criteria Catalog (<span id="wb-crit-cnt">149</span>)</h3>
        <input id="wb-search" type="search" placeholder="Search discipline or criterion..." aria-label="Search rubric catalog" oninput="filterRubricCatalog()"/>
      </div>
      <div id="wb-rubric-list" class="wb-list"><div class="muted">Loading rubric catalog for <code>{first_repo}</code>...</div></div>
    </div>
    <div class="panel" style="margin:0">
      <div class="panel-hdr">
        <h3>Suggested Code / Config Diff</h3>
        <button class="btn xs ghost" onclick="copyWbDiff()">Copy Patch</button>
      </div>
      <div id="wb-diff-meta" class="muted" style="font-size:12px;margin-bottom:8px">Select any criterion on the left to inspect its remediation diff and toggle rule status.</div>
      <pre id="wb-diff-box" class="diff-box">--- a/agentic-scorecard.config.json
+++ b/agentic-scorecard.config.json
+  "minimumPassScore": 6.5,
+  "blockOnRegression": true</pre>
    </div>
  </div>
</section>"""


def render_integrations_hub_view(dossiers: List[Dict[str, Any]]) -> str:
    """Renders `#view-integrations`: CI, LLM, On-Prem Offline Markdown ZIP & Working Local Operational Adapters."""
    repo_opts = "".join(f"<option value='{_esc(d['repoName'])}'>{_esc(d['repoName'])}</option>" for d in dossiers)
    return f"""
<section id="view-integrations" class="view" aria-label="CI, config, LLM and operational integrations">
  <div class="view-hdr">
    <div>
      <h1>CI, Config &amp; Operational Integrations</h1>
      <p>Manage CI gates, local LLM providers, air-gapped Markdown bundles, and local JSON operational telemetry adapters.</p>
    </div>
    <div class="btn-group">
      <select id="int-repo-sel" aria-label="Repository for integrations" onchange="loadIntegrationsHub(this.value)">{repo_opts}</select>
      <button class="btn xs" onclick="downloadOfflineZip()">Download Offline Markdown Kit (.zip)</button>
    </div>
  </div>
  <div class="panel">
    <div class="panel-hdr"><h3>Air-Gapped On-Premises Enterprise Pack (.zip)</h3><span class="pill ok">ON-DEMAND &bull; ZERO DEPS</span></div>
    <p class="muted" style="margin:0 0 10px">Generate an on-demand SHA-256 verified <code>.zip</code> payload bundling only the requested tier, disciplines, <code>.agents/</code> skills, and templates into <code>.repo-scoring/exports/</code>.</p>
    <div class="workbench-bar" style="margin-bottom:10px">
      <label class="wb-field"><span>Bundle Tier</span>
        <select id="zip-tier" aria-label="Offline bundle tier">
          <option value="full-catalog" selected>Full Catalog (20 / 149)</option>
          <option value="comprehensive">Comprehensive (9 / 83)</option>
          <option value="standard">Standard (9 / 46)</option>
          <option value="lite">Lite (9 / 9)</option>
        </select>
      </label>
      <label class="wb-field"><span>Disciplines Filter (optional)</span>
        <input id="zip-disciplines" type="text" placeholder="e.g. agent-habits,security" aria-label="Optional comma-separated discipline filter"/>
      </label>
      <label class="wb-check"><input id="zip-inc-agents" type="checkbox" checked/> <span>.agents/ Skills</span></label>
      <label class="wb-check"><input id="zip-inc-templates" type="checkbox" checked/> <span>Templates</span></label>
      <label class="wb-check"><input id="zip-inc-docs" type="checkbox" checked/> <span>Reference Docs</span></label>
    </div>
    <div class="btn-group">
      <button class="btn xs" onclick="downloadOfflineZip()">Download Configured .zip Bundle</button>
      <code style="font-size:11.5px">python -m agentic_scorecard --export-zip --zip-tier standard --zip-disciplines agent-habits,security</code>
    </div>
  </div>
  <div id="int-cards" class="stub-grid"><div class="muted">Loading integrations matrix...</div></div>
</section>"""
