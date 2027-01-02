/**
 * Public Static Discipline Reading Room generator (`docs/site/rubrics/<discipline-id>.html`).
 * Renders L1/L2/L4 Markdown narratives, multi-lens trade-offs, annotated references,
 * 1-10 Enablement Guide, configurable parameters, and dynamic `.md` GitHub source links.
 */

import { renderSiteInteractiveScript } from './site-interactive-script.mjs';
import {
  REPO_BLOB_URL,
  SITE_URL,
  escapeHtml,
  renderBreadcrumbs,
  renderPageHead,
  renderPagination,
  renderSiteFooter,
  renderSiteHeader
} from './site-layout-helper.mjs';

const cleanTitle = (raw) => String(raw ?? '').replace(/`/g, '');
const fmtProse = (raw, esc) => String(raw ?? '').split(/(`[^`]+`)/g)
  .map((part) => (part.startsWith('`') && part.endsWith('`') && part.length > 2) ? `<code>${esc(part.slice(1, -1))}</code>` : esc(part))
  .join('');

function formatModeLabel(cr) {
  const m = String(cr?.assessmentMode || '').toLowerCase();
  if (cr?.requiresLlm === false || m.includes('no-llm') || m.includes('deterministic')) return { label: 'No-LLM ($0)', isNoLlm: true };
  if (m.includes('hybrid')) return { label: 'Hybrid (Static + LLM)', isNoLlm: false };
  if (cr?.evidenceSource === 'external-operational' || m.includes('operational')) return { label: 'External Ops', isNoLlm: false };
  return { label: 'LLM Review', isNoLlm: false };
}

function renderNarrativeBlock(node, esc) {
  const parts = [];
  if (node.summary) parts.push(`<p class="prose"><strong>${fmtProse(node.summary, esc)}</strong></p>`);
  const boxes = [];
  if (node.whatItMeans) boxes.push(`<div class="rr-box"><span class="kicker muted">What It Means</span><p>${fmtProse(node.whatItMeans, esc)}</p></div>`);
  if (node.whyItMatters) boxes.push(`<div class="rr-box"><span class="kicker muted">Why It Matters</span><p>${fmtProse(node.whyItMatters, esc)}</p></div>`);
  if (boxes.length) parts.push(`<div class="rr-grid">${boxes.join('')}</div>`);
  if (node.justification) parts.push(`<div class="rr-box" style="margin:0.75rem 0"><span class="kicker muted">Justification</span><p>${fmtProse(node.justification, esc)}</p></div>`);
  if (Array.isArray(node.perspectives) && node.perspectives.length) {
    const cards = node.perspectives.map((p) => `<div class="persp-card"><strong>${esc(p.lens)}</strong><span>${fmtProse(p.summary, esc)}</span></div>`).join('');
    parts.push(`<div style="margin-top:0.85rem"><span class="kicker muted">Perspectives &amp; Trade-offs</span><div class="persp-grid">${cards}</div></div>`);
  }
  if (Array.isArray(node.references) && node.references.length) {
    const refs = node.references.map((r) => {
      const link = r.url && /^https?:\/\//i.test(r.url)
        ? `<a href="${esc(r.url)}" target="_blank" rel="noopener"><strong>${esc(r.title)}</strong> &nearr;</a>`
        : `<strong>${esc(r.title)}</strong>`;
      const meta = [r.author, r.kind, r.section].filter(Boolean).map(esc).join(' &middot; ');
      const why = r.whyRead ? `<p class="ref-why"><em>Why read:</em> ${fmtProse(r.whyRead, esc)}</p>` : '';
      const hint = r.agentResearchHint
        ? `<details class="hint-det"><summary>Agent research hint</summary><p class="ref-why">${fmtProse(r.agentResearchHint, esc)}</p></details>`
        : '';
      return `<li class="ref-item">${link}${meta ? ` <span class="tag-mono">${meta}</span>` : ''}${why}${hint}</li>`;
    }).join('');
    parts.push(`<div style="margin-top:0.85rem"><span class="kicker muted">References &amp; Further Reading</span><ul class="ref-list">${refs}</ul></div>`);
  }
  return parts.length ? `<div class="rr-narrative">${parts.join('')}</div>` : '';
}

function renderRankTable(cr, esc) {
  const rg = cr.rankGuide && typeof cr.rankGuide === 'object' ? cr.rankGuide : {};
  const rows = [];
  for (let i = 1; i <= 10; i++) {
    const entry = rg[String(i)];
    if (!entry) continue;
    const summary = typeof entry === 'string' ? entry : entry.summary || '';
    const ev = typeof entry === 'object' ? entry.evidence || '' : '';
    const how = typeof entry === 'object' ? entry.howTo || '' : '';
    if (!summary && !ev && !how) continue;
    rows.push(`<tr><td>${i}</td><td>${esc(summary)}</td><td>${ev ? esc(ev) : '&mdash;'}</td><td>${how ? esc(how) : '&mdash;'}</td></tr>`);
  }
  if (!rows.length) return '';
  return `<div style="margin-top:1rem"><span class="kicker muted">1&ndash;10 Enablement Guide</span><div class="table-wrap"><table class="rank-table"><thead><tr><th>Rank</th><th>Expectation</th><th>Evidence</th><th>How To Progress</th></tr></thead><tbody>${rows.join('')}</tbody></table></div></div>`;
}

function renderParametersTable(cr, esc) {
  const params = Array.isArray(cr.parameters) ? cr.parameters : [];
  if (!params.length) return '';
  const rows = params.map((p) => {
    const range = (p.min !== undefined && p.max !== undefined) ? `[${esc(p.min)}&ndash;${esc(p.max)}]` : '&mdash;';
    const defVal = `${esc(p.default)}${p.unit ? ` ${esc(p.unit)}` : ''}`;
    return `<tr><td><strong>${esc(p.label || p.key)}</strong><br><code>${esc(p.key)}</code></td><td>${defVal}</td><td>${range}</td><td>${esc(p.rationale || '')}</td></tr>`;
  }).join('');
  return `<div style="margin-top:1rem"><span class="kicker muted">Configurable Parameters &amp; &ldquo;Why This Number?&rdquo;</span><div class="table-wrap"><table><thead><tr><th>Parameter</th><th>Default</th><th>Range</th><th>Why This Number?</th></tr></thead><tbody>${rows}</tbody></table></div></div>`;
}

function renderCriterionCard(cr, discId, esc) {
  const mode = formatModeLabel(cr);
  const isExt = cr.evidenceSource === 'external-operational';
  const tiers = Array.isArray(cr.tiers) && cr.tiers.length ? cr.tiers : ['comprehensive'];
  const permalink = `${SITE_URL}rubrics/${discId}.html#${cr.id}`;
  const srcLink = cr.sourceDoc ? `<a href="${REPO_BLOB_URL}/${esc(cr.sourceDoc)}" target="_blank" rel="noopener" class="btn btn-secondary btn-sm">View Markdown Source on GitHub &nearr;</a>` : '';
  const playbook = Array.isArray(cr.improvementPlaybook) && cr.improvementPlaybook.length
    ? `<div style="margin-top:0.85rem"><span class="kicker muted">Improvement Playbook</span><ul class="crit-list">${cr.improvementPlaybook.map((s) => `<li>${esc(s)}</li>`).join('')}</ul></div>`
    : '';
  const search = `${cr.id} ${cr.title} ${cr.summary || ''} ${cr.whatItMeans || ''} ${tiers.join(' ')} ${mode.label}`.toLowerCase();

  return `
          <details class="crit-det crit-card" id="${esc(cr.id)}" data-tiers="${esc(tiers.join(','))}" data-ext="${isExt ? '1' : '0'}" data-gk="${cr.isGatekeeper ? '1' : '0'}" data-nollm="${mode.isNoLlm ? '1' : '0'}" data-search="${esc(search)}">
            <summary>
              <div class="crit-sum-main">
                <span class="crit-sum-title">${esc(cr.title)}</span>
                <div class="crit-sum-tags">
                  <code>${esc(cr.id)}</code>
                  <span class="tag-mono">${esc(mode.label)}</span>
                  <span class="tag-mono ${isExt ? 'seal' : ''}">${isExt ? 'External Ops' : 'Internal Repo'}</span>
                  ${cr.isGatekeeper ? `<span class="tag-mono seal">Floor ${esc(cr.minRequiredScore ?? '')}</span>` : ''}
                  <span class="tag-mono">${esc(tiers.join(' / '))}</span>
                </div>
              </div>
            </summary>
            <div class="crit-body">
              ${renderNarrativeBlock(cr, esc)}
              <div class="crit-meta-strip">
                <span><strong>Mode:</strong> ${esc(mode.label)}</span>
                <span><strong>Track:</strong> ${isExt ? 'External / Operational' : 'Internal Repo'}</span>
                <span><strong>Weight:</strong> ${esc(cr.weight ?? 1.0)}</span>
                <span><strong>Gatekeeper:</strong> ${cr.isGatekeeper ? `Yes (floor ${esc(cr.minRequiredScore ?? '')})` : 'No'}</span>
                <span><strong>Tiers:</strong> ${esc(tiers.join(', '))}</span>
              </div>
              ${renderRankTable(cr, esc)}
              ${renderParametersTable(cr, esc)}
              ${playbook}
              <div class="crit-actions">
                <button type="button" class="copy-btn btn btn-secondary btn-sm" style="position:static" data-copy-text="${esc(permalink)}">Copy Permalink</button>
                ${srcLink}
              </div>
            </div>
          </details>`;
}

export function renderDisciplineReadingRoomPage({ disc, prevDisc, nextDisc, stylesDepth1 }) {
  const esc = escapeHtml;
  const doms = disc.domains || [];
  const totalCrits = doms.reduce((sum, dm) => sum + (dm.categories || []).reduce((cs, c) => cs + (c.criteria || []).length, 0), 0);
  const isCore = (disc.origin || disc.scope || 'core') !== 'extended' && disc.scope !== 'extended';
  const chair = disc.persona || {};
  const discSrc = disc.sourceDoc
    ? `<a href="${REPO_BLOB_URL}/${esc(disc.sourceDoc)}" target="_blank" rel="noopener" class="btn btn-secondary btn-sm">View Markdown Source on GitHub &nearr;</a>`
    : '';
  const desc = cleanTitle(disc.summary || `Public Rubric Reading Room for ${disc.title} (${totalCrits} criteria across ${doms.length} domains).`);

  const domainsHtml = doms.map((dm, idx) => {
    const crits = (dm.categories || []).flatMap((c) => c.criteria || []);
    const cardsHtml = crits.map((cr) => renderCriterionCard(cr, disc.id, esc)).join('');
    return `
    <section class="front-section${idx === doms.length - 1 ? ' last' : ''}" id="${esc(dm.id)}" data-domain-sec="1" aria-labelledby="dom-${esc(dm.id)}">
      <div class="container">
        <header class="section-head-full">
          <span class="section-mark">&sect; ${idx + 1}</span>
          <span class="kicker">${esc(dm.id)} &middot; ${crits.length} criteria</span>
          <h2 id="dom-${esc(dm.id)}">${esc(dm.title)}</h2>
          ${renderNarrativeBlock(dm, esc)}
        </header>
        ${cardsHtml}
      </div>
    </section>`;
  }).join('');

  const prev = prevDisc ? { href: `${prevDisc.id}.html`, label: cleanTitle(prevDisc.title) } : { href: '../rubrics.html', label: 'All Rubrics' };
  const next = nextDisc ? { href: `${nextDisc.id}.html`, label: cleanTitle(nextDisc.title) } : { href: '../rubrics.html', label: 'All Rubrics' };
  const discTitle = cleanTitle(disc.title);
  const mat = String(disc.maturityStatus || 'mature').toLowerCase();
  const matLabel = mat === 'stub' ? 'Stub Discipline (Opt-In)' : mat === 'beta' ? 'Extended Discipline (Beta)' : (isCore ? 'Core Discipline' : 'Extended Discipline');
  const disclaimerHtml = disc.disclaimer
    ? `<div class="callout" role="note" style="margin:0.85rem 0"><div class="callout-title">Domain Disclaimer</div><p>${esc(disc.disclaimer)}</p></div>`
    : '';
  const sourcesHtml = Array.isArray(disc.curriculumSources) && disc.curriculumSources.length
    ? `<p style="font-size:0.86rem;color:var(--ink-3);margin:0.5rem 0 0"><strong>Curriculum Sources:</strong> ${disc.curriculumSources.map((s) => esc(s)).join(' &middot; ')}</p>`
    : '';
  const enhBtn = disc.enhancementUrl
    ? `<a href="${esc(disc.enhancementUrl)}" target="_blank" rel="noopener" class="btn btn-primary btn-sm">Expand this stub on GitHub &nearr;</a>`
    : '';

  return `<!doctype html>
<html lang="en">
${renderPageHead({ title: `${discTitle} — Rubric Reading Room`, description: desc, canonical: `${SITE_URL}rubrics/${disc.id}.html`, styles: stylesDepth1, depth: 1, esc })}
<body id="top">
  <a href="#main-content" class="skip-link">Skip to content</a>
  ${renderSiteHeader('rubrics', 1)}
  <main id="main-content">
    <section class="title-page subpage">
      <div class="container">
        ${renderBreadcrumbs([{ label: 'Home', href: '../index.html' }, { label: 'Rubrics', href: '../rubrics.html' }, { label: discTitle }])}
        <div class="title-main" style="max-width:60rem">
          <span class="kicker">${matLabel} &middot; <code>${esc(disc.id)}</code> &middot; ${doms.length} domains &middot; ${totalCrits} criteria</span>
          <h1 class="title" style="margin-top:0.5rem">${esc(discTitle)}</h1>
          <hr class="rule-double title-rule" />
          ${disclaimerHtml}
          ${renderNarrativeBlock(disc, esc)}
          ${sourcesHtml}
          ${chair.role ? `<p style="font-size:0.9rem;color:var(--ink-3)"><strong>Chair Persona:</strong> ${esc(chair.role)}${chair.personality ? ` &mdash; ${esc(chair.personality)}` : ''}</p>` : ''}
          <div class="crit-actions">${enhBtn}${discSrc}</div>
        </div>
      </div>
    </section>

    <section style="padding:1.5rem 0 0">
      <div class="container">
        <div class="filter-strip">
          <div class="filter-bar">
            <input id="disc-crit-filter" class="search-input" type="search" placeholder="Filter criteria in this discipline..." aria-label="Filter criteria" oninput="filterDisciplineCriteria()" />
            <button type="button" class="btn btn-secondary btn-sm" onclick="clearDisciplineFilter()">Clear</button>
            <div class="station-pills-bar" role="group" aria-label="Filter criteria by tier or mode">
              <button type="button" class="station-tab-btn btn-filter active" data-filter="ALL" onclick="setDisciplineFilter('ALL', this)">All</button>
              <button type="button" class="station-tab-btn btn-filter" data-filter="lite" onclick="setDisciplineFilter('lite', this)">Lite</button>
              <button type="button" class="station-tab-btn btn-filter" data-filter="standard" onclick="setDisciplineFilter('standard', this)">Standard</button>
              <button type="button" class="station-tab-btn btn-filter" data-filter="comprehensive" onclick="setDisciplineFilter('comprehensive', this)">Comprehensive</button>
              <button type="button" class="station-tab-btn btn-filter" data-filter="nollm" onclick="setDisciplineFilter('nollm', this)">No-LLM ($0)</button>
              <button type="button" class="station-tab-btn btn-filter" data-filter="gatekeeper" onclick="setDisciplineFilter('gatekeeper', this)">Gatekeepers</button>
              <button type="button" class="station-tab-btn btn-filter" data-filter="EXT" onclick="setDisciplineFilter('EXT', this)">External Ops</button>
            </div>
          </div>
          <div class="catalog-meta">
            <span id="disc-crit-count" class="kicker muted">Showing ${totalCrits} of ${totalCrits} criteria</span>
            <button type="button" class="btn btn-secondary btn-sm" onclick="toggleAllCriteria(this)">Expand All</button>
          </div>
        </div>
      </div>
    </section>

    ${domainsHtml}
    ${renderPagination(prev, next)}
  </main>
  ${renderSiteFooter(1)}
  <script>${renderSiteInteractiveScript({ depth: 1, enableDisciplinePage: true })}</script>
</body>
</html>`;
}
