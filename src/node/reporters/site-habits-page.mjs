/**
 * Dedicated Seven Agent Habits page (`docs/site/habits.html`).
 * Maps each verbatim principle from agent-habits.github.io to its Reading Room criteria.
 */

import { AGENT_HABITS_VERBATIM } from './site-agent-habits-section.mjs';
import { renderSiteInteractiveScript } from './site-interactive-script.mjs';
import {
  SITE_URL,
  escapeHtml,
  renderBreadcrumbs,
  renderPageHead,
  renderPagination,
  renderSiteFooter,
  renderSiteHeader
} from './site-layout-helper.mjs';

export function renderHabitsPage({ catalogPack, styles }) {
  const esc = escapeHtml;
  const habitDisc = (catalogPack?.disciplines || []).find((d) => d.id === 'agent-habits');
  const domainMap = new Map((habitDisc?.domains || []).map((dm) => [dm.id, dm]));
  const desc = 'The Seven Habits of Effective Agentic Systems mapped to static repository checks and external operational telemetry evidence.';

  const rowsHtml = AGENT_HABITS_VERBATIM.map((h) => {
    const dm = domainMap.get(h.domainId);
    const criteria = (dm?.categories || []).flatMap((c) => c.criteria || []);
    const hasExt = criteria.some((cr) => cr.evidenceSource === 'external-operational');
    const critList = criteria
      .map((cr) => {
        const isExt = cr.evidenceSource === 'external-operational';
        const badge = isExt
          ? '<span class="tag-mono seal">EXTERNAL / OPERATIONAL</span>'
          : '<span class="tag-mono">INTERNAL REPO</span>';
        return `<li><a href="rubrics/agent-habits.html#${esc(cr.id)}"><code>${esc(cr.id)}</code></a> <span>${esc(cr.title)}</span> ${badge}</li>`;
      })
      .join('');

    return `
          <li>
            <div class="register-row">
              <span class="reg-num">${h.roman}</span>
              <div class="reg-body">
                <a href="${esc(h.url)}" target="_blank" rel="noopener" class="reg-title">${esc(h.title)} <span aria-hidden="true">&nearr;</span></a>
                <span class="reg-lead">&ldquo;${esc(h.lead)}&rdquo;</span>
                <span class="reg-blurb">${esc(h.description)}</span>
                <ul class="crit-list" style="margin-top:0.5rem">${critList || `<li><a href="rubrics/agent-habits.html">Inspect in the Agent Habits Reading Room &rarr;</a></li>`}</ul>
              </div>
              <span class="reg-cat">${hasExt ? '<span class="tag-mono seal">Split Evidence</span>' : '<span class="tag-mono">Internal Repo</span>'}</span>
            </div>
          </li>`;
  }).join('');

  return `<!doctype html>
<html lang="en">
${renderPageHead({ title: 'The Seven Agent Habits — Agentic Scorecard', description: desc, canonical: `${SITE_URL}habits.html`, styles, depth: 0, esc })}
<body id="top">
  <a href="#main-content" class="skip-link">Skip to content</a>
  ${renderSiteHeader('habits', 0)}
  <main id="main-content">
    <section class="title-page subpage">
      <div class="container">
        ${renderBreadcrumbs([{ label: 'Home', href: 'index.html' }, { label: 'The 7 Habits' }])}
        <div class="title-main">
          <span class="kicker">Applied Governance Lens</span>
          <h1 class="title" style="margin-top:0.5rem">The Seven <em>Agent Habits</em></h1>
          <hr class="rule-double title-rule" />
          <p class="title-lead">
            Verbatim principles from <a href="https://agent-habits.github.io/" target="_blank" rel="noopener">Agentic Systems Habits</a>, modeled directly as domains inside the <code>agent-habits</code> Rubric Reading Room.
          </p>
        </div>
      </div>
    </section>

    <section class="front-section" aria-labelledby="evidence-split-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 1</span>
          <span class="kicker">Two Evidence Tracks</span>
          <h2 id="evidence-split-heading">Static Repo vs. Operational Telemetry</h2>
          <p>
            Habits show up in both design-time artifacts and runtime behavior.
          </p>
          <a href="rubrics/agent-habits.html" class="btn btn-primary">Open Agent Habits Reading Room &rarr;</a>
        </header>
        <div class="ledger" style="margin-top:0">
          <div class="ledger-col">
            <h3><span class="ledger-mark">+</span> Internal Repo Evidence</h3>
            <ul>
              <li>Checks configurations, guardrails, schemas, escalation paths, dry-run defaults, and handoff planning directly in code and Markdown.</li>
              <li>Scores planning and enablement even before live production telemetry is connected.</li>
            </ul>
          </div>
          <div class="ledger-col">
            <h3><span class="ledger-mark">&bull;</span> External / Operational Evidence</h3>
            <ul>
              <li>Measures runtime compliance such as live deferral rates, incident ownership, and cross-team handoff clarity via optional JSON feeds.</li>
              <li>Explicitly tagged <code>EXTERNAL / OPERATIONAL</code> so static runs never invent runtime claims.</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section class="front-section last" aria-labelledby="habits-list-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 2</span>
          <span class="kicker">Verbatim Principles</span>
          <h2 id="habits-list-heading">Habits I&ndash;VII Mapped to Criteria</h2>
          <p>
            Select any criterion ID to open its full plain-English Reading Room card, perspectives, references, and 1&ndash;10 enablement ladder.
          </p>
          <a href="https://agent-habits.github.io/" target="_blank" rel="noopener" class="btn btn-secondary">Visit Agent Habits &nearr;</a>
        </header>
        <ol class="register">${rowsHtml}
        </ol>
      </div>
    </section>

    ${renderPagination({ href: 'philosophy.html', label: 'Philosophy & Ergonomics' }, { href: 'ways-to-use.html', label: 'Ways to Use' })}
  </main>
  ${renderSiteFooter(0)}
  <script>${renderSiteInteractiveScript({ depth: 0 })}</script>
</body>
</html>`;
}
