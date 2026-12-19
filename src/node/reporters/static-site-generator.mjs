/**
 * Static Documentation & Adoption Landing Page Generator (`docs/site/index.html`).
 *
 * Uses "The Standard" editorial visual system from https://agent-habits.github.io/
 * (warm paper, ink, regal seal, Scotch double rules, Source Serif 4 + IBM Plex).
 * Presents Agentic Scorecard as documentation + local portal showcase + interactive
 * 20-discipline / 149-criterion catalog — NOT a self-scoring report dump.
 */

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { RubricStore } from '../core/rubric-store.mjs';
import { renderAgentHabitsReviewSection } from './site-agent-habits-section.mjs';
import { renderPortalShowcaseSection, renderRubricCatalogSection } from './site-rubric-explorer-helper.mjs';
import { renderStandardSiteStyles } from './site-standard-styles.mjs';

const REPO_URL = 'https://github.com/agent-habits/agentic-scorecard';
const WIKI_URL = `${REPO_URL}/blob/main/docs/wiki`;
const MODULE_DIR = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(MODULE_DIR, '../../..');

function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function renderEmblemSvg(size = 28) {
  return `<svg role="img" aria-label="Agentic Scorecard Emblem" width="${size}" height="${size}" viewBox="0 0 100 100" focusable="false" style="flex-shrink:0;color:var(--ink)">
    <polygon points="50,6 84.4,22.57 92.9,59.79 69.09,89.64 30.91,89.64 7.1,59.79 15.6,22.57" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="miter"/>
    <polygon points="50,15 77.36,28.19 84.12,57.78 65.18,81.52 34.82,81.52 15.88,57.78 22.64,28.19" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="miter"/>
    <path d="M 38,35 Q 33,35 33,44 Q 33,49 30.5,50 Q 33,51 33,56 Q 33,65 38,65" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>
    <path d="M 62,35 Q 67,35 67,44 Q 67,49 69.5,50 Q 67,51 67,56 Q 67,65 62,65" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>
    <rect x="41" y="41" width="18" height="18" style="fill: var(--seal)"/>
  </svg>`;
}

function loadFullCatalog(report) {
  try {
    const store = new RubricStore(REPO_ROOT);
    if (store.isHierarchical) {
      return store.loadTierPack('full-catalog');
    }
  } catch {
    // Fall back to report disciplines when invoked in isolated temp fixtures
  }
  return report || { disciplines: [] };
}

export function generateStaticDocumentationSite(report, targetSiteDir) {
  const catalogPack = loadFullCatalog(report);
  const discs = catalogPack?.disciplines || [];
  const totalDomains = discs.reduce((sum, d) => sum + (d.domains || []).length, 0);
  const totalCriteria = discs.reduce(
    (sum, d) => sum + (d.domains || []).reduce((ds, dm) => ds + (dm.categories || []).reduce((cs, c) => cs + (c.criteria || []).length, 0), 0),
    0
  );
  const schemaVer = report?.versionMetadata?.rubricSchemaVersion || '1.2.0';
  const badgeSnippet = '[![Practices Effective Agent Habits](https://agent-habits.github.io/assets/badges/practices-agent-habits.svg)](https://agent-habits.github.io/)';

  const html = `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Agentic Scorecard — Agentic Systems Habits</title>
  <meta name="description" content="A 4-level hierarchical governance and scoring framework grounded in the Seven Habits of Effective Agentic Systems. Zero runtime dependencies." />
  <link rel="icon" href="../assets/brand/agentic-scorecard-mark.svg" type="image/svg+xml" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,500;0,8..60,600;1,8..60,400;1,8..60,500&display=swap" />
  <style>${renderStandardSiteStyles()}</style>
  <script>(function(){document.documentElement.setAttribute('data-theme',localStorage.getItem('theme')||'light');})();</script>
</head>
<body id="top">
  <header class="site-header">
    <div class="header-inner">
      <a href="#top" class="brand-link" aria-label="Agentic Scorecard — home">
        ${renderEmblemSvg(28)}
        <span class="brand-title">Agentic Scorecard</span>
      </a>
      <nav class="desktop-nav" aria-label="Main navigation">
        <a href="#overview" class="nav-link">Overview</a><a href="#portal" class="nav-link">Portal Preview</a><a href="#rubrics" class="nav-link">Rubric Catalog</a><a href="#agent-habits-review" class="nav-link">7 Habits</a><a href="#quickstart" class="nav-link">Quickstart</a><a href="#docs" class="nav-link">Docs</a>
      </nav>
      <div class="header-right">
        <a href="https://agent-habits.github.io/" target="_blank" rel="noopener" class="source-link">Agent Habits <span aria-hidden="true">&nearr;</span></a>
        <a href="${REPO_URL}" target="_blank" rel="noopener" class="source-link">GitHub <span aria-hidden="true">&nearr;</span></a>
        <button id="theme-toggle-btn" type="button" class="icon-btn theme-toggle-btn" aria-label="Toggle dark or light theme">
          <svg class="icon-sun" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="9"></circle><path d="M12 3a9 9 0 0 1 0 18z" fill="currentColor" stroke="none"></path></svg>
          <svg class="icon-moon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="9"></circle><path d="M12 3a9 9 0 0 0 0 18z" fill="currentColor" stroke="none"></path></svg>
        </button>
      </div>
    </div>
  </header>

  <main>
    <section class="title-page">
      <div class="container title-grid">
        <div class="title-meta">
          <span class="kicker">Agent Habits Extension</span>
          <span class="kicker muted">Human-Above-the-Loop</span>
          <span class="kicker muted">Schema v${escapeHtml(schemaVer)} &middot; MIT</span>
        </div>
        <div>
          <h1 class="title">Agentic <em>Scorecard</em></h1>
          <hr class="rule-double title-rule" />
          <p class="title-lead">
            A practical, <strong>zero-dependency governance and scoring framework</strong> that turns the Seven Habits of Effective Agentic Systems into deterministic checks, versioned YAML rubrics, CI pull-request gates, and a local posture workbench.
          </p>
          <div class="title-actions">
            <a href="#quickstart" class="btn btn-primary">Quickstart &darr;</a>
            <a href="#portal" class="btn btn-secondary">Portal Screenshots</a>
            <a href="#rubrics" class="btn btn-secondary">Explore ${totalCriteria} Criteria</a>
            <a href="${REPO_URL}" target="_blank" rel="noopener" class="btn btn-secondary">GitHub &nearr;</a>
          </div>
        </div>
      </div>
      <div class="container">
        <dl class="figures">
          <div class="figure-cell"><dt>YAML Disciplines</dt><dd>${discs.length}</dd></div>
          <div class="figure-cell"><dt>Taxonomy Domains</dt><dd>${totalDomains}</dd></div>
          <div class="figure-cell"><dt>Rubric Criteria</dt><dd>${totalCriteria}</dd></div>
          <div class="figure-cell"><dt>Runtime Dependencies</dt><dd>Zero</dd></div>
        </dl>
      </div>
    </section>

    <section id="overview" class="front-section" aria-labelledby="overview-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 1</span>
          <span class="kicker">How It Works</span>
          <h2 id="overview-heading">Four-Level Hierarchy &amp; Tiered Depth</h2>
          <p>
            When AI coding agents accelerate output, line-by-line PR inspection breaks down. Agentic Scorecard shifts human oversight above the loop with a strict <strong>Discipline &rarr; Domain &rarr; Category &rarr; Criterion</strong> taxonomy scored on a calibrated 1.00&ndash;10.00 scale.
          </p>
        </header>
        <div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr><th>Tier Profile</th><th>Criteria</th><th>Typical Cadence &amp; Scope</th></tr>
              </thead>
              <tbody>
                <tr><td><code>lite</code></td><td><strong>9</strong></td><td>Fast PR-diff structural, hygiene, test, and security gatekeepers (&lt; 1s, $0 tokens).</td></tr>
                <tr><td><code>standard</code></td><td><strong>46</strong></td><td>Balanced single-repository scorecard across 9 core software &amp; agentic disciplines.</td></tr>
                <tr><td><code>comprehensive</code></td><td><strong>83</strong></td><td>Full engineering, UX, product, FinOps, AI agent, and 7-Habit governance audit.</td></tr>
                <tr><td><code>full-catalog</code></td><td><strong>149</strong></td><td>All 20 disciplines / 68 domains including extended game, data/ML, security, and scientific packs.</td></tr>
              </tbody>
            </table>
          </div>
          <div class="ledger">
            <div class="ledger-col">
              <h3><span class="ledger-mark">+</span> What It Provides</h3>
              <ul>
                <li><strong>Deterministic Probes.</strong> Pure Python &ge; 3.9 and Node &ge; 18 standard-library checks with concrete file-path evidence.</li>
                <li><strong>Optional Local LLM Review.</strong> Plug in Ollama, OpenAI-compatible endpoints, or the self-provisioned Docker Compose stack.</li>
                <li><strong>Drift-Safe YAML Rubrics.</strong> Commented single-source rubrics, SHA-256 plan locks, and extensible <code>extension.manifest.yaml</code> hooks.</li>
                <li><strong>Actionable Reports.</strong> Every detractor pairs severity with realistic incremental next steps and backlog export.</li>
              </ul>
            </div>
            <div class="ledger-col">
              <h3><span class="ledger-mark">&minus;</span> Static Site vs. Local Portal</h3>
              <ul>
                <li><strong>This GitHub Pages Site.</strong> Documentation, local portal screenshots, interactive rubric reference, and downloadable agent kits.</li>
                <li><strong>No Live Self-Score Dump.</strong> This page does not host live repository scan scores; run scans against <em>your own</em> repositories.</li>
                <li><strong>Interactive Portal Runs Locally.</strong> Launch <code>--serve-portal</code> or Docker Compose on your machine to browse trends, diffs, and triage actions.</li>
                <li><strong>Privacy First.</strong> All scan reports and SQLite histories stay inside your target repo&rsquo;s git-ignored <code>.repo-scoring/</code> directory.</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </section>

    ${renderPortalShowcaseSection(escapeHtml)}
    ${renderRubricCatalogSection(catalogPack, escapeHtml)}
    ${renderAgentHabitsReviewSection(catalogPack, escapeHtml)}

    <section id="quickstart" class="front-section" aria-labelledby="quickstart-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 5</span>
          <span class="kicker">Adoption</span>
          <h2 id="quickstart-heading">Run on Your Own Repository</h2>
          <p>
            Clone once and run immediately with zero third-party runtime dependencies. Public PyPI and npm registry packages are <strong>Coming Soon</strong> (not yet published).
          </p>
        </header>
        <div>
          <span class="kicker muted" style="margin-bottom:0.45rem">1. Python Primary CLI (Zero Dependencies)</span>
          <pre><code>git clone https://github.com/agent-habits/agentic-scorecard.git
PYTHONPATH=agentic-scorecard/src/python python -m agentic_scorecard --target . --feedback-report

# Or install editable inside any virtualenv:
pip install -e ./agentic-scorecard
agentic-scorecard --target . --profile standard</code></pre>

          <span class="kicker muted" style="margin-bottom:0.45rem">2. Local Web Command Center &amp; 5-Tab Report</span>
          <pre><code>PYTHONPATH=agentic-scorecard/src/python python -m agentic_scorecard --serve-portal /path/to/your-repo --port 8765</code></pre>

          <span class="kicker muted" style="margin-bottom:0.45rem">3. Companion Node.js CLI &amp; GitHub Actions Gate</span>
          <pre><code>node agentic-scorecard/src/node/bin/agentic-scorecard.mjs --target . --mode once --profile standard
# Or drop action.yml / .github/workflows/ci.yml into your repository for PR regression gates.</code></pre>

          <span class="kicker muted" style="margin-bottom:0.45rem">4. Self-Provisioned Docker Compose &amp; Air-Gapped Offline ZIP</span>
          <pre><code># Local Docker stack (bundled Ollama or BYO-LLM with read-only repo mount):
./agentic-scorecard/src/scripts/deploy_local_stack.sh --target /path/to/your-repo --mode bundled-llm

# On-demand SHA-256 verified Markdown &amp; YAML bundle for air-gapped networks:
PYTHONPATH=agentic-scorecard/src/python python -m agentic_scorecard --export-zip --zip-tier standard</code></pre>
        </div>
      </div>
    </section>

    <section id="docs" class="front-section last" aria-labelledby="docs-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 6</span>
          <span class="kicker">Documentation &amp; Ecosystem</span>
          <h2 id="docs-heading">Guides, Downloads &amp; Attribution</h2>
          <p>
            Part of the <a href="https://agent-habits.github.io/" target="_blank" rel="noopener">Agent Habits</a> ecosystem. Created and curated by <a href="https://inbarrose.com" target="_blank" rel="noopener">Inbar Rose</a> under the MIT License.
          </p>
        </header>
        <div>
          <ul class="dl-list" style="margin-bottom:1.75rem">
            <li><a href="${WIKI_URL}/01-Quickstart-and-Adoption-Guide.md" target="_blank" rel="noopener">01 &mdash; Quickstart &amp; Adoption Guide</a><span class="tag-mono">Wiki</span></li>
            <li><a href="${WIKI_URL}/02-Four-Level-Hierarchy-and-Disciplines.md" target="_blank" rel="noopener">02 &mdash; Four-Level Hierarchy &amp; Disciplines</a><span class="tag-mono">Wiki</span></li>
            <li><a href="${WIKI_URL}/03-Scoring-Routines-and-PR-Gating.md" target="_blank" rel="noopener">03 &mdash; Scoring Routines &amp; PR Gating</a><span class="tag-mono">Wiki</span></li>
            <li><a href="${WIKI_URL}/04-Operational-Data-and-Agent-Habits.md" target="_blank" rel="noopener">04 &mdash; Operational Data &amp; Agent Habits</a><span class="tag-mono">Wiki</span></li>
            <li><a href="${WIKI_URL}/05-Version-Schemas-and-Migration-Guide.md" target="_blank" rel="noopener">05 &mdash; Versioned Schemas &amp; Migration</a><span class="tag-mono">Wiki</span></li>
            <li><a href="${WIKI_URL}/06-Packaging-and-Distribution.md" target="_blank" rel="noopener">06 &mdash; Packaging &amp; Distribution (PyPI/npm Coming Soon)</a><span class="tag-mono">Wiki</span></li>
            <li><a href="downloads/AGENTIC_SCORECARD_INSTRUCTIONS_BUNDLE.md" download>Master Agent Instructions Bundle (.md)</a><span class="tag-mono">Download</span></li>
            <li><a href="downloads/agentic-scorecard-instructions-bundle.json" download>Agent Instructions Bundle (.json)</a><span class="tag-mono">Download</span></li>
            <li><a href="downloads/install-agentic-scorecard.sh" download>POSIX Bootstrap Script (.sh)</a><span class="tag-mono">Download</span></li>
            <li><a href="downloads/install-agentic-scorecard.ps1" download>Windows PowerShell Bootstrap Script (.ps1)</a><span class="tag-mono">Download</span></li>
          </ul>
          <div class="badge-block">
            <span class="kicker muted">Official Ecosystem Mark &amp; Badge</span>
            <div class="badge-specimen">
              <img src="../assets/brand/agentic-scorecard-mark.svg" alt="Agentic Scorecard Emblem" width="44" height="44" />
              <img src="../assets/badges/practices-agent-habits.svg" alt="Practices Effective Agent Habits Badge" height="28" />
            </div>
            <div class="code-copy-box">
              <pre><code>${escapeHtml(badgeSnippet)}</code></pre>
              <button id="copy-badge-btn" type="button" class="copy-btn">Copy</button>
            </div>
          </div>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="footer-inner">
      <div class="footer-top">
        <div class="footer-brand">
          <div class="brand-line">
            ${renderEmblemSvg(26)}
            <span class="brand-name">Agentic Scorecard</span>
          </div>
          <p class="brand-tagline">Practical governance, YAML rubrics, and Human-Above-the-Loop posture scoring for agentic repositories.</p>
        </div>
        <div class="footer-links-group">
          <div class="link-col"><span class="col-title">Documentation</span><a href="#overview">How It Works</a><a href="#portal">Portal Preview</a><a href="#rubrics">Rubric Catalog</a><a href="#quickstart">Quickstart</a></div>
          <div class="link-col"><span class="col-title">Agent Habits</span><a href="https://agent-habits.github.io/" target="_blank" rel="noopener">Framework Home &nearr;</a><a href="https://agent-habits.github.io/habits/" target="_blank" rel="noopener">The 7 Habits &nearr;</a><a href="https://agent-habits.github.io/badge/" target="_blank" rel="noopener">Adopt the Badge &nearr;</a><a href="https://agent-habits.github.io/resources/" target="_blank" rel="noopener">Resources &nearr;</a></div>
          <div class="link-col"><span class="col-title">Project</span><a href="${REPO_URL}" target="_blank" rel="noopener">GitHub Repository &nearr;</a><a href="${REPO_URL}/blob/main/LICENSE" target="_blank" rel="noopener">MIT License</a><a href="${REPO_URL}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener">Contributing</a><a href="https://inbarrose.com" target="_blank" rel="noopener">Inbar Rose &nearr;</a></div>
        </div>
      </div>
      <div class="footer-bottom">
        <p class="copyright-text">Part of <a href="https://agent-habits.github.io/" target="_blank" rel="noopener">Agent Habits</a> &middot; Created by <a href="https://inbarrose.com" target="_blank" rel="noopener">Inbar Rose</a> &middot; MIT License</p>
        <span class="kicker">Zero-Dependency Governance Tooling</span>
      </div>
    </div>
  </footer>

  <script>
    (function () {
      var activeTier = 'ALL';
      function applyCatalogFilter() {
        var q = (document.getElementById('disc-filter')?.value || '').toLowerCase().trim();
        document.querySelectorAll('#disc-table tbody tr').forEach(function (tr) {
          var txt = (tr.getAttribute('data-search') || tr.textContent || '').toLowerCase();
          var scope = tr.getAttribute('data-scope') || 'core';
          var isExt = tr.getAttribute('data-ext') === '1';
          var tierOk = activeTier === 'ALL' || (activeTier === 'EXT' ? isExt : scope === activeTier);
          tr.style.display = (tierOk && (!q || txt.indexOf(q) !== -1)) ? '' : 'none';
        });
      }
      window.filterCatalog = applyCatalogFilter;
      window.filterSiteTier = function (tier, btn) {
        activeTier = tier || 'ALL';
        document.querySelectorAll('.btn-filter').forEach(function (b) { b.classList.remove('active'); });
        if (btn) btn.classList.add('active');
        applyCatalogFilter();
      };
      window.filterSiteBd = function (tier) { window.filterSiteTier(tier); };

      var themeBtn = document.getElementById('theme-toggle-btn');
      if (themeBtn) {
        themeBtn.addEventListener('click', function () {
          var next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
          document.documentElement.setAttribute('data-theme', next);
          localStorage.setItem('theme', next);
        });
      }
      var copyBtn = document.getElementById('copy-badge-btn');
      if (copyBtn) {
        copyBtn.addEventListener('click', function () {
          navigator.clipboard.writeText(${JSON.stringify(badgeSnippet)}).then(function () {
            copyBtn.textContent = 'Copied';
            setTimeout(function () { copyBtn.textContent = 'Copy'; }, 1800);
          });
        });
      }
    })();
  </script>
</body>
</html>`;

  fs.mkdirSync(targetSiteDir, { recursive: true });
  fs.writeFileSync(path.join(targetSiteDir, 'index.html'), html, 'utf8');
  return html;
}
