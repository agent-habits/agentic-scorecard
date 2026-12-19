/**
 * Static Documentation & Adoption Portal Generator (`docs/site/index.html`).
 *
 * Generates a 100% static, zero-CDN, GitHub Pages-ready documentation website
 * explaining how external projects adopt `@agent-habits/agentic-scorecard`, how the
 * 4-level hierarchy and 9 core disciplines work, how to register operational data,
 * and how versioned schema migration preserves longitudinal comparability.
 */

import fs from 'node:fs';
import path from 'node:path';
import { renderSiteBreakdownSection } from './site-breakdown-helper.mjs';
import { renderAgentHabitsReviewSection } from './site-agent-habits-section.mjs';

function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

export function generateStaticDocumentationSite(report, targetSiteDir) {
  const { summary, versionMetadata, connectedEvidenceTracks } = report;

  const trackRows = (connectedEvidenceTracks || [])
    .map(
      (g) => `
      <tr>
        <td><code>${escapeHtml(g.disciplineId)}</code></td>
        <td>${escapeHtml(g.title)}</td>
        <td>${g.isSplitTrack ? 'Split (Internal Repo + External Ops)': 'Internal Repo Only'}</td>
        <td>${g.internalRepoScore !== null ? `${g.internalRepoScore.toFixed(2)} / 10`: '—'}</td>
        <td>${g.externalOperationalScore !== null ? `${g.externalOperationalScore.toFixed(2)} / 10`: '—'}</td>
        <td><strong>${g.combinedGroupingScore.toFixed(2)} / 10</strong></td>
      </tr>`
    )
    .join('');

  const html = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Agentic Scorecard — Precision Rubric Governance &amp; Posture Telemetry</title>
  <style>
   :root {
      --bg: #090b0e;
      --rail: #0c0f14;
      --surface: #0f1318;
      --surface-alt: #151a22;
      --border: #222933;
      --text: #e6edf3;
      --muted: #8b949e;
      --accent: #2dd4bf;
      --emerald: #3fb950;
      --glow: radial-gradient(900px 260px at 45% -40px, rgba(45, 212, 191, .10), transparent 70%);
    }
    [data-theme="light"] {
      --bg: #f6f8fa;
      --rail: #ffffff;
      --surface: #ffffff;
      --surface-alt: #f0f3f6;
      --border: #d0d7de;
      --text: #1f2328;
      --muted: #57606a;
      --accent: #0f766e;
      --emerald: #1a7f37;
      --glow: radial-gradient(900px 260px at 45% -40px, rgba(15, 118, 110, .07), transparent 70%);
    }
   :focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, system-ui, sans-serif;
      background: var(--bg);
      background-image: var(--glow);
      background-attachment: fixed;
      color: var(--text);
      line-height: 1.55;
      font-size: 13.5px;
    }
    .container { max-width: 1320px; margin: 0 auto; padding: 18px 22px 48px; }
    .hero {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 18px 20px;
      margin-bottom: 16px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 1.25rem;
    }
    .hero h1 { margin: 0.25rem 0 0.45rem; font-size: 1.65rem; letter-spacing: -.02em; }
    .badge-row { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 0.5rem; }
    .pill {
      display: inline-flex; align-items: center;
      padding: 2px 9px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 700;
      background: rgba(45, 212, 191, .12);
      color: var(--accent);
      border: 1px solid rgba(45, 212, 191, .3);
    }
    .pill-blue { background: rgba(63, 185, 80, .13); color: var(--emerald); border-color: rgba(63, 185, 80, .28); }
    .score-card {
      background: var(--surface-alt);
      border: 1px solid var(--border);
      border-left: 3px solid var(--accent);
      border-radius: 9px;
      padding: 14px 18px;
      text-align: right;
    }
    .score-card .big { font-size: 2rem; font-weight: 800; color: var(--accent); font-variant-numeric: tabular-nums; }
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px 18px;
      margin-bottom: 14px;
    }
    .card h2 { margin-top: 0; color: var(--accent); font-size: 1.15rem; }
    .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 1.1rem; }
    pre {
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 12px;
      overflow-x: auto;
      font-size: 12px;
      color: var(--text);
    }
    table { width: 100%; border-collapse: collapse; margin-top: 0.75rem; font-size: 12.5px; }
    th, td { border-bottom: 1px solid var(--border); padding: 8px 10px; text-align: left; }
    th { background: var(--surface-alt); color: var(--muted); }
    a { color: var(--accent); text-decoration: none; }
    a:hover { text-decoration: underline; }
    nav.cmdbar { position: sticky; top: 0; z-index: 30; height: 52px; background: color-mix(in srgb, var(--rail) 88%, transparent); backdrop-filter: blur(10px); border-bottom: 1px solid var(--border); padding: 0 22px; display: flex; justify-content: space-between; align-items: center; gap: 12px; }
    nav.cmdbar .links { display: flex; flex-wrap: wrap; gap: 14px; font-weight: 600; font-size: 12.5px; align-items: center; }
    .btn-toggle { background: var(--surface-alt); color: var(--text); border: 1px solid var(--border); border-radius: 7px; padding: 6px 11px; cursor: pointer; font-weight: 600; font-size: 12px; }
    .btn-pri { background: #0f766e; color: #fff; border-color: transparent; }
    details.site-bd-det { border: 1px solid var(--border); border-radius: 8px; padding: 0.75rem; margin-top: 0.75rem; background: var(--surface-alt); }
    @media print { nav.cmdbar, .no-print { display: none !important; } body { background: #fff; color: #111; } .card, .hero, details.site-bd-det { border-color: #ccc; background: #fff; color: #111; } }
  </style>
</head>
<body>
  <nav class="cmdbar" role="navigation" aria-label="Site navigation and theme controls">
    <div class="links">
      <img src="../assets/brand/agentic-scorecard-mark.svg" alt="Agentic Scorecard Emblem" width="26" height="26" />
      <strong style="color:var(--text)">Agentic Scorecard</strong>
      <a href="#adopt-heading">Quickstart</a>
      <a href="#download-heading">Offline &amp; Bundles</a>
      <a href="#disciplines-heading">Scorecard</a>
      <a href="#agent-habits-heading">7 Agent Habits</a>
      <a href="#version-heading">Schemas</a>
    </div>
    <div style="display:flex;gap:8px;align-items:center">
      <button class="btn-toggle" onclick="toggleTheme()" aria-label="Toggle dark and light theme">◐ Theme</button>
      <button class="btn-toggle btn-pri" onclick="printSiteFull()">Print / PDF</button>
    </div>
  </nav>
  <div class="container">
    <header class="hero" role="banner">
      <div>
        <div class="badge-row" style="align-items: center;">
          <img src="../assets/brand/agentic-scorecard-mark.svg" alt="Agentic Scorecard Emblem" width="32" height="32" />
          <a href="https://agent-habits.github.io" target="_blank" rel="noopener" aria-label="Practices Agent Habits"><img src="../assets/badges/practices-agent-habits.svg" alt="Practices Agent Habits" height="24" /></a>
          <span class="pill">Agent Habits Ecosystem</span>
          <span class="pill pill-blue">Schema v${escapeHtml(versionMetadata?.frameworkSchemaVersion || '1.2.0')}</span>
          <span class="pill pill-blue">Rubric Fingerprint: ${escapeHtml(versionMetadata?.rubricFingerprint || 'verified')}</span>
        </div>
        <h1>Agentic Scorecard <span style="font-size:0.95rem;font-weight:500;color:var(--muted);">(@agent-habits/agentic-scorecard)</span></h1>
        <p style="color: var(--muted); max-width: 680px; margin: 0 0 0.5rem 0;">
          A 4-level hierarchical governance and scoring framework (<strong>Disciplines &rarr; Domains &rarr; Categories &rarr; Criteria</strong>) enabling <strong>Human-Above-the-Loop</strong> oversight across software, AI agents, games, writing, art, science, and operations.
        </p>
        <p style="font-size: 0.85rem; color: var(--muted); margin: 0;">
          Part of the <a href="https://agent-habits.github.io" target="_blank" rel="noopener"><strong>Agent Habits (agent-habits.github.io)</strong></a> family &bull; Created by <a href="https://inbarrose.com" target="_blank" rel="noopener"><strong>Inbar Rose (inbarrose.com)</strong></a> &bull; Open-source governance tooling for agentic software engineering.
        </p>
      </div>
      <div class="score-card" aria-label="Live Reference Self-Score">
        <div class="big">${summary.finalScore.toFixed(2)} / 10.00</div>
        <div>${summary.normalizedPercentage.toFixed(1)}% &mdash; <strong>${escapeHtml(summary.tierLabel)}</strong></div>
        <div style="font-size: 0.8rem; color: var(--muted);">Self-Scored across ${summary.totalDisciplines} Disciplines &amp; ${summary.totalCriteria} Criteria</div>
      </div>
    </header>

    <main role="main">
      <section class="card" aria-labelledby="adopt-heading">
        <h2 id="adopt-heading">1. Bring Agentic Scorecard Into Your Own Project (60-Second Adoption)</h2>
        <h3>Run Locally Without Package Managers</h3>
        <pre><code># From inside /path/to/your-repo (PowerShell or POSIX):
&amp; &lt;path-to-agentic-scorecard&gt;/src/scripts/run-local.ps1 -Live -Serve

# Or launch the standalone Python Command Center &amp; 5-tab report directly:
PYTHONPATH=src/python python -m agentic_scorecard --target /path/to/your-repo --feedback-report --serve-self</code></pre>
        <div class="grid-2">
          <div>
            <h3>A. Run Any of the 4 Canonical Routines</h3>
            <pre><code># 1. ONCE: Point-in-time evaluation
node src/node/bin/agentic-scorecard.mjs --target /path/to/repo --mode once --profile standard

# 2. PERIODIC: Daily/Weekly trend snapshot
node src/node/bin/agentic-scorecard.mjs --target /path/to/repo --mode periodic --cadence weekly

# 3. PR-DIFF: Pull Request regression &amp; collateral gate
node src/node/bin/agentic-scorecard.mjs --target /path/to/repo --mode pr-diff --check

# 4. TICKET-INTENT: Verify PR against ticket brief
node src/node/bin/agentic-scorecard.mjs --target . --mode ticket-intent --ticket TASK-21 --check</code></pre>
          </div>
          <div>
            <h3>B. Customize Per-Repo &amp; Per-Module (agentic-scorecard.config.json)</h3>
            <pre><code>{
  "schemaVersion": "1.2.0",
  "customConfigVersion": "1.0.0",
  "extends": "standard",
  "minimumPassScore": 8.5,
  "ownerDocsToFollow": ["AGENTS.md", "docs/ARCHITECTURE.md"],
  "moduleScopes": [
    {
      "id": "src/node/core",
      "path": "src/node/core",
      "maxFileLines": 320,
      "customInstructions": "Pure deterministic domain modules."
    }
  ]
}</code></pre>
          </div>
        </div>
      </section>

      <section class="card" aria-labelledby="download-heading">
        <h2 id="download-heading">2. Zero-Dependency Setup, Action Workflows &amp; On-Demand Offline Bundles</h2>
        <p style="color: var(--muted); margin-top: 0;">
          Run <code>Agentic Scorecard</code> directly from a repository clone (zero third-party runtime dependencies in Python &ge; 3.9 or Node &ge; 18), connect our <strong>GitHub Composite Action</strong> (<code>action.yml</code>), or generate a custom SHA-256 verified <strong>Air-Gapped Offline Kit (.zip)</strong> on demand (public npm &amp; PyPI packages: <strong>Coming Soon</strong>):
        </p>
        <div class="grid-2">
          <div>
            <h3>A. Run from Clone, Editable Install, GitHub Action, or Bundle Export</h3>
            <pre><code># 1. Primary Python CLI from repository clone (0 external deps)
git clone https://github.com/agent-habits/agentic-scorecard.git
PYTHONPATH=agentic-scorecard/src/python python -m agentic_scorecard --target . --feedback-report

# 2. Editable local Python install (or Companion Node CLI)
pip install -e ./agentic-scorecard
agentic-scorecard --target . --profile standard
node agentic-scorecard/src/node/bin/agentic-scorecard.mjs --target . --mode once --profile standard

# 3. GitHub Composite Action (.github/workflows/score.yml)
# uses: agent-habits/agentic-scorecard@v1

# 4. Export Agent Instruction Kit (.agents/, AGENTS.md, config) into any repo
node agentic-scorecard/src/node/bin/agentic-scorecard.mjs --export-bundle /path/to/your-repo</code></pre>
          </div>
          <div>
            <h3>B. On-Demand Offline Kit (.zip) &amp; Downloadable Bundles</h3>
            <pre><code># Generate custom air-gapped .zip into .repo-scoring/exports/
python -m agentic_scorecard --export-zip --zip-tier standard --zip-disciplines agent-habits,security</code></pre>
            <ul>
              <li><a href="downloads/AGENTIC_SCORECARD_INSTRUCTIONS_BUNDLE.md" download><strong>Download Master Agent Instruction Set (.md)</strong></a> &mdash; Single-file bundle containing <code>SKILL.md</code>, <code>agentic-scorecard-governance.md</code>, <code>AGENTS.template.md</code>, and starter configs.</li>
              <li><a href="downloads/agentic-scorecard-instructions-bundle.json" download><strong>Download Machine-Readable Bundle (.json)</strong></a> &mdash; Complete JSON payload for automated agent ingestion.</li>
              <li><a href="downloads/install-agentic-scorecard.sh" download><strong>Download POSIX Bootstrapper (install-agentic-scorecard.sh)</strong></a></li>
              <li><a href="downloads/install-agentic-scorecard.ps1" download><strong>Download PowerShell Bootstrapper (install-agentic-scorecard.ps1)</strong></a></li>
            </ul>
            <p style="font-size: 0.85rem; color: var(--muted);">
              Command Center UI (<code>--serve-portal .</code>) also serves configurable <code>/api/export-zip</code> archives under the Integrations Hub without storing binary archives in git.
            </p>
          </div>
        </div>
      </section>

${renderSiteBreakdownSection(report)}

      <section class="card" aria-labelledby="tracks-heading">
        <h2 id="tracks-heading">3. Dual-Track Evidence: Internal Repo vs. External Operational Data</h2>
        <p style="color: var(--muted); margin-top: 0;">
          Every atomic Criterion is strictly either <code>internal-repo</code> (verified locally in milliseconds) or <code>external-operational</code> (registered via <code>docs/templates/operational/</code> for Ticket APIs, CI Test Telemetry, APM/FinOps Billing, Custom JS/MCP Providers, or Human Operational Attestations), connected by the shared Discipline groupings below:
        </p>
        <table>
          <thead>
            <tr><th>Discipline ID</th><th>Title</th><th>Track Topology</th><th>Internal Repo Score</th><th>External Operational Score</th><th>Connected Score</th></tr>
          </thead>
          <tbody>
            ${trackRows}
          </tbody>
        </table>
      </section>

      <section class="card" aria-labelledby="version-heading">
        <h2 id="version-heading">4. Versioned Scoring Schemas, Instruction Fingerprinting &amp; Migration</h2>
        <p style="color: var(--muted); margin-top: 0;">
          Every report embeds deterministic SHA-256 fingerprints of both the <strong>Framework Rubric Schema</strong> (<code>${escapeHtml(versionMetadata?.rubricFingerprint || '')}</code>) and the <strong>Repo Owner's Custom Instructions</strong> (<code>${escapeHtml(versionMetadata?.customInstructionsFingerprint || '')}</code>). When comparing scores across versions, <code>trend-analyzer.mjs</code> distinguishes rubric/instruction changes from code regressions, and <code>--migrate &lt;file&gt;</code> upgrades legacy v1.0.0/v1.1.0 configs automatically.
        </p>
      </section>
${renderAgentHabitsReviewSection(report, escapeHtml)}
    </main>
  </div>
  <script>
    let siteBdMode = 'ALL';
    function toggleTheme() { const el = document.documentElement; const n = el.dataset.theme === 'light' ? 'dark' : 'light'; el.dataset.theme = n; try { localStorage.setItem('ah-site-theme', n); } catch (e) {} }
    try { const s = localStorage.getItem('ah-site-theme'); if (s) document.documentElement.dataset.theme = s; } catch (e) {}
    function toggleSiteDetails(open) { document.querySelectorAll('.site-bd-det').forEach(d => { d.open = open; }); }
    function printSiteFull() { toggleSiteDetails(true); window.print(); }
    function filterSiteBd(mode) { if (mode) siteBdMode = mode; const q = (document.getElementById('disc-filter')?.value || '').toLowerCase(); document.querySelectorAll('#disc-table tbody tr').forEach(r => { r.style.display = (!q || r.textContent.toLowerCase().includes(q)) ? '': 'none'; }); document.querySelectorAll('.site-bd-row').forEach(r => { const okQ = !q || r.textContent.toLowerCase().includes(q); const okM = siteBdMode === 'ALL' || (siteBdMode === 'ACT' && r.dataset.act === '1'); r.style.display = (okQ && okM) ? '': 'none'; }); }
    function dlSiteFile(name, txt, mime) { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([txt], { type: mime })); a.download = name; a.click(); }
    function copySiteId(id, btn) { const txt = document.getElementById(id)?.value || ''; if (navigator.clipboard) navigator.clipboard.writeText(txt); if (btn) { const o = btn.textContent; btn.textContent = 'Copied!'; setTimeout(() => { btn.textContent = o; }, 1400); } }
  </script>
</body>
</html>\n`;

  if (targetSiteDir) {
    fs.mkdirSync(targetSiteDir, { recursive: true });
    fs.writeFileSync(path.join(targetSiteDir, 'index.html'), html, 'utf8');
  }
  return html;
}
