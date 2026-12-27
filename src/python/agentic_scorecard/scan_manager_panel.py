"""Legacy Command Center Scan Manager HTML panel renderer."""

from __future__ import annotations

import html
from typing import Any, Dict, List


def render_scan_manager_panel_html(dossiers: List[Dict[str, Any]]) -> str:
    """Renders the jargon-free Directory Registration & Local Ollama Scan Manager panel."""
    esc = lambda v: html.escape(str(v or ""), quote=True)
    repo_opts = "".join(f'<option value="{esc(d["repoName"])}">{esc(d["repoName"])}</option>' for d in dossiers)
    chips = "".join(
        f'<span class="ws-chip" data-ws="{esc(d["repoName"])}"><code>{esc(d["repoName"])}</code>'
        f'<button type="button" class="ws-rm" title="Remove from session" aria-label="Remove {esc(d["repoName"])}" '
        f'onclick="removeWorkspaceDir(\'{esc(d["repoName"])}\', this)">×</button></span>'
        for d in dossiers
    )
    return f"""
<div class="panel" id="scan-manager-panel" aria-label="Directory and Local Ollama Scan Manager">
  <div class="panel-hdr">
    <h3>Target Directory &amp; Local Ollama Scan Manager</h3>
    <span id="ollama-status-pill" class="pill mut">Ollama: Not Checked</span>
  </div>
  <div class="scan-bar">
    <input id="ws-path-input" type="text" aria-label="Target repository directory path" placeholder="Enter local directory path to add and scan..."/>
    <button id="btn-add-ws" type="button" class="btn xs" onclick="addWorkspaceDir(this)">+ Add Directory</button>
    <button id="btn-check-ollama" type="button" class="btn xs ghost" onclick="checkOllamaModels(this)">Check Ollama Models</button>
  </div>
  <div id="ws-chip-list" class="ws-chips">{chips}</div>
  <div class="scan-grid">
    <div class="scan-field"><label for="scan-repo-sel">Target Workspace</label><select id="scan-repo-sel">{repo_opts}</select></div>
    <div class="scan-field"><label for="scan-profile">Depth Profile</label><select id="scan-profile"><option value="comprehensive" selected>comprehensive</option><option value="standard">standard</option><option value="lite">lite</option><option value="full-catalog">full-catalog</option></select></div>
    <div class="scan-field"><label for="scan-mode">Execution Mode</label><select id="scan-mode"><option value="static" selected>Static Fast ($0)</option><option value="live-ollama">Live Local Ollama</option></select></div>
    <div class="scan-field"><label for="scan-batches">Batch Budget</label><select id="scan-batches"><option value="4" selected>4 batches</option><option value="2">2 batches</option><option value="8">8 batches</option><option value="all">Full Repo (all)</option></select></div>
    <div class="scan-field"><label for="scan-ollama-url">Ollama Endpoint</label><input id="scan-ollama-url" type="text" value="http://127.0.0.1:11434" aria-label="Ollama base URL"/></div>
    <div class="scan-field"><label for="scan-primary-model">Chair Model</label><select id="scan-primary-model"><option value="">Auto (.env / Recommended)</option><option value="qwen2.5-coder:14b">qwen2.5-coder:14b</option><option value="qwen2.5-coder:7b">qwen2.5-coder:7b</option></select></div>
    <div class="scan-field"><label for="scan-adv-model">Prosecutor Model</label><select id="scan-adv-model"><option value="">Auto (Cross-Family)</option><option value="gemma4:latest">gemma4:latest</option><option value="deepseek-r1:8b">deepseek-r1:8b</option></select></div>
    <div class="scan-field scan-go"><label>&nbsp;</label><button id="btn-launch-scan" type="button" class="btn" onclick="launchManagedScan(this)">▶ Launch Scan</button></div>
  </div>
  <div id="scan-job-status" class="scan-status muted mono" aria-live="polite">Ready to register any local directory and trigger a Static or Live Ollama scan.</div>
</div>"""
