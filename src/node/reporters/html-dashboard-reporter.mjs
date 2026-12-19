/**
 * Standalone Visual HTML Governance Dashboard Generator.
 *
 * Renders a self-contained, zero-CDN, WCAG-accessible HTML dashboard allowing a
 * Human-Above-the-Loop governor to inspect the 4-level hierarchy, score rollups,
 * longitudinal trend history, detractors, and next steps directly in any browser.
 */

function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

export function generateHtmlDashboard(report, historyLedger = []) {
  const { summary, disciplines, topDetractors, prioritizedNextSteps, targetRepo } = report;

  const disciplineCardsHtml = disciplines
    .map((disc) => {
      const domainsHtml = disc.domains
        .map((dom) => {
          const catsHtml = dom.categories
            .map((cat) => {
              const critsHtml = cat.criteria
                .map((crit) => {
                  const gateBadge = crit.isGatekeeper
                    ? `<span class="badge badge-gate" aria-label="Gatekeeper Criterion">GATEKEEPER &ge; ${crit.minRequiredScore}</span>`
                   : '';
                  const evidenceHtml = crit.evidence
                    .map((ev) => `<li>${escapeHtml(ev)}</li>`)
                    .join('');
                  const detractorsHtml =
                    crit.detractors.length > 0
                      ? `<div class="crit-detractors"><strong>Detractors:</strong> ${crit.detractors
                          .map((d) => escapeHtml(d.issue))
                          .join('; ')}</div>`
                     : '';
                  const nextHtml =
                    crit.nextSteps.length > 0
                      ? `<div class="crit-next"><strong>Next Steps:</strong> ${crit.nextSteps
                          .map((n) => `${escapeHtml(n.action)} (+${n.expectedDelta})`)
                          .join('; ')}</div>`
                     : '';

                  return `
                    <div class="criterion-card">
                      <div class="criterion-header">
                        <div>
                          <span class="level-tag">L4 Criterion</span>
                          <strong>${escapeHtml(crit.title)}</strong>
                          <code>${escapeHtml(crit.id)}</code>
                          ${gateBadge}
                        </div>
                        <div class="score-pill">${crit.score.toFixed(2)} / 10</div>
                      </div>
                      <p class="persona-line">Chair Persona: <em>${escapeHtml(crit.personaRole)}</em> &mdash; Slot [${crit.matchedSlot.score}/10: ${escapeHtml(crit.matchedSlot.label)}]</p>
                      <ul class="evidence-list">${evidenceHtml}</ul>
                      ${detractorsHtml}
                      ${nextHtml}
                    </div>
                  `;
                })
                .join('');

              return `
                <div class="category-block">
                  <div class="category-header">
                    <span><span class="level-tag">L3 Category</span> <strong>${escapeHtml(cat.title)}</strong> (<code>${escapeHtml(cat.id)}</code>)</span>
                    <span><strong>${cat.score.toFixed(2)} / 10</strong> (${cat.normalizedPercentage.toFixed(1)}%)</span>
                  </div>
                  ${critsHtml}
                </div>
              `;
            })
            .join('');

          return `
            <details class="domain-details" open>
              <summary class="domain-summary">
                <span><span class="level-tag">L2 Domain</span> <strong>${escapeHtml(dom.title)}</strong> (<code>${escapeHtml(dom.id)}</code>)</span>
                <span><strong>${dom.score.toFixed(2)} / 10</strong> (${dom.normalizedPercentage.toFixed(1)}%)</span>
              </summary>
              <div class="domain-body">${catsHtml}</div>
            </details>
          `;
        })
        .join('');

      return `
        <section class="discipline-section" aria-labelledby="disc-${escapeHtml(disc.id)}">
          <div class="discipline-header">
            <div>
              <span class="level-tag level-l1">L1 Discipline</span>
              <h2 id="disc-${escapeHtml(disc.id)}">${escapeHtml(disc.title)}</h2>
              <p class="persona-line">Chair: ${escapeHtml(disc.personaRole)} &middot; Weight: ${disc.weight}x</p>
            </div>
            <div class="discipline-score-box">
              <div class="big-score">${disc.score.toFixed(2)}<span>/10</span></div>
              <div class="tier-chip">${escapeHtml(disc.tierLabel)}</div>
            </div>
          </div>
          ${domainsHtml}
        </section>
      `;
    })
    .join('\n');

  const historyRowsHtml = historyLedger
    .slice(-10)
    .map(
      (h) => `
      <tr>
        <td><code>${escapeHtml(h.timestamp)}</code></td>
        <td><code>${escapeHtml(h.profile)}</code></td>
        <td><strong>${Number(h.finalScore).toFixed(2)} / 10</strong> (${Number(h.normalizedPercentage).toFixed(1)}%)</td>
        <td><span class="badge">${escapeHtml(h.tier)}-Tier</span></td>
        <td>${h.gatekeepersPassed ? 'PASS': 'FAIL'}</td>
      </tr>`
    )
    .join('');

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Agentic Scorecard Governance Dashboard — ${escapeHtml(targetRepo.name)}</title>
  <style>
   :root {
      --bg: #0b0f19;
      --panel: #131a2a;
      --panel-alt: #1a2337;
      --border: #2a3654;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --emerald: #10b981;
      --amber: #f59e0b;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 2rem;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }
    header, main, footer { max-width: 1180px; margin: 0 auto; }
    .hero {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      padding: 1.5rem 2rem;
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      margin-bottom: 1.5rem;
    }
    .hero h1 { margin: 0 0 0.4rem 0; font-size: 1.7rem; }
    .master-score {
      text-align: right;
      padding: 0.8rem 1.25rem;
      background: var(--panel-alt);
      border: 2px solid var(--emerald);
      border-radius: 10px;
    }
    .master-score .num { font-size: 2.2rem; font-weight: 800; color: var(--emerald); }
    .grid-summary {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 1rem;
      margin-bottom: 1.5rem;
    }
    .stat-card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 1rem 1.25rem;
    }
    .stat-card .label { color: var(--muted); font-size: 0.85rem; text-transform: uppercase; }
    .stat-card .val { font-size: 1.4rem; font-weight: 700; margin-top: 0.25rem; }
    .discipline-section {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1.25rem 1.5rem;
      margin-bottom: 1.25rem;
    }
    .discipline-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid var(--border);
      padding-bottom: 0.75rem;
      margin-bottom: 1rem;
    }
    .discipline-header h2 { margin: 0.2rem 0; font-size: 1.25rem; }
    .big-score { font-size: 1.65rem; font-weight: 800; color: var(--accent); text-align: right; }
    .big-score span { font-size: 0.95rem; color: var(--muted); }
    .level-tag {
      display: inline-block;
      padding: 0.12rem 0.5rem;
      border-radius: 4px;
      background: #1e293b;
      border: 1px solid var(--border);
      color: var(--accent);
      font-size: 0.75rem;
      font-weight: 600;
      margin-right: 0.4rem;
    }
    .domain-details {
      background: var(--panel-alt);
      border: 1px solid var(--border);
      border-radius: 8px;
      margin-bottom: 0.75rem;
      padding: 0.6rem 1rem;
    }
    .domain-summary {
      cursor: pointer;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .category-block {
      margin-top: 0.75rem;
      padding-top: 0.75rem;
      border-top: 1px dashed var(--border);
    }
    .category-header {
      display: flex;
      justify-content: space-between;
      margin-bottom: 0.5rem;
    }
    .criterion-card {
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 0.75rem 1rem;
      margin-bottom: 0.5rem;
    }
    .criterion-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .score-pill {
      background: #064e3b;
      color: #6ee7b7;
      padding: 0.15rem 0.6rem;
      border-radius: 999px;
      font-weight: 700;
      font-size: 0.85rem;
    }
    .badge {
      display: inline-block;
      padding: 0.1rem 0.45rem;
      border-radius: 4px;
      font-size: 0.72rem;
      background: #1e3a8a;
      color: #93c5fd;
      margin-left: 0.4rem;
    }
    .persona-line { color: var(--muted); font-size: 0.85rem; margin: 0.25rem 0; }
    .evidence-list { margin: 0.35rem 0 0 1.2rem; padding: 0; font-size: 0.85rem; color: #cbd5e1; }
    table { width: 100%; border-collapse: collapse; margin-top: 0.75rem; font-size: 0.9rem; }
    th, td { border: 1px solid var(--border); padding: 0.5rem 0.75rem; text-align: left; }
    th { background: var(--panel-alt); }
  </style>
</head>
<body>
  <header class="hero" role="banner">
    <div>
      <span class="level-tag">Human-Above-the-Loop Governance</span>
      <h1>Repository Scorecard: ${escapeHtml(targetRepo.name)}</h1>
      <p class="persona-line">Rubric: ${escapeHtml(report.rubricName)} (<code>${escapeHtml(report.profile)}</code>) &middot; Gate: <strong>${escapeHtml(summary.gateAction)}</strong></p>
    </div>
    <div class="master-score" aria-label="Master Repository Score">
      <div class="num">${summary.finalScore.toFixed(2)} / 10.00</div>
      <div>${summary.normalizedPercentage.toFixed(1)}% &mdash; <strong>${escapeHtml(summary.tierLabel)}</strong></div>
    </div>
  </header>

  <main role="main">
    <section class="grid-summary" aria-label="Hierarchy Telemetry">
      <div class="stat-card"><div class="label">L1 Disciplines</div><div class="val">${summary.totalDisciplines}</div></div>
      <div class="stat-card"><div class="label">L2 Domains</div><div class="val">${summary.totalDomains}</div></div>
      <div class="stat-card"><div class="label">L3 Categories</div><div class="val">${summary.totalCategories}</div></div>
      <div class="stat-card"><div class="label">L4 Atomic Criteria</div><div class="val">${summary.totalCriteria}</div></div>
      <div class="stat-card"><div class="label">Active Detractors</div><div class="val">${topDetractors.length}</div></div>
      <div class="stat-card"><div class="label">Next-Step Directives</div><div class="val">${prioritizedNextSteps.length}</div></div>
    </section>

    ${disciplineCardsHtml}

    <section class="discipline-section" aria-labelledby="history-heading">
      <h2 id="history-heading">Longitudinal Score Trend Ledger</h2>
      <table>
        <thead>
          <tr><th>Timestamp</th><th>Profile</th><th>Master Score</th><th>Tier</th><th>Gatekeepers</th></tr>
        </thead>
        <tbody>
          ${historyRowsHtml}
        </tbody>
      </table>
    </section>
  </main>
</body>
</html>\n`;
}
