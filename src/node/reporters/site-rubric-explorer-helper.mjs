/**
 * Editorial portal showcase gallery & interactive Rubric Catalog helpers for docs/site/index.html.
 * Zero self-scores: presents Agentic Scorecard as a reference tool and catalog.
 */

const REPO_BASE = 'https://github.com/agent-habits/agentic-scorecard/tree/main';

export function renderPortalShowcaseSection(esc) {
  const plates = [
    { fig: 'Fig. 1', file: 'portal-dark.png', alt: 'Local Command Center Posture Overview', caption: 'Posture overview across tracked repositories with discipline health, drift indicators, and quick-action drawers.' },
    { fig: 'Fig. 2', file: 'portal-rubrics.png', alt: 'Rubrics, Policy and Suggested Diff Studio', caption: 'Browse all 20 disciplines and 149 YAML criteria, adjust evaluation policy dials, and inspect suggested remediation diffs.' },
    { fig: 'Fig. 3', file: 'portal-integrations.png', alt: 'CI, Offline ZIP and Local Operational Adapters Hub', caption: 'Configure GitHub Actions gates, on-demand air-gapped .zip bundles, and local JSON operational telemetry adapters.' },
    { fig: 'Fig. 4', file: 'portal-scan-manager.png', alt: 'Workspace Repositories and Local Ollama Scan Manager', caption: 'Register local repositories, check Ollama connectivity, and trigger deterministic or multi-agent LLM scans.' },
    { fig: 'Fig. 5', file: 'report-tab1.png', alt: '5-Tab Governance Report Overview and Trends', caption: 'Interactive 5-tab repository report: headline score, trend history, gatekeeper verdicts, and top prioritized actions.' },
    { fig: 'Fig. 6', file: 'report-tab2.png', alt: '5-Tab Governance Report Discipline and Domain Breakdown', caption: 'Hierarchical Discipline → Domain → Category → Criterion table comparing current values against realistic next targets.' }
  ];

  const platesHtml = plates.map((p) => `
        <figure class="plate">
          <a href="../assets/screenshots/${esc(p.file)}" target="_blank" rel="noopener" aria-label="Open full-size ${esc(p.alt)}">
            <img src="../assets/screenshots/${esc(p.file)}" alt="${esc(p.alt)}" loading="lazy" />
          </a>
          <figcaption><b>${esc(p.fig)}</b>${esc(p.caption)}</figcaption>
        </figure>`).join('');

  return `
    <section id="portal" class="front-section" aria-labelledby="portal-heading">
      <div class="container">
        <header class="section-head-full">
          <span class="section-mark">&sect; 2</span>
          <span class="kicker">Interactive Tooling Preview</span>
          <h2 id="portal-heading">Local Command Center &amp; 5-Tab Reports</h2>
          <p>
            Agentic Scorecard ships with an interactive web workbench and 5-tab HTML report generator for reviewing repositories, configuring YAML rubric rules, and triaging structural anomalies.
          </p>
          <div class="callout">
            <div class="callout-title">Hosted Locally &mdash; Not on Static GitHub Pages</div>
            <p>
              This public site is static documentation only. To run the interactive Command Center portal against your own repositories, launch it on your workstation with <code>PYTHONPATH=src/python python -m agentic_scorecard --serve-portal . --port 8765</code> or inside your own self-hosted Docker Compose stack (<code>docker/docker-compose.yml</code>).
            </p>
          </div>
        </header>
        <div class="gallery-grid">${platesHtml}
        </div>
        <div style="margin-top:2.75rem">
          <span class="kicker muted" style="margin-bottom:0.65rem">Reference Configuration Examples</span>
          <ol class="register">
            <li><a class="register-row link-row" href="${REPO_BASE}/examples/lightweight-starter" target="_blank" rel="noopener"><span class="reg-num">01</span><span class="reg-body"><span class="reg-title">Lightweight Starter</span><span class="reg-blurb">Minimal zero-token <code>lite</code> configuration for small utilities, scripts, and prototypes.</span></span><span class="reg-cat">9 Criteria &nearr;</span></a></li>
            <li><a class="register-row link-row" href="${REPO_BASE}/examples/game-and-interactive-app" target="_blank" rel="noopener"><span class="reg-num">02</span><span class="reg-body"><span class="reg-title">Game &amp; Interactive Web App</span><span class="reg-blurb">Component/level rubrics, static-web constraints, and mathematical balance checks.</span></span><span class="reg-cat">Extended &nearr;</span></a></li>
            <li><a class="register-row link-row" href="${REPO_BASE}/examples/full-product-governance" target="_blank" rel="noopener"><span class="reg-num">03</span><span class="reg-body"><span class="reg-title">Full-Stack Product Governance</span><span class="reg-blurb">Dual-track internal repository and external operational telemetry across core disciplines.</span></span><span class="reg-cat">Comprehensive &nearr;</span></a></li>
            <li><a class="register-row link-row" href="${REPO_BASE}/examples/custom-rubric-extension" target="_blank" rel="noopener"><span class="reg-num">04</span><span class="reg-body"><span class="reg-title">Custom Rubric Extension</span><span class="reg-blurb">Add custom disciplines, criteria, and probe hooks via YAML <code>extension.manifest.yaml</code>.</span></span><span class="reg-cat">Extensible &nearr;</span></a></li>
          </ol>
        </div>
      </div>
    </section>`;
}

export function renderRubricCatalogSection(catalogPack, esc) {
  const discs = catalogPack?.disciplines || [];
  let totalDomains = 0;
  let totalCriteria = 0;
  let externalCriteria = 0;

  const rowsHtml = discs.map((d) => {
    const doms = d.domains || [];
    const crits = doms.flatMap((dm) => (dm.categories || []).flatMap((c) => c.criteria || []));
    const hasExt = crits.some((cr) => cr.evidenceSource === 'external-operational');
    const isCore = (d.origin || d.scope || 'core') !== 'extended' && d.scope !== 'extended';
    const scopeLabel = isCore ? 'core' : 'extended';
    totalDomains += doms.length;
    totalCriteria += crits.length;
    externalCriteria += crits.filter((cr) => cr.evidenceSource === 'external-operational').length;

    const critItems = crits.map((cr) => {
      const tiers = (cr.tiers || ['comprehensive']).join(' / ');
      const extTag = cr.evidenceSource === 'external-operational'
        ? '<span class="tag-mono seal">EXTERNAL / OPERATIONAL</span>'
        : '<span class="tag-mono">INTERNAL REPO</span>';
      return `<li><code>${esc(cr.id)}</code> <span>${esc(cr.title)}</span> ${extTag} <span class="tag-mono">${esc(tiers)}</span></li>`;
    }).join('');

    return `
              <tr data-scope="${scopeLabel}" data-ext="${hasExt ? '1' : '0'}" data-search="${esc(`${d.id} ${d.title} ${scopeLabel} ${crits.map((c) => `${c.id} ${c.title}`).join(' ')}`).toLowerCase()}">
                <td><code>${esc(d.id)}</code></td>
                <td>
                  <strong>${esc(d.title)}</strong>
                  <details class="crit-det">
                    <summary>Inspect ${crits.length} criteria &darr;</summary>
                    <ul class="crit-list">${critItems}</ul>
                  </details>
                </td>
                <td><span class="tag-mono ${isCore ? '' : 'seal'}">${isCore ? 'Core' : 'Extended'}</span></td>
                <td>${doms.length}</td>
                <td><strong>${crits.length}</strong></td>
                <td>${hasExt ? '<span class="tag-mono seal">Split (+ External Ops)</span>' : '<span class="tag-mono">Internal Repo</span>'}</td>
              </tr>`;
  }).join('');

  return `
    <section id="rubrics" class="front-section" aria-labelledby="rubrics-heading">
      <div class="container">
        <header class="section-head-full">
          <span class="section-mark">&sect; 3</span>
          <span class="kicker">Open YAML Rubric Corpus</span>
          <h2 id="rubrics-heading">Interactive Rubric Catalog</h2>
          <p>
            Every discipline, domain, category, and criterion is authored once in commented YAML under <code>rubrics/disciplines/</code> and compiled into deterministic evaluation tiers. Browse <strong>${discs.length} disciplines</strong>, <strong>${totalDomains} domains</strong>, and <strong>${totalCriteria} criteria</strong> (${externalCriteria} flagged <code>EXTERNAL / OPERATIONAL</code>).
          </p>
        </header>
        <div class="filter-bar">
          <input id="disc-filter" class="search-input" type="search" placeholder="Filter discipline, domain, or criterion ID..." aria-label="Filter rubric catalog" oninput="filterCatalog()" />
          <button type="button" class="btn-filter active" data-tier="ALL" onclick="filterSiteTier('ALL', this)">All (${discs.length})</button>
          <button type="button" class="btn-filter" data-tier="core" onclick="filterSiteTier('core', this)">Core</button>
          <button type="button" class="btn-filter" data-tier="extended" onclick="filterSiteTier('extended', this)">Extended</button>
          <button type="button" class="btn-filter" data-tier="EXT" onclick="filterSiteTier('EXT', this)">External Ops</button>
        </div>
        <div class="table-wrap">
          <table id="disc-table">
            <thead>
              <tr>
                <th>Discipline ID</th>
                <th>Title &amp; Criteria</th>
                <th>Scope</th>
                <th>Domains</th>
                <th>Criteria</th>
                <th>Evidence Track</th>
              </tr>
            </thead>
            <tbody>${rowsHtml}
            </tbody>
          </table>
        </div>
      </div>
    </section>`;
}
