/**
 * Shared depth-aware editorial masthead, <head>, breadcrumbs, pagination, and footer
 * for Agentic Scorecard's layered static documentation site (depth=0 root, depth=1 subdirs).
 */

import { FRAMEWORK_VERSION } from '../core/version.mjs';

export const REPO_URL = 'https://github.com/agent-habits/agentic-scorecard';
export const REPO_BLOB_URL = `${REPO_URL}/blob/main`;
export const SITE_URL = 'https://agent-habits.github.io/agentic-scorecard/';
export const WIKI_URL = `${REPO_URL}/blob/main/docs/wiki`;

export function assetPrefix(depth = 0) {
  return depth === 1 ? '../../assets/' : '../assets/';
}

export function rootPrefix(depth = 0) {
  return depth === 1 ? '../' : '';
}

export function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

export function renderCodeBlock(label, code, wrap = false) {
  return `<span class="qs-label">${escapeHtml(label)}</span><div class="code-copy-box${wrap ? ' wrap-copy' : ''}"><pre><code>${escapeHtml(code)}</code></pre><button type="button" class="copy-btn">Copy</button></div>`;
}

export function renderEmblemSvg(size = 30) {
  return `<svg role="img" aria-label="Agentic Scorecard Emblem" width="${size}" height="${size}" viewBox="0 0 100 100" focusable="false" style="flex-shrink:0;color:var(--ink)"><polygon points="50,6 84.4,22.57 92.9,59.79 69.09,89.64 30.91,89.64 7.1,59.79 15.6,22.57" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="miter"/><polygon points="50,15 77.36,28.19 84.12,57.78 65.18,81.52 34.82,81.52 15.88,57.78 22.64,28.19" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="miter"/><path d="M 38,35 Q 33,35 33,44 Q 33,49 30.5,50 Q 33,51 33,56 Q 33,65 38,65" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/><path d="M 62,35 Q 67,35 67,44 Q 67,49 69.5,50 Q 67,51 67,56 Q 67,65 62,65" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/><rect x="41" y="41" width="18" height="18" style="fill: var(--seal)"/></svg>`;
}

export function renderPageHead({ title, description, canonical, styles, depth = 0, esc = escapeHtml }) {
  const ogImg = `${SITE_URL}assets/screenshots/portal-dark.png`;
  const iconHref = `${assetPrefix(depth)}brand/agentic-scorecard-mark.svg`;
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
  <link rel="icon" href="${iconHref}" type="image/svg+xml" />
  <style>${styles}</style>
  <script>(function(){document.documentElement.setAttribute('data-theme',localStorage.getItem('theme')||'light');})();</script>
</head>`;
}

export function renderSiteHeader(activePage = 'home', depth = 0) {
  const r = rootPrefix(depth);
  const navLinks = [
    [`${r}philosophy.html`, 'Philosophy', activePage === 'philosophy'],
    [`${r}habits.html`, '7 Habits', activePage === 'habits'],
    [`${r}ways-to-use.html`, 'Ways to Use', activePage === 'ways'],
    [`${r}rubrics.html`, 'Rubrics', activePage === 'rubrics'],
    [`${r}agent-quickstart.html`, 'For Agents', activePage === 'agents']
  ];
  const desktopHtml = navLinks
    .map(([h, l, act]) => `<a href="${h}" class="nav-link${act ? ' active' : ''}"${act ? ' aria-current="page"' : ''}>${l}</a>`)
    .join('');
  const mobileHtml = navLinks
    .map(([h, l]) => `<a href="${h}" class="mobile-nav-link">${l}</a>`)
    .join('');
  const homeHref = activePage === 'home' ? '#top' : `${r}index.html`;

  return `<header class="site-header">
    <div class="header-inner">
      <div class="header-left">
        <button id="mobile-menu-toggle" type="button" class="icon-btn mobile-toggle-btn" aria-label="Toggle navigation menu" aria-expanded="false">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square"><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="18" x2="21" y2="18"></line></svg>
        </button>
        <a href="${homeHref}" class="brand-link" aria-label="Agentic Scorecard — home">${renderEmblemSvg(30)}<span class="brand-title">Agentic Scorecard</span></a>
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
      <span>Active early development &mdash; rubrics, CLI flags, schemas, and the local Governance Console are still evolving.</span>
    </div>
  </div>`;
}

export function renderBreadcrumbs(items) {
  const html = items
    .map((it, idx) => {
      const sep = idx > 0 ? '<span class="crumb-sep" aria-hidden="true">/</span>' : '';
      return it.href
        ? `<li>${sep}<a href="${escapeHtml(it.href)}">${escapeHtml(it.label)}</a></li>`
        : `<li>${sep}<span aria-current="page">${escapeHtml(it.label)}</span></li>`;
    })
    .join('');
  return `<nav class="breadcrumbs" aria-label="Breadcrumb"><ol>${html}</ol></nav>`;
}

export function renderPagination(prev, next) {
  const pHtml = prev
    ? `<a href="${escapeHtml(prev.href)}" class="page-nav"><span class="nav-direction">&larr; Back</span><span class="nav-title">${escapeHtml(prev.label)}</span></a>`
    : '<span></span>';
  const nHtml = next
    ? `<a href="${escapeHtml(next.href)}" class="page-nav"><span class="nav-direction">Next &rarr;</span><span class="nav-title">${escapeHtml(next.label)}</span></a>`
    : '<span></span>';
  return `<div class="container" style="padding-bottom:3.5rem"><nav class="manual-pagination" aria-label="Page navigation">${pHtml}${nHtml}</nav></div>`;
}

export function renderSiteFooter(depth = 0) {
  const r = rootPrefix(depth);
  return `<footer class="site-footer">
    <div class="footer-inner">
      <div class="footer-top">
        <div class="footer-brand">
          <div class="brand-line">${renderEmblemSvg(26)}<span class="brand-name">Agentic Scorecard</span></div>
          <p class="brand-tagline">Human-Above-the-Loop governance and evidence-backed posture scoring for agentic repositories.</p>
        </div>
        <div class="footer-links-group">
          <div class="link-col"><span class="col-title">Documentation</span><a href="${r}philosophy.html">Philosophy</a><a href="${r}habits.html">The 7 Habits</a><a href="${r}ways-to-use.html">Ways to Use</a><a href="${r}rubrics.html">Rubrics</a><a href="${r}agent-quickstart.html">Agent Quickstart</a></div>
          <div class="link-col"><span class="col-title">Agent Habits</span><a href="https://agent-habits.github.io/" target="_blank" rel="noopener">Framework Home &nearr;</a><a href="https://agent-habits.github.io/habits/" target="_blank" rel="noopener">The 7 Habits &nearr;</a><a href="https://agent-habits.github.io/badge/" target="_blank" rel="noopener">Adopt the Badge &nearr;</a><a href="https://agent-habits.github.io/resources/" target="_blank" rel="noopener">Resources &nearr;</a></div>
          <div class="link-col"><span class="col-title">Project</span><a href="${REPO_URL}" target="_blank" rel="noopener">GitHub Repository &nearr;</a><a href="${REPO_URL}/blob/main/LICENSE" target="_blank" rel="noopener">MIT License</a><a href="${REPO_URL}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener">Contributing</a><a href="https://inbarrose.com" target="_blank" rel="noopener">Inbar Rose &nearr;</a></div>
        </div>
      </div>
      <div class="footer-bottom">
        <p class="copyright-text">Part of <a href="https://agent-habits.github.io/" target="_blank" rel="noopener">Agent Habits</a> &middot; Created by <a href="https://inbarrose.com" target="_blank" rel="noopener">Inbar Rose</a> &middot; v${FRAMEWORK_VERSION} (Early Preview / Alpha) &middot; MIT License</p>
        <a href="#top" class="kicker">Back to top &uarr;</a>
      </div>
    </div>
  </footer>
  <span id="copy-live-region" class="sr-only" aria-live="polite"></span>`;
}
