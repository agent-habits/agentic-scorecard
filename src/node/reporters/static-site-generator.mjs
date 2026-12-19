/**
 * Static Documentation Site Generator (`docs/site/index.html`, `rubrics.html`, `agent-quickstart.html`).
 *
 * Uses "The Standard" editorial visual system from https://agent-habits.github.io/.
 * Opens with the core problem, plain-language mechanics, and local portal showcase;
 * keeps rubric tiers/catalog on `rubrics.html` and agent setup on `agent-quickstart.html`.
 */

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { RubricStore } from '../core/rubric-store.mjs';
import { renderAgentHabitsReviewSection } from './site-agent-habits-section.mjs';
import { renderAgentQuickstartPage } from './site-agent-quickstart-page.mjs';
import { renderSiteInteractiveScript } from './site-interactive-script.mjs';
import { REPO_URL, SITE_URL, WIKI_URL, renderPageHead, renderPhilosophySection, renderSiteFooter, renderSiteHeader } from './site-layout-helper.mjs';
import { PIPELINE_STAGES, PORTAL_PLATES, renderArchitectureSchematicSvg, renderPortalShowcaseSection, renderRubricCatalogSection, renderTierScaleVisual } from './site-rubric-explorer-helper.mjs';
import { renderStandardSiteStyles } from './site-standard-styles.mjs';

const MODULE_DIR = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(MODULE_DIR, '../../..');

function escapeHtml(str) {
  return String(str ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function renderCodeBlock(label, code) {
  return `<span class="qs-label">${escapeHtml(label)}</span><div class="code-copy-box"><pre><code>${escapeHtml(code)}</code></pre><button type="button" class="copy-btn">Copy</button></div>`;
}

function loadCatalogAndTiers(report) {
  try {
    const store = new RubricStore(REPO_ROOT);
    if (store.isHierarchical) {
      const catalogPack = store.loadTierPack('full-catalog');
      const tierStats = ['lite', 'standard', 'comprehensive', 'full-catalog'].map((id) => {
        const pack = id === 'full-catalog' ? catalogPack : store.loadTierPack(id);
        const crits = (pack?.disciplines || []).flatMap((d) => (d.domains || []).flatMap((dm) => (dm.categories || []).flatMap((c) => c.criteria || [])));
        const external = crits.filter((c) => c.evidenceSource === 'external-operational').length;
        return { id, total: crits.length, internal: crits.length - external, external };
      });
      return { catalogPack, tierStats };
    }
  } catch {
    // Fall back to report disciplines when invoked in isolated temp fixtures
  }
  return { catalogPack: report || { disciplines: [] }, tierStats: [] };
}

function renderHowItWorksSection(discsCount, totalDomains, totalCriteria) {
  return `
    <section id="architecture" class="front-section" aria-labelledby="architecture-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 2</span>
          <span class="kicker">The Mechanism</span>
          <h2 id="architecture-heading">How It Works</h2>
          <p>
            Point the tool at any repository&mdash;on your laptop or in a pull request. Four stages turn raw source files into an evidence-backed score and a clear verdict.
          </p>
          <a href="rubrics.html" class="btn btn-secondary">Explore Rubrics &amp; Tiers &rarr;</a>
        </header>
        <div>
          ${renderArchitectureSchematicSvg(escapeHtml, discsCount, totalCriteria)}
          <ol class="register">
            <li><div class="register-row"><span class="reg-num">01</span><div class="reg-body"><span class="reg-title">Read the Repo &amp; Rules</span><span class="reg-blurb">It reads your code, tests, docs, and config file alongside commented YAML rubrics. No code is changed.</span></div><span class="reg-cat">Inputs</span></div></li>
            <li><div class="register-row"><span class="reg-num">02</span><div class="reg-body"><span class="reg-title">Run Checks &amp; Gather Evidence</span><span class="reg-blurb">Standard-library probes inspect structure, tests, security, copywriting, and Agent Habits. Local Ollama or Docker model review is optional.</span></div><span class="reg-cat">Evaluate</span></div></li>
            <li><div class="register-row"><span class="reg-num">03</span><div class="reg-body"><span class="reg-title">Audit Against Inflation</span><span class="reg-blurb">An anti-inflation check caps any high score that lacks concrete file paths or metrics. SHA-256 locks flag unreviewed rubric edits.</span></div><span class="reg-cat">Verify</span></div></li>
            <li><div class="register-row"><span class="reg-num">04</span><div class="reg-body"><span class="reg-title">Score, Gate, &amp; Track Over Time</span><span class="reg-blurb">Scores roll up cleanly, flag real detractors, block regressions on PRs, and save trend history inside your git-ignored <code>.repo-scoring/</code> folder.</span></div><span class="reg-cat">Outputs</span></div></li>
          </ol>
          <p style="margin-top:1.5rem;font-size:0.94rem">
            Want to inspect all ${discsCount} disciplines, ${totalDomains} domains, and ${totalCriteria} criteria? Read <a href="rubrics.html"><strong>Rubrics &amp; Evaluation Tiers &rarr;</strong></a>.
          </p>
        </div>
      </div>
    </section>`;
}

function renderIndexPage({ catalogPack, styles, schemaVer, discsCount, totalDomains, totalCriteria }) {
  const badgeSnippet = '[![Practices Effective Agent Habits](https://agent-habits.github.io/assets/badges/practices-agent-habits.svg)](https://agent-habits.github.io/)';
  const desc = 'Human-Above-the-Loop governance for repositories built with AI coding agents. Concrete evidence, clear standards, and automated regression gates.';
  return `<!doctype html>
<html lang="en">
${renderPageHead({ title: 'Agentic Scorecard — Agentic Systems Habits', description: desc, canonical: SITE_URL, styles, esc: escapeHtml })}
<body id="top">
  <a href="#main-content" class="skip-link">Skip to content</a>
  ${renderSiteHeader('home')}
  <main id="main-content">
    <section class="title-page">
      <div class="container title-grid">
        <div class="title-meta">
          <span class="kicker">Agent Habits Extension</span>
          <span class="kicker muted">Human-Above-the-Loop</span>
          <span class="kicker muted">Schema v${escapeHtml(schemaVer)} &middot; MIT</span>
        </div>
        <div class="title-main">
          <h1 class="title">Agentic <em>Scorecard</em></h1>
          <hr class="rule-double title-rule" />
          <p class="title-lead">
            AI coding agents now write code faster than humans can review it line by line. <strong>Agentic Scorecard</strong> scores repositories against explicit standards, requires concrete file evidence, and blocks quality regressions automatically.
          </p>
          <div class="title-actions">
            <a href="#philosophy" class="btn btn-primary">Read the Philosophy <span aria-hidden="true">&darr;</span></a>
            <a href="agent-quickstart.html" class="btn btn-secondary">Implement with an Agent <span aria-hidden="true">&rarr;</span></a>
            <a href="rubrics.html" class="btn btn-secondary">Rubrics &amp; Tiers</a>
          </div>
        </div>
      </div>
    </section>

    ${renderPhilosophySection()}
    ${renderHowItWorksSection(discsCount, totalDomains, totalCriteria)}
    ${renderPortalShowcaseSection(escapeHtml)}
    ${renderAgentHabitsReviewSection(catalogPack, escapeHtml)}

    <section id="quickstart" class="front-section" aria-labelledby="quickstart-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 5</span>
          <span class="kicker">Adoption</span>
          <h2 id="quickstart-heading">Run on Your Own Repository</h2>
          <p>
            Clone once and run locally with Python (&ge; 3.9) or Node (&ge; 18). Public PyPI and npm packages are <strong>Coming Soon</strong>.
          </p>
          <p style="font-size:0.92rem">
            Handing setup to a coding agent? Share the <a href="agent-quickstart.html"><strong>Agent Quickstart Guide &rarr;</strong></a>.
          </p>
        </header>
        <div>
          ${renderCodeBlock('1. Python Primary CLI (Zero Dependencies)', `git clone ${REPO_URL}.git\nPYTHONPATH=agentic-scorecard/src/python \\\n  python -m agentic_scorecard --target . --feedback-report\n\n# Or install editable inside any virtualenv:\npip install -e ./agentic-scorecard\nagentic-scorecard --target . --profile standard`)}
          ${renderCodeBlock('2. Local Web Command Center & 5-Tab Report', `PYTHONPATH=agentic-scorecard/src/python \\\n  python -m agentic_scorecard \\\n  --serve-portal /path/to/your-repo --port 8765`)}
          ${renderCodeBlock('3. Companion Node.js CLI & GitHub Actions Gate', `node agentic-scorecard/src/node/bin/agentic-scorecard.mjs \\\n  --target . --mode once --profile standard\n# Or add action.yml / .github/workflows/ci.yml for PR gates.`)}
          ${renderCodeBlock('4. Docker Compose Stack & Air-Gapped Offline ZIP', `# Local Docker stack (bundled Ollama or BYO-LLM):\n./agentic-scorecard/src/scripts/deploy_local_stack.sh \\\n  --target /path/to/your-repo --mode bundled-llm\n\n# On-demand SHA-256 verified offline bundle:\nPYTHONPATH=agentic-scorecard/src/python \\\n  python -m agentic_scorecard --export-zip --zip-tier standard`)}
        </div>
      </div>
    </section>

    <section id="docs" class="front-section" aria-labelledby="docs-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 6</span>
          <span class="kicker">Documentation &amp; Ecosystem</span>
          <h2 id="docs-heading">Guides &amp; Downloads</h2>
          <p>
            Part of <a href="https://agent-habits.github.io/" target="_blank" rel="noopener">Agent Habits</a>. Created by <a href="https://inbarrose.com" target="_blank" rel="noopener">Inbar Rose</a> under the MIT License.
          </p>
        </header>
        <ul class="dl-list" style="margin-bottom:0">
          <li><a href="agent-quickstart.html"><strong>Agent Quickstart Guide</strong> &mdash; Share with Your Coding Agent</a><span class="tag-mono seal">Sub-Page</span></li>
          <li><a href="rubrics.html"><strong>Rubrics &amp; Evaluation Tiers</strong> &mdash; Interactive Explorer</a><span class="tag-mono seal">Sub-Page</span></li>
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
      </div>
    </section>

    <section id="badge" class="front-section last" aria-labelledby="badge-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 7</span>
          <span class="kicker">Signal Your Design Intent</span>
          <h2 id="badge-heading">Adopt the Agent Habits Badge</h2>
          <p>
            Projects that align with this framework display the badge in their README to signal bounded authority, explicit constraints, and designed accountability.
          </p>
        </header>
        <div class="badge-block">
          <div class="badge-specimen">
            <img src="../assets/badges/practices-agent-habits.svg" alt="Practices Effective Agent Habits" width="270" height="38" />
          </div>
          <span class="qs-label">Markdown for your README</span>
          <div class="code-copy-box wrap-copy"><pre><code>${escapeHtml(badgeSnippet)}</code></pre><button type="button" class="copy-btn">Copy</button></div>
          <p style="font-size:0.85rem;color:var(--ink-3);margin-bottom:0">
            Badge usage is self-attested. <a href="https://agent-habits.github.io/badge/usage/" target="_blank" rel="noopener">Read the badge usage guidelines</a>.
          </p>
        </div>
      </div>
    </section>
  </main>

  <dialog id="plate-lightbox" class="lightbox" aria-label="Portal screenshot viewer">
    <div class="lb-bar">
      <strong id="lb-fig" class="kicker">Fig. 2</strong>
      <div class="lb-controls">
        <button type="button" class="station-tab-btn" onclick="stepLightbox(-1)" aria-label="Previous screenshot">&larr; Prev</button>
        <button type="button" class="station-tab-btn" onclick="stepLightbox(1)" aria-label="Next screenshot">Next &rarr;</button>
        <button type="button" class="station-tab-btn" onclick="closeLightbox()" aria-label="Close lightbox">Close &times;</button>
      </div>
    </div>
    <div class="lb-body"><img id="lb-img" src="" alt="" /></div>
    <div class="lb-foot"><span id="lb-caption"></span><a id="lb-raw" href="#" target="_blank" rel="noopener" class="kicker">Open Raw PNG &nearr;</a></div>
  </dialog>

  ${renderSiteFooter('home')}
  <script>${renderSiteInteractiveScript(JSON.stringify(PORTAL_PLATES), JSON.stringify(PIPELINE_STAGES))}</script>
</body>
</html>`;
}

function renderRubricsPage({ catalogPack, tierStats, styles, discsCount, totalDomains, totalCriteria }) {
  const tierMap = new Map(tierStats.map((t) => [t.id, t]));
  const desc = 'Explore the progressive evaluation tiers and interactive YAML rubric catalog behind Agentic Scorecard.';
  return `<!doctype html>
<html lang="en">
${renderPageHead({ title: 'Rubrics & Evaluation Tiers — Agentic Scorecard', description: desc, canonical: `${SITE_URL}rubrics.html`, styles, esc: escapeHtml })}
<body id="top">
  <a href="#main-content" class="skip-link">Skip to content</a>
  ${renderSiteHeader('rubrics')}
  <main id="main-content">
    <section class="title-page subpage">
      <div class="container">
        <nav class="breadcrumbs" aria-label="Breadcrumb">
          <ol>
            <li><a href="index.html">Home</a></li>
            <li><span class="crumb-sep" aria-hidden="true">/</span><span aria-current="page">Rubrics &amp; Evaluation Tiers</span></li>
          </ol>
        </nav>
        <div class="title-main">
          <span class="kicker">Reference Specification</span>
          <h1 class="title" style="margin-top:0.5rem">Rubrics &amp; <em>Evaluation Tiers</em></h1>
          <hr class="rule-double title-rule" />
          <p class="title-lead">
            One commented YAML corpus compiles into progressive evaluation profiles, from fast pull-request gates to full governance audits, without duplicating rules.
          </p>
        </div>
      </div>
    </section>

    <section id="tiers" class="front-section" aria-labelledby="tiers-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 1</span>
          <span class="kicker">Progressive Depth</span>
          <h2 id="tiers-heading">Evaluation Tiers</h2>
          <p>
            Pick the depth that fits your review cadence. Every tier draws from the same YAML files and SHA-256 plan-lock checks.
          </p>
        </header>
        <div>
          ${renderTierScaleVisual(tierStats, escapeHtml)}
          <div class="table-wrap">
            <table>
              <thead><tr><th>Tier Profile</th><th>Criteria</th><th>Typical Cadence &amp; Scope</th></tr></thead>
              <tbody>
                <tr><td><code>lite</code></td><td><strong>${tierMap.get('lite')?.total ?? 9}</strong></td><td>Fast PR-diff structure, hygiene, test, and security gates (&lt; 1s, $0 tokens).</td></tr>
                <tr><td><code>standard</code></td><td><strong>${tierMap.get('standard')?.total ?? 48}</strong></td><td>Balanced repository scorecard across 9 core software and agentic disciplines.</td></tr>
                <tr><td><code>comprehensive</code></td><td><strong>${tierMap.get('comprehensive')?.total ?? 85}</strong></td><td>Full engineering, UX, product, FinOps, AI agent, and 7-Habit audit.</td></tr>
                <tr><td><code>full-catalog</code></td><td><strong>${tierMap.get('full-catalog')?.total ?? totalCriteria}</strong></td><td>All ${discsCount} disciplines / ${totalDomains} domains including extended game, data/ML, security, and science packs.</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    ${renderRubricCatalogSection(catalogPack, escapeHtml)}

    <div class="container" style="padding-bottom:4rem">
      <nav class="manual-pagination" aria-label="Page navigation">
        <a href="index.html" class="page-nav">
          <span class="nav-direction">&larr; Back</span>
          <span class="nav-title">Philosophy &amp; System Overview</span>
        </a>
        <a href="agent-quickstart.html" class="page-nav">
          <span class="nav-direction">Next &rarr;</span>
          <span class="nav-title">Agent Quickstart Guide</span>
        </a>
      </nav>
    </div>
  </main>
  ${renderSiteFooter('rubrics')}
  <script>${renderSiteInteractiveScript(JSON.stringify(PORTAL_PLATES), JSON.stringify(PIPELINE_STAGES))}</script>
</body>
</html>`;
}

export function generateStaticDocumentationSite(report, targetSiteDir) {
  const { catalogPack, tierStats } = loadCatalogAndTiers(report);
  const discs = catalogPack?.disciplines || [];
  const totalDomains = discs.reduce((sum, d) => sum + (d.domains || []).length, 0);
  const totalCriteria = discs.reduce(
    (sum, d) => sum + (d.domains || []).reduce((ds, dm) => ds + (dm.categories || []).reduce((cs, c) => cs + (c.criteria || []).length, 0), 0),
    0
  );
  const schemaVer = report?.versionMetadata?.rubricSchemaVersion || '1.2.0';
  const styles = renderStandardSiteStyles();

  const indexHtml = renderIndexPage({ catalogPack, styles, schemaVer, discsCount: discs.length, totalDomains, totalCriteria });
  const rubricsHtml = renderRubricsPage({ catalogPack, tierStats, styles, discsCount: discs.length, totalDomains, totalCriteria });
  const agentsHtml = renderAgentQuickstartPage({ styles, esc: escapeHtml });

  fs.mkdirSync(targetSiteDir, { recursive: true });
  fs.writeFileSync(path.join(targetSiteDir, 'index.html'), indexHtml, 'utf8');
  fs.writeFileSync(path.join(targetSiteDir, 'rubrics.html'), rubricsHtml, 'utf8');
  fs.writeFileSync(path.join(targetSiteDir, 'agent-quickstart.html'), agentsHtml, 'utf8');
  return indexHtml;
}
