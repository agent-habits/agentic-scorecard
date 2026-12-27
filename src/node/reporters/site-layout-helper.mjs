/**
 * Shared editorial masthead, <head>, colophon footer, and Philosophy section
 * for Agentic Scorecard's multi-page static documentation site (index.html + rubrics.html).
 * Mirrors https://agent-habits.github.io/ ("The Standard") 1:1.
 */

import { FRAMEWORK_VERSION } from '../core/version.mjs';

export const REPO_URL = 'https://github.com/agent-habits/agentic-scorecard';
export const SITE_URL = 'https://agent-habits.github.io/agentic-scorecard/';
export const WIKI_URL = `${REPO_URL}/blob/main/docs/wiki`;

export function renderEmblemSvg(size = 30) {
  return `<svg role="img" aria-label="Agentic Scorecard Emblem" width="${size}" height="${size}" viewBox="0 0 100 100" focusable="false" style="flex-shrink:0;color:var(--ink)"><polygon points="50,6 84.4,22.57 92.9,59.79 69.09,89.64 30.91,89.64 7.1,59.79 15.6,22.57" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="miter"/><polygon points="50,15 77.36,28.19 84.12,57.78 65.18,81.52 34.82,81.52 15.88,57.78 22.64,28.19" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="miter"/><path d="M 38,35 Q 33,35 33,44 Q 33,49 30.5,50 Q 33,51 33,56 Q 33,65 38,65" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/><path d="M 62,35 Q 67,35 67,44 Q 67,49 69.5,50 Q 67,51 67,56 Q 67,65 62,65" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/><rect x="41" y="41" width="18" height="18" style="fill: var(--seal)"/></svg>`;
}

export function renderPageHead({ title, description, canonical, styles, esc }) {
  const ogImg = `${SITE_URL}assets/screenshots/portal-dark.png`;
  return `<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>${esc(title)}</title>
  <meta name="description" content="${esc(description)}" />
  <link rel="canonical" href="${esc(canonical)}" />
  <meta property="og:site_name" content="Agentic Systems Habits" />
  <meta property="og:title" content="${esc(title)}" />
  <meta property="og:description" content="${esc(description)}" />
  <meta property="og:url" content="${esc(canonical)}" />
  <meta property="og:image" content="${ogImg}" />
  <meta property="og:type" content="website" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="${esc(title)}" />
  <meta name="twitter:description" content="${esc(description)}" />
  <meta name="twitter:image" content="${ogImg}" />
  <meta name="theme-color" content="#fcfcfa" media="(prefers-color-scheme: light)" />
  <meta name="theme-color" content="#111111" media="(prefers-color-scheme: dark)" />
  <link rel="icon" href="../assets/brand/agentic-scorecard-mark.svg" type="image/svg+xml" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,500;0,8..60,600;1,8..60,400;1,8..60,500&display=swap" />
  <style>${styles}</style>
  <script>(function(){document.documentElement.setAttribute('data-theme',localStorage.getItem('theme')||'light');})();</script>
</head>`;
}

export function renderSiteHeader(activePage = 'home') {
  const isSub = activePage !== 'home';
  const base = isSub ? 'index.html' : '';
  const navLinks = [
    [`${base}#philosophy`, 'Philosophy', false],
    [`${base}#architecture`, 'How It Works', false],
    [`${base}#portal`, 'Portal', false],
    [`${base}#agent-habits-review`, '7 Habits', false],
    ['rubrics.html', 'Rubrics & Tiers', activePage === 'rubrics'],
    ['agent-quickstart.html', 'For Agents', activePage === 'agents']
  ];
  const desktopHtml = navLinks
    .map(([h, l, act]) => `<a href="${h}" class="nav-link${act ? ' active' : ''}"${act ? ' aria-current="page"' : ''}>${l}</a>`)
    .join('');
  const mobileHtml = navLinks
    .map(([h, l]) => `<a href="${h}" class="mobile-nav-link">${l}</a>`)
    .join('');

  return `<header class="site-header">
    <div class="header-inner">
      <div class="header-left">
        <button id="mobile-menu-toggle" type="button" class="icon-btn mobile-toggle-btn" aria-label="Toggle navigation menu" aria-expanded="false">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square"><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="18" x2="21" y2="18"></line></svg>
        </button>
        <a href="${isSub ? 'index.html' : '#top'}" class="brand-link" aria-label="Agentic Scorecard — home">${renderEmblemSvg(30)}<span class="brand-title">Agentic Scorecard</span></a>
      </div>
      <nav class="desktop-nav" aria-label="Main navigation">${desktopHtml}</nav>
      <div class="header-right">
        <a href="https://agent-habits.github.io/" target="_blank" rel="noopener" class="source-link">Agent Habits <span aria-hidden="true">&nearr;</span></a>
        <a href="${REPO_URL}" target="_blank" rel="noopener" class="source-link">GitHub <span aria-hidden="true">&nearr;</span></a>
        <button id="theme-toggle-btn" type="button" class="icon-btn theme-toggle-btn" aria-label="Toggle dark or light theme">
          <svg class="icon-sun" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="9"></circle><path d="M12 3a9 9 0 0 1 0 18z" fill="currentColor" stroke="none"></path></svg>
          <svg class="icon-moon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="9"></circle><path d="M12 3a9 9 0 0 0 0 18z" fill="currentColor" stroke="none"></path></svg>
        </button>
      </div>
    </div>
    <nav id="mobile-nav" class="mobile-nav" aria-label="Mobile navigation">${mobileHtml}</nav>
  </header>
  <div class="alpha-banner" role="note" aria-label="Early Preview status">
    <div class="alpha-banner-inner">
      <strong class="alpha-tag">Early Preview &middot; Alpha v${FRAMEWORK_VERSION}</strong>
      <span>Active early development &mdash; rubrics, CLI flags, schemas, and the local portal are still evolving and may change between releases.</span>
    </div>
  </div>`;
}

export function renderSiteFooter(activePage = 'home') {
  const base = activePage !== 'home' ? 'index.html' : '';
  return `<footer class="site-footer">
    <div class="footer-inner">
      <div class="footer-top">
        <div class="footer-brand">
          <div class="brand-line">${renderEmblemSvg(26)}<span class="brand-name">Agentic Scorecard</span></div>
          <p class="brand-tagline">Human-Above-the-Loop governance and evidence-backed posture scoring for agentic repositories.</p>
        </div>
        <div class="footer-links-group">
          <div class="link-col"><span class="col-title">Documentation</span><a href="${base}#philosophy">Philosophy</a><a href="${base}#architecture">How It Works</a><a href="rubrics.html">Rubrics &amp; Tiers</a><a href="agent-quickstart.html">Agent Quickstart</a></div>
          <div class="link-col"><span class="col-title">Agent Habits</span><a href="https://agent-habits.github.io/" target="_blank" rel="noopener">Framework Home &nearr;</a><a href="https://agent-habits.github.io/habits/" target="_blank" rel="noopener">The 7 Habits &nearr;</a><a href="https://agent-habits.github.io/badge/" target="_blank" rel="noopener">Adopt the Badge &nearr;</a><a href="https://agent-habits.github.io/resources/" target="_blank" rel="noopener">Resources &nearr;</a></div>
          <div class="link-col"><span class="col-title">Project</span><a href="${REPO_URL}" target="_blank" rel="noopener">GitHub Repository &nearr;</a><a href="${REPO_URL}/blob/main/LICENSE" target="_blank" rel="noopener">MIT License</a><a href="${REPO_URL}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener">Contributing</a><a href="https://inbarrose.com" target="_blank" rel="noopener">Inbar Rose &nearr;</a></div>
        </div>
      </div>
      <div class="footer-bottom">
        <p class="copyright-text">Part of <a href="https://agent-habits.github.io/" target="_blank" rel="noopener">Agent Habits</a> &middot; Created by <a href="https://inbarrose.com" target="_blank" rel="noopener">Inbar Rose</a> &middot; v${FRAMEWORK_VERSION} (Early Preview / Alpha) &middot; MIT License</p>
        <a href="#top" class="kicker">Back to top &uarr;</a>
      </div>
    </div>
  </footer>`;
}

export function renderPhilosophySection() {
  return `
    <section id="philosophy" class="front-section" aria-labelledby="philosophy-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 1</span>
          <span class="kicker">Why This Exists</span>
          <h2 id="philosophy-heading">Review the System, Not Every Line</h2>
          <p>
            Compilers ended manual assembly review. Structured governance ends manual diff rubber-stamping.
          </p>
        </header>
        <div class="prose">
          <p>
            When agents generate thousands of lines a day, line-by-line PR inspection breaks down. Reviewers either fall behind or click approve without reading.
          </p>
          <p>
            <strong>Agentic Scorecard</strong> moves the human one level up. You define the standards, architecture contracts, and quality bars once. The system checks every change against them and shows whether your codebase is getting healthier or drifting.
          </p>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Dimension</th><th>Human-in-the-Loop</th><th>Human-Above-the-Loop</th></tr></thead>
              <tbody>
                <tr><td><strong>Human Role</strong></td><td>Line-by-line diff reviewer and bottleneck</td><td>Policy architect, rubric designer, and product governor</td></tr>
                <tr><td><strong>PR Gate</strong></td><td>Manual approval on every generated diff</td><td>Automated rubric evaluation with non-regression checks</td></tr>
                <tr><td><strong>Quality Signal</strong></td><td>Subjective &ldquo;LGTM&rdquo; comments</td><td>Calibrated 1.0&ndash;10.0 scores backed by path-cited evidence</td></tr>
                <tr><td><strong>Trend Visibility</strong></td><td>Ephemeral review threads</td><td>Longitudinal posture ledger and drift detection</td></tr>
                <tr><td><strong>Agent Guidance</strong></td><td>Vague prompt reminders</td><td>Bounded chair personas, detractors, and concrete next steps</td></tr>
              </tbody>
            </table>
          </div>
          <div class="ledger">
            <div class="ledger-col">
              <h3><span class="ledger-mark">+</span> What This System Is</h3>
              <ul>
                <li><strong>A Governance Instrument.</strong> Turns engineering judgment and the Seven Agent Habits into repeatable, deterministic checks.</li>
                <li><strong>Evidence Over Vibes.</strong> Grounds every score in concrete repository paths, tests, schemas, or explicit operational feeds.</li>
                <li><strong>Local-First &amp; Portable.</strong> Runs with pure Python or Node standard libraries, optional local LLMs, and zero required SaaS.</li>
                <li><strong>Extensible by Design.</strong> Customize weights, rules, and domain disciplines in readable YAML manifests.</li>
              </ul>
            </div>
            <div class="ledger-col">
              <h3><span class="ledger-mark">&minus;</span> Static Site vs. Local Portal</h3>
              <ul>
                <li><strong>This Site Is Documentation.</strong> Explains the philosophy, architecture, rubric corpus, and adoption workflow.</li>
                <li><strong>No Live Self-Score Dump.</strong> This page does not publish live repository scan scores; evaluate <em>your own</em> repositories locally.</li>
                <li><strong>Portal Runs on Your Machine.</strong> Launch <code>--serve-portal</code> or Docker Compose to inspect interactive trends, diffs, and triage queues.</li>
                <li><strong>Your Data Stays Yours.</strong> Scan reports and SQLite histories live inside your target repo&rsquo;s git-ignored <code>.repo-scoring/</code> directory.</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </section>`;
}
