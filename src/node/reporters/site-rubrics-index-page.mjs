/**
 * Sharded Rubric Index (`docs/site/rubrics.html`) and compact client-side search index
 * (`docs/site/rubrics/search-index.json`). Zero hardcoded criterion or tier counts.
 */

import { renderSiteInteractiveScript } from './site-interactive-script.mjs';
import {
  REPO_BLOB_URL,
  REPO_URL,
  SITE_URL,
  escapeHtml,
  renderBreadcrumbs,
  renderPageHead,
  renderPagination,
  renderSiteFooter,
  renderSiteHeader
} from './site-layout-helper.mjs';
import { renderTierScaleVisual } from './site-rubric-explorer-helper.mjs';

function trimText(raw, maxLen = 110) {
  const clean = String(raw ?? '').replace(/\s+/g, ' ').trim();
  return clean.length <= maxLen ? clean : `${clean.slice(0, maxLen - 1).trimEnd()}\u2026`;
}

function shortMode(cr) {
  const m = String(cr?.assessmentMode || '').toLowerCase();
  if (cr?.requiresLlm === false || m.includes('no-llm') || m.includes('deterministic')) return 'no-llm';
  if (m.includes('hybrid')) return 'hybrid';
  return m.includes('operational') || cr?.evidenceSource === 'external-operational' ? 'ops' : 'llm';
}

export function buildRubricSearchIndex(catalogPack) {
  const entries = [];
  for (const d of catalogPack?.disciplines || []) {
    for (const dm of d.domains || []) {
      for (const cat of dm.categories || []) {
        for (const cr of cat.criteria || []) {
          const item = {
            id: cr.id,
            title: cr.title,
            discId: d.id,
            mode: shortMode(cr)
          };
          const sum = trimText(cr.summary || '', 30);
          if (sum) item.summary = sum;
          const tiers = (cr.tiers || []).map((t) => t[0]).join('');
          if (tiers && tiers !== 'c') item.tiers = tiers;
          if (cr.evidenceSource === 'external-operational') item.track = 'ext';
          if (cr.isGatekeeper) item.gk = 1;
          entries.push(item);
        }
      }
    }
  }
  return entries;
}

function renderDisciplineCard(d, esc) {
  const doms = d.domains || [];
  const crits = doms.flatMap((dm) => (dm.categories || []).flatMap((c) => c.criteria || []));
  const isCore = (d.origin || d.scope || 'core') !== 'extended' && d.scope !== 'extended';
  const scopeLabel = isCore ? 'core' : 'extended';
  const hasExt = crits.some((cr) => cr.evidenceSource === 'external-operational');
  const hasNoLlm = crits.some((cr) => cr.requiresLlm === false || String(cr.assessmentMode || '').includes('no-llm'));
  const search = `${d.id} ${d.title} ${scopeLabel} ${d.summary || ''} ${doms.map((dm) => dm.title).join(' ')} ${crits.map((c) => c.id).join(' ')}`.replace(/`/g, '').toLowerCase();
  const trackTag = hasExt
    ? '<span class="tag-mono seal">Split (+ External Ops)</span>'
    : '<span class="tag-mono">Internal Repo</span>';
  const mat = String(d.maturityStatus || 'mature').toLowerCase();
  const scopeTag = mat === 'stub'
    ? '<span class="tag-mono seal">Stub (Opt-In)</span>'
    : mat === 'beta'
      ? '<span class="tag-mono seal">Extended &middot; Beta</span>'
      : `<span class="tag-mono ${isCore ? '' : 'seal'}">${isCore ? 'Core' : 'Extended'}</span>`;

  return `
          <a class="disc-card" href="rubrics/${esc(d.id)}.html" data-scope="${scopeLabel}" data-ext="${hasExt ? '1' : '0'}" data-nollm="${hasNoLlm ? '1' : '0'}" data-crits="${crits.length}" data-search="${esc(search)}">
            <div class="disc-card-top">
              <code>${esc(d.id)}</code>
              ${scopeTag}
            </div>
            <h3>${esc(String(d.title || '').replace(/`/g, ''))}</h3>
            <p>${esc(trimText(String(d.summary || '').replace(/`/g, ''), 170))}</p>
            <div class="disc-card-meta">
              <span>${doms.length} domains</span>
              <span>${crits.length} criteria</span>
              ${trackTag}
            </div>
          </a>`;
}

export function renderRubricsIndexPage({ catalogPack, tierStats, styles }) {
  const esc = escapeHtml;
  const discs = catalogPack?.disciplines || [];
  const totalDomains = discs.reduce((sum, d) => sum + (d.domains || []).length, 0);
  const totalCriteria = discs.reduce(
    (sum, d) => sum + (d.domains || []).reduce((ds, dm) => ds + (dm.categories || []).reduce((cs, c) => cs + (c.criteria || []).length, 0), 0),
    0
  );
  const tierMap = new Map((tierStats || []).map((t) => [t.id, t]));
  const tierDescs = {
    lite: 'Fast PR-diff structure, hygiene, test, and security gates ($0 tokens).',
    standard: 'Balanced repository scorecard across core software and agentic disciplines.',
    comprehensive: 'Full engineering, UX, product, FinOps, AI agent, and 7-Habit audit.',
    'full-catalog': `All ${discs.length} disciplines / ${totalDomains} domains including extended industry packs.`
  };
  const tierRows = ['lite', 'standard', 'comprehensive', 'full-catalog']
    .map((id) => `<tr><td><code>${id}</code></td><td><strong>${tierMap.get(id)?.total ?? totalCriteria}</strong></td><td>${esc(tierDescs[id])}</td></tr>`)
    .join('');

  const cardsHtml = discs.map((d) => renderDisciplineCard(d, esc)).join('');
  const desc = `Browse ${discs.length} disciplines, ${totalDomains} domains, and ${totalCriteria} Markdown-authored criteria across fast sharded Reading Rooms.`;

  return `<!doctype html>
<html lang="en">
${renderPageHead({ title: 'Rubric Reading Rooms — Agentic Scorecard', description: desc, canonical: `${SITE_URL}rubrics.html`, styles, depth: 0, esc })}
<body id="top">
  <a href="#main-content" class="skip-link">Skip to content</a>
  ${renderSiteHeader('rubrics', 0)}
  <main id="main-content">
    <section class="title-page subpage">
      <div class="container">
        ${renderBreadcrumbs([{ label: 'Home', href: 'index.html' }, { label: 'Rubrics' }])}
        <div class="title-main">
          <span class="kicker">Open Markdown Rubric Corpus</span>
          <h1 class="title" style="margin-top:0.5rem">Rubric <em>Reading Rooms</em></h1>
          <hr class="rule-double title-rule" />
          <p class="title-lead">
            Every discipline, domain, and criterion lives in human-readable Markdown with plain-English rationale, trade-offs, and annotated references. Open any Reading Room below or search all ${totalCriteria} criteria directly.
          </p>
        </div>
      </div>
    </section>

    <section id="tiers" class="front-section" aria-labelledby="tiers-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 1</span>
          <span class="kicker">Orthogonal Depth</span>
          <h2 id="tiers-heading">Evaluation Tiers &amp; 1&ndash;10 Ranks</h2>
          <p>
            Tier depth controls how hard the scorecard looks&mdash;never the meaning of a 1&ndash;10 score. A repo can score 10/10 on <code>lite</code> yet surface deeper gaps on <code>comprehensive</code>.
          </p>
        </header>
        <div>
          ${renderTierScaleVisual(tierStats, esc)}
          <div class="table-wrap">
            <table>
              <thead><tr><th>Tier Profile</th><th>Criteria</th><th>Typical Cadence &amp; Scope</th></tr></thead>
              <tbody>${tierRows}</tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    <section id="catalog" class="front-section" aria-labelledby="catalog-heading">
      <div class="container">
        <header class="section-head-full">
          <span class="section-mark">&sect; 2</span>
          <span class="kicker">Sharded Client-Side Browser</span>
          <h2 id="catalog-heading">${discs.length} Disciplines &middot; ${totalDomains} Domains &middot; ${totalCriteria} Criteria</h2>
          <p>
            Type any criterion ID, concept, or domain name to jump directly to its Reading Room card, or filter discipline rooms by scope and evidence track.
          </p>
        </header>
        <div class="filter-strip">
          <div class="filter-bar">
            <input id="rubric-global-search" class="search-input" type="search" placeholder="Search criteria, IDs, or disciplines..." aria-label="Search all rubrics and criteria" oninput="filterRubricIndex()" />
            <button type="button" class="btn btn-secondary btn-sm" onclick="clearRubricIndexSearch()">Clear</button>
            <div class="station-pills-bar" role="group" aria-label="Filter disciplines">
              <button type="button" class="station-tab-btn btn-filter active" data-filter="ALL" onclick="setRubricIndexFilter('ALL', this)">All (${discs.length})</button>
              <button type="button" class="station-tab-btn btn-filter" data-filter="core" onclick="setRubricIndexFilter('core', this)">Core</button>
              <button type="button" class="station-tab-btn btn-filter" data-filter="extended" onclick="setRubricIndexFilter('extended', this)">Extended</button>
              <button type="button" class="station-tab-btn btn-filter" data-filter="nollm" onclick="setRubricIndexFilter('nollm', this)">No-LLM ($0)</button>
              <button type="button" class="station-tab-btn btn-filter" data-filter="EXT" onclick="setRubricIndexFilter('EXT', this)">External Ops</button>
            </div>
          </div>
          <div class="catalog-meta">
            <span id="rubric-index-count" class="kicker muted">Showing ${discs.length} of ${discs.length} disciplines (${totalCriteria} criteria)</span>
          </div>
        </div>
        <ul id="rubric-search-results" class="search-results" hidden aria-label="Matching criteria"></ul>
        <div class="disc-cards">${cardsHtml}
        </div>
      </div>
    </section>

    <section class="front-section last" aria-labelledby="propose-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 3</span>
          <span class="kicker">Open Contribution</span>
          <h2 id="propose-heading">Propose or Extend a Rubric</h2>
          <p>
            Rubrics are authored as plain Markdown files with compact YAML frontmatter so practitioners and domain experts can review changes like prose.
          </p>
        </header>
        <div>
          <ul class="dl-list">
            <li><a href="${REPO_URL}/issues/new?template=rubric_proposal.yml" target="_blank" rel="noopener">Open a Community Rubric Proposal Issue &nearr;</a><span class="tag-mono seal">Form</span></li>
            <li><a href="${REPO_BLOB_URL}/rubrics/source/RUBRIC_FORMAT_SPEC.md" target="_blank" rel="noopener">Markdown Rubric Format Specification &nearr;</a><span class="tag-mono">Spec</span></li>
            <li><a href="${REPO_BLOB_URL}/docs/DISCIPLINE_AND_DOMAIN_CATALOG.md" target="_blank" rel="noopener">Discipline &amp; Domain Catalog &nearr;</a><span class="tag-mono">Docs</span></li>
          </ul>
          <span class="qs-label">Scaffold a New Criterion Locally</span>
          <div class="code-copy-box"><pre><code>python scorecard.py --scaffold-criterion my.domain.rule --title "Rule Title"</code></pre><button type="button" class="copy-btn">Copy</button></div>
        </div>
      </div>
    </section>

    ${renderPagination({ href: 'ways-to-use.html', label: 'Ways to Use' }, { href: 'agent-quickstart.html', label: 'Agent Quickstart Guide' })}
  </main>
  ${renderSiteFooter(0)}
  <script>${renderSiteInteractiveScript({ depth: 0, enableRubricIndex: true })}</script>
</body>
</html>`;
}
