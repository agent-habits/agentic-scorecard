/**
 * Site Breakdown Helper — Discipline/Domain Present-vs-Future Tables & Portable Exports (`docs/site/index.html`).
 */
import { HORIZON_PRESETS, computeRealisticCriterionTarget, selectSprintCriteriaIds } from '../core/calibration.mjs';

function esc(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

const r2 = (n) => Math.round(Number(n || 0) * 100) / 100;

function statusOf(score, isGk = false, gkPass = true) {
  if (isGk && !gkPass) return 'FAIL_GATE';
  return score >= 8.5 ? 'PASS': score >= 7.0 ? 'NEEDS_WORK': 'ACTION_REQUIRED';
}

function wavg(nodes, key) {
  const w = nodes.reduce((s, n) => s + Number(n.weight || 1), 0) || 1;
  return r2(Math.min(10, nodes.reduce((s, n) => s + Number(n[key] || 0) * Number(n.weight || 1), 0) / w));
}

export function enrichDisciplinesWithProjection(disciplines = [], horizon = 'next-step') {
  const flatCrits = [];
  for (const d of disciplines) {
    for (const dm of d.domains || []) {
      for (const cat of dm.categories || []) {
        for (const cr of cat.criteria || []) flatCrits.push({ id: cr.id, score: cr.score ?? 5, weight: cr.weight ?? 1, isGatekeeper: cr.isGatekeeper, gatekeeperPassed: cr.gatekeeperPassed });
      }
    }
  }
  const selIds = selectSprintCriteriaIds(flatCrits, horizon);
  const outDiscs = disciplines.map((d) => {
    const domains = (d.domains || []).map((dm) => {
      const categories = (dm.categories || []).map((cat) => {
        const criteria = (cat.criteria || []).map((cr) => {
          const pres = r2(cr.score ?? 5);
          const inSprint = selIds.has(cr.id);
          const { futureScore: fut, potentialDelta: delta } = inSprint ? computeRealisticCriterionTarget(pres, horizon): { futureScore: pres, potentialDelta: 0 };
          const st = statusOf(pres, Boolean(cr.isGatekeeper), cr.gatekeeperPassed !== false);
          return { ...cr, presentScore: pres, futureScore: fut, potentialDelta: delta, inActiveSprint: inSprint, status: st, action: (cr.nextSteps?.[0]?.action || cr.evidence?.[0] || '') };
        });
        const cp = criteria.length ? wavg(criteria, 'presentScore'): r2(cat.score);
        const cf = criteria.length ? wavg(criteria, 'futureScore'): cp;
        return { ...cat, criteriaCount: criteria.length, presentScore: cp, futureScore: cf, potentialDelta: r2(Math.max(0, cf - cp)), criteria };
      });
      const dp = categories.length ? wavg(categories, 'presentScore'): r2(dm.score);
      const df = categories.length ? wavg(categories, 'futureScore'): dp;
      const dFail = categories.some((c) => c.criteria.some((cr) => cr.status === 'FAIL_GATE'));
      return { ...dm, criteriaCount: categories.reduce((s, c) => s + c.criteriaCount, 0), presentScore: dp, futureScore: df, potentialDelta: r2(Math.max(0, df - dp)), status: dFail ? 'FAIL_GATE': statusOf(dp), categories };
    });
    const sp = domains.length ? wavg(domains, 'presentScore'): r2(d.score);
    const sf = domains.length ? wavg(domains, 'futureScore'): sp;
    return { ...d, presentScore: sp, futureScore: sf, potentialDelta: r2(Math.max(0, sf - sp)), status: statusOf(sp), domains };
  });
  const presAll = outDiscs.length ? wavg(outDiscs, 'presentScore'): 0;
  const futAll = outDiscs.length ? wavg(outDiscs, 'futureScore'): 0;
  return { disciplines: outDiscs, projectedFutureScore: futAll, potentialGain: r2(Math.max(0, futAll - presAll)), sprintCount: selIds.size, horizon };
}

function buildCsvAndBacklog(report, proj) {
  const csvEsc = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`;
  const csvRows = [['DisciplineID', 'Discipline', 'DomainID', 'Domain', 'CategoryID', 'Category', 'CriterionID', 'Criterion', 'Weight', 'MinRequired', 'PresentScore', 'FutureScore', 'PotentialDelta', 'Status', 'Action'].map(csvEsc).join(',')];
  const mdTasks = [];
  const domRows = [];

  for (const d of proj.disciplines) {
    for (const dm of d.domains || []) {
      domRows.push(`| \`${d.id}\` | ${dm.title} | ${dm.presentScore.toFixed(2)} | ${dm.futureScore.toFixed(2)} | +${dm.potentialDelta.toFixed(2)} | \`${dm.status}\` |`);
      for (const cat of dm.categories || []) {
        for (const cr of cat.criteria || []) {
          csvRows.push([d.id, d.title, dm.id, dm.title, cat.id, cat.title, cr.id, cr.title, cr.weight ?? 1, cr.minRequiredScore ?? 5, cr.presentScore.toFixed(2), cr.futureScore.toFixed(2), cr.potentialDelta.toFixed(2), cr.status, cr.action].map(csvEsc).join(','));
          if (cr.inActiveSprint) {
            mdTasks.push(`- [ ] **[${cr.id}]** (${d.id} / ${dm.title}) — ${cr.title}: \`${cr.presentScore.toFixed(2)} -> ${cr.futureScore.toFixed(2)}\` (\`+${cr.potentialDelta.toFixed(2)}\`) — ${cr.action}`);
          }
        }
      }
    }
  }
  const repo = report.targetRepo?.name || 'repo-scoring';
  const pres = Number(report.summary?.finalScore || 0).toFixed(2);
  const backlogMd = `# Governance Backlog — \`${repo}\`\n\n> Score: **${pres}/10** → Target: **${proj.projectedFutureScore.toFixed(2)}/10** (**+${proj.potentialGain.toFixed(2)}**)\n\n| Discipline | Domain | Score | Target | +Δ | Status |\n|:--- |:--- |:---: |:---: |:---: |:--- |\n${domRows.join('\n')}\n\n## Priority Backlog Items\n\n${mdTasks.join('\n') || '- [ ] All evaluated criteria >= 9.50'}\n`;
  return { csvText: `${csvRows.join('\n')}\n`, backlogMd };
}

export function renderSiteBreakdownSection(report) {
  const horizon = report.calibration?.horizon || 'next-step';
  const proj = enrichDisciplinesWithProjection(report.disciplines || [], horizon);
  const { csvText, backlogMd } = buildCsvAndBacklog(report, proj);
  const discRowsHtml = [];
  const domRowsHtml = [];
  const discDetailsHtml = [];

  for (const d of proj.disciplines) {
    discRowsHtml.push(`<tr><td><code>${esc(d.id)}</code></td><td><strong>${esc(d.title)}</strong></td><td>${esc(d.personaRole || 'Chair')}</td><td><code>${d.weight ?? 1}x</code></td><td><strong>${d.presentScore.toFixed(2)}</strong></td><td><strong>${d.futureScore.toFixed(2)}</strong></td><td><span class="pill">+${d.potentialDelta.toFixed(2)}</span></td><td><span class="pill pill-blue">${esc(d.tierLabel || d.status)}</span></td></tr>`);
    const critRows = [];
    for (const dm of d.domains || []) {
      domRowsHtml.push(`<tr><td><code>${esc(d.id)}</code></td><td><strong>${esc(dm.title)}</strong></td><td><code>${dm.weight ?? 1}x</code></td><td>${dm.presentScore.toFixed(2)}</td><td>${dm.futureScore.toFixed(2)}</td><td><span class="pill">+${dm.potentialDelta.toFixed(2)}</span></td><td><span class="pill pill-blue">${esc(dm.status)}</span></td></tr>`);
      for (const cat of dm.categories || []) {
        for (const cr of cat.criteria || []) {
          const act = cr.presentScore < 8.5 ? '1': '0';
          const spBadge = cr.inActiveSprint ? ' <span class="pill">FOCUS</span>': '';
          critRows.push(`<tr class="site-bd-row" data-act="${act}"><td>${esc(dm.title)}<br><small style="color:var(--muted)">${esc(cat.title)}</small></td><td><code>${esc(cr.id)}</code>${spBadge}<br>${esc(cr.title)}</td><td>${cr.weight ?? 1}x</td><td>${cr.minRequiredScore ?? 5}</td><td><strong>${cr.presentScore.toFixed(2)}</strong></td><td><strong>${cr.futureScore.toFixed(2)}</strong></td><td>+${cr.potentialDelta.toFixed(2)}</td><td>${esc(cr.status)}</td><td>${esc(cr.action)}</td></tr>`);
        }
      }
    }
    discDetailsHtml.push(
      `<details class="site-bd-det" open><summary style="cursor:pointer"><strong>${esc(d.title)}</strong> (<code>${esc(d.id)}</code>) &mdash; Score <strong>${d.presentScore.toFixed(2)}</strong> &rarr; Target <strong>${d.futureScore.toFixed(2)}</strong> (<span class="pill">+${d.potentialDelta.toFixed(2)}</span>)</summary>` +
      `<table><thead><tr><th>Domain / Category</th><th>Criterion</th><th>Wt</th><th>Min</th><th>Score</th><th>Target</th><th>+Δ</th><th>Status</th><th>Action</th></tr></thead><tbody>${critRows.join('')}</tbody></table></details>`
    );
  }

  const presSum = Number(report.summary?.finalScore || 0).toFixed(2);
  const presW = Math.round((Number(report.summary?.finalScore || 0) / 10) * 670);
  const futW = Math.round((proj.projectedFutureScore / 10) * 670);
  const svgBar = `<svg viewBox="0 0 680 46" width="100%" role="img" aria-label="Score vs Next Target Bar" style="margin-bottom:0.65rem"><rect x="4" y="6" width="670" height="14" rx="4" fill="#1e293b"/><rect x="4" y="6" width="${futW}" height="14" rx="4" fill="#38bdf8" opacity="0.32"/><rect x="4" y="6" width="${presW}" height="14" rx="4" fill="#10b981"/><text x="4" y="36" fill="var(--muted)" font-size="11">Score: ${presSum}/10 → Next Target: ${proj.projectedFutureScore.toFixed(2)}/10 (+${proj.potentialGain.toFixed(2)})</text></svg>`;
  return `
      <section class="card" aria-labelledby="disciplines-heading">
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:0.75rem;margin-bottom:0.5rem">
          <h2 id="disciplines-heading" style="margin:0">3. Reference Scorecard Breakdown — ${presSum} &rarr; ${proj.projectedFutureScore.toFixed(2)} (+${proj.potentialGain.toFixed(2)})</h2>
          <input id="disc-filter" type="search" aria-label="Filter disciplines and criteria" placeholder="Filter discipline, domain, criterion..." oninput="filterSiteBd()" style="background:var(--surface-alt);color:var(--text);border:1px solid var(--border);border-radius:8px;padding:0.4rem 0.7rem;" />
        </div>
        ${svgBar}
        <div class="no-print" style="display:flex;flex-wrap:wrap;gap:0.5rem;align-items:center;margin:0.75rem 0">
          <button class="btn-toggle" onclick="filterSiteBd('ALL')">All Rows</button>
          <button class="btn-toggle" onclick="filterSiteBd('ACT')">Needs Work</button>
          <button class="btn-toggle" onclick="toggleSiteDetails(true)">Expand All</button>
          <button class="btn-toggle" onclick="toggleSiteDetails(false)">Collapse All</button>
          <button class="btn-toggle" onclick="printSiteFull()">Print / Save PDF</button>
          <button class="btn-toggle" onclick="dlSiteFile('scorecard.csv', document.getElementById('site-csv').value, 'text/csv')">Download CSV</button>
          <button class="btn-toggle" onclick="dlSiteFile('BACKLOG_EXPORT.md', document.getElementById('site-backlog-md').value, 'text/markdown')">Download BACKLOG.md</button>
          <button class="btn-toggle" onclick="copySiteId('site-backlog-md', this)">Copy Backlog MD</button>
        </div>
        <table id="disc-table"><thead><tr><th>Discipline ID</th><th>Title</th><th>Chair</th><th>Weight</th><th>Score</th><th>Target</th><th>+Δ</th><th>Tier</th></tr></thead><tbody>${discRowsHtml.join('')}</tbody></table>
        <h3>Discipline &amp; Domain Rollup</h3>
        <table><thead><tr><th>Discipline</th><th>Domain</th><th>Weight</th><th>Score</th><th>Target</th><th>+Δ</th><th>Status</th></tr></thead><tbody>${domRowsHtml.join('')}</tbody></table>
        <h3>Criterion-Level Rubric Breakdown</h3>
        ${discDetailsHtml.join('')}
        <textarea id="site-csv" style="display:none">${esc(csvText)}</textarea>
        <textarea id="site-backlog-md" style="display:none">${esc(backlogMd)}</textarea>
      </section>`;
}
