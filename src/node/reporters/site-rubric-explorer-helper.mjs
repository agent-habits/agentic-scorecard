/**
 * Editorial interactive pipeline schematic, tier-composition scale graphic,
 * portal showcase gallery (with lightbox metadata) & interactive Rubric Catalog helpers
 * for docs/site/index.html. Matches "The Standard" design system. Zero self-scores.
 */

const REPO_BASE = 'https://github.com/agent-habits/agentic-scorecard/tree/main';

export const PIPELINE_STAGES = [
  { num: '01', label: 'Inputs', note: 'The tool reads your source tree, config file, YAML rubric rules, and any optional local operational JSON feeds.' },
  { num: '02', label: 'Evaluate', note: 'Pure Python (>= 3.9) and Node (>= 18) checks inspect files, tests, security, and docs. Local Ollama or Docker LLM review is opt-in.' },
  { num: '03', label: 'Verify', note: 'An anti-inflation audit caps unsupported high scores. SHA-256 plan locks flag unreviewed rubric edits before a PR gate runs.' },
  { num: '04', label: 'Outputs', note: 'It outputs a score, concrete detractors, PR gate verdicts, HTML reports, and SQLite trend history under git-ignored .repo-scoring/.' }
];

export const PORTAL_PLATES = [
  { fig: 'Fig. 2', file: 'portal-dark.png', alt: 'Local Command Center Posture Overview', caption: 'Posture across tracked repositories, showing discipline health, drift flags, and quick actions.' },
  { fig: 'Fig. 3', file: 'portal-rubrics.png', alt: 'Rubrics, Policy and Suggested Diff Studio', caption: 'Inspect YAML rubric rules, tune evaluation dials, and preview suggested config diffs.' },
  { fig: 'Fig. 4', file: 'portal-integrations.png', alt: 'CI, Offline ZIP and Local Operational Adapters Hub', caption: 'Wire GitHub Actions PR gates, build offline ZIP bundles, and connect local JSON telemetry feeds.' },
  { fig: 'Fig. 5', file: 'portal-scan-manager.png', alt: 'Workspace Repositories and Local Ollama Scan Manager', caption: 'Register local repos, check Ollama status, and launch deterministic or model-assisted scans.' },
  { fig: 'Fig. 6', file: 'report-tab1.png', alt: '5-Tab Governance Report Overview and Trends', caption: 'Repository report overview: headline score, trend history, gate verdicts, and top next steps.' },
  { fig: 'Fig. 7', file: 'report-tab2.png', alt: '5-Tab Governance Report Discipline and Domain Breakdown', caption: 'Breakdown by discipline, domain, category, and criterion comparing current scores with realistic targets.' }
];

function formatInlineTitle(raw, esc) {
  return String(raw ?? '')
    .split(/(`[^`]+`)/g)
    .map((part) => (part.startsWith('`') && part.endsWith('`') && part.length > 2)
      ? `<code>${esc(part.slice(1, -1))}</code>`
      : esc(part))
    .join('');
}

export function renderArchitectureSchematicSvg(esc, discCount = 20, critCount = 150) {
  const tabsHtml = PIPELINE_STAGES.map((st, idx) => `
                <button type="button" class="station-tab-btn${idx === 0 ? ' active' : ''}" data-stage-btn="${idx}" role="tab" aria-selected="${idx === 0 ? 'true' : 'false'}" onclick="selectPipelineStage(${idx})">
                  <span class="tab-num">${st.num}</span>
                  <span>${esc(st.label)}</span>
                </button>`).join('');

  return `
          <figure class="schematic-card">
            <div class="schematic-controls" role="tablist" aria-label="Pipeline stages">
              <span class="controls-label">Pipeline Stages:</span>
              <div class="station-pills-bar">${tabsHtml}
              </div>
            </div>
            <div class="schematic-canvas">
              <svg role="img" aria-label="Agentic Scorecard 4-stage governance pipeline" viewBox="0 0 820 126" width="100%" style="display:block;height:auto">
                <defs>
                  <marker id="sc-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                    <path d="M 0 1 L 8 5 L 0 9 z" fill="var(--seal)"/>
                  </marker>
                </defs>
                <g data-stage="0" class="is-active" onclick="selectPipelineStage(0)">
                  <rect class="stage-box" x="6" y="18" width="176" height="90" fill="var(--paper)" stroke="var(--rule-strong)" stroke-width="1.5"/>
                  <rect class="stage-bar" x="6" y="18" width="176" height="4" fill="var(--ink)"/>
                  <text x="20" y="42" font-family="IBM Plex Mono, monospace" font-size="9.5" letter-spacing="1.2" fill="var(--seal)">01 &middot; INPUTS</text>
                  <text x="20" y="64" font-family="Source Serif 4, Georgia, serif" font-size="14" font-weight="600" fill="var(--ink)">Repo + YAML Rubrics</text>
                  <text x="20" y="84" font-family="IBM Plex Sans, sans-serif" font-size="10.5" fill="var(--ink-3)">Single-source taxonomy</text>
                  <text x="20" y="99" font-family="IBM Plex Sans, sans-serif" font-size="10.5" fill="var(--ink-3)">Optional ops JSON feeds</text>
                </g>

                <line x1="184" y1="63" x2="210" y2="63" stroke="var(--seal)" stroke-width="1.5" marker-end="url(#sc-arrow)"/>

                <g data-stage="1" onclick="selectPipelineStage(1)">
                  <rect class="stage-box" x="216" y="18" width="176" height="90" fill="var(--paper)" stroke="var(--rule-strong)" stroke-width="1.5"/>
                  <rect class="stage-bar" x="216" y="18" width="176" height="4" fill="var(--ink)"/>
                  <text x="230" y="42" font-family="IBM Plex Mono, monospace" font-size="9.5" letter-spacing="1.2" fill="var(--seal)">02 &middot; EVALUATE</text>
                  <text x="230" y="64" font-family="Source Serif 4, Georgia, serif" font-size="14" font-weight="600" fill="var(--ink)">Probes + Local LLM</text>
                  <text x="230" y="84" font-family="IBM Plex Sans, sans-serif" font-size="10.5" fill="var(--ink-3)">Zero-dep Python &amp; Node</text>
                  <text x="230" y="99" font-family="IBM Plex Sans, sans-serif" font-size="10.5" fill="var(--ink-3)">Opt-in Ollama / Docker</text>
                </g>

                <line x1="394" y1="63" x2="420" y2="63" stroke="var(--seal)" stroke-width="1.5" marker-end="url(#sc-arrow)"/>

                <g data-stage="2" onclick="selectPipelineStage(2)">
                  <rect class="stage-box" x="426" y="18" width="176" height="90" fill="var(--paper)" stroke="var(--rule-strong)" stroke-width="1.5"/>
                  <rect class="stage-bar" x="426" y="18" width="176" height="4" fill="var(--ink)"/>
                  <text x="440" y="42" font-family="IBM Plex Mono, monospace" font-size="9.5" letter-spacing="1.2" fill="var(--seal)">03 &middot; VERIFY</text>
                  <text x="440" y="64" font-family="Source Serif 4, Georgia, serif" font-size="14" font-weight="600" fill="var(--ink)">Audit + Plan-Lock</text>
                  <text x="440" y="84" font-family="IBM Plex Sans, sans-serif" font-size="10.5" fill="var(--ink-3)">Anti-inflation challenges</text>
                  <text x="440" y="99" font-family="IBM Plex Sans, sans-serif" font-size="10.5" fill="var(--ink-3)">SHA-256 drift check</text>
                </g>

                <line x1="604" y1="63" x2="630" y2="63" stroke="var(--seal)" stroke-width="1.5" marker-end="url(#sc-arrow)"/>

                <g data-stage="3" onclick="selectPipelineStage(3)">
                  <rect class="stage-box" x="636" y="18" width="178" height="90" fill="var(--paper)" stroke="var(--rule-strong)" stroke-width="1.5"/>
                  <rect class="stage-bar" x="636" y="18" width="178" height="4" fill="var(--ink)"/>
                  <text x="650" y="42" font-family="IBM Plex Mono, monospace" font-size="9.5" letter-spacing="1.2" fill="var(--seal)">04 &middot; OUTPUTS</text>
                  <text x="650" y="64" font-family="Source Serif 4, Georgia, serif" font-size="14" font-weight="600" fill="var(--ink)">CLI / PR Gate / Portal</text>
                  <text x="650" y="84" font-family="IBM Plex Sans, sans-serif" font-size="10.5" fill="var(--ink-3)">Local SQLite + HTML tabs</text>
                  <text x="650" y="99" font-family="IBM Plex Sans, sans-serif" font-size="10.5" fill="var(--ink-3)">Git-ignored .repo-scoring/</text>
                </g>
              </svg>
            </div>
            <div class="schematic-note" id="pipeline-stage-note">
              <strong id="pipeline-stage-label">Stage 01 &middot; Inputs</strong>
              <span id="pipeline-stage-text">${esc(PIPELINE_STAGES[0].note)}</span>
            </div>
            <figcaption style="padding-bottom:0.75rem"><b>Fig. 1</b>Deterministic governance pipeline from single-source YAML rubrics to local posture telemetry and PR gates. Select a stage to inspect.</figcaption>
          </figure>`;
}

export function renderTierScaleVisual(tierStats, esc) {
  const rows = (tierStats && tierStats.length) ? tierStats : [
    { id: 'lite', total: 9, internal: 9, external: 0 },
    { id: 'standard', total: 46, internal: 44, external: 2 },
    { id: 'comprehensive', total: 83, internal: 77, external: 6 },
    { id: 'full-catalog', total: 151, internal: 144, external: 7 }
  ];
  const maxTotal = Math.max(...rows.map((r) => r.total), 1);

  const barsHtml = rows.map((r) => {
    const intPct = ((r.internal / maxTotal) * 100).toFixed(2);
    const extPct = ((r.external / maxTotal) * 100).toFixed(2);
    const extTitle = r.external ? ` (${r.internal} internal, ${r.external} external)` : ` (${r.internal} internal)`;
    return `
              <div class="tier-bar-row" title="${esc(r.id)}: ${r.total} criteria${esc(extTitle)}">
                <span class="tier-bar-label">${esc(r.id)}</span>
                <div class="tier-bar-track" aria-hidden="true">
                  <span class="tier-seg-int" style="width:${intPct}%"></span>
                  ${r.external ? `<span class="tier-seg-ext" style="width:${extPct}%"></span>` : ''}
                </div>
                <span class="tier-bar-val">${r.total} crits</span>
              </div>`;
  }).join('');

  return `
          <figure class="tier-scale">
            <div class="tier-scale-head">
              <span class="kicker muted">Evaluation Depth by Evidence Track</span>
              <span class="tier-legend">
                <span><i class="legend-swatch int"></i>Internal Repo</span>
                <span><i class="legend-swatch ext"></i>External Ops</span>
              </span>
            </div>${barsHtml}
            <figcaption><b>Fig. 1</b>Proportional criterion count across evaluation profiles, distinguishing repository checks from external operational feeds.</figcaption>
          </figure>`;
}

export function renderPortalShowcaseSection(esc) {
  const platesHtml = PORTAL_PLATES.map((p, idx) => `
        <figure class="plate">
          <a href="../assets/screenshots/${esc(p.file)}" onclick="return openLightbox(${idx})" aria-label="Enlarge ${esc(p.fig)}: ${esc(p.alt)}">
            <img src="../assets/screenshots/${esc(p.file)}" alt="${esc(p.alt)}" loading="lazy" />
          </a>
          <figcaption><b>${esc(p.fig)}</b>${esc(p.caption)}</figcaption>
        </figure>`).join('');

  return `
    <section id="portal" class="front-section" aria-labelledby="portal-heading">
      <div class="container">
        <header class="section-head-full">
          <span class="section-mark">&sect; 3</span>
          <span class="kicker">Interactive Tooling Preview</span>
          <h2 id="portal-heading">Local Command Center &amp; 5-Tab Reports</h2>
          <p>
            Agentic Scorecard ships with an interactive web workbench and 5-tab HTML report generator for reviewing repositories, configuring YAML rubric rules, and triaging structural anomalies. Select any plate to inspect it full-size.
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
        <div style="margin-top:3rem">
          <span class="kicker muted" style="display:block;margin-bottom:0.75rem">Reference Configuration Examples</span>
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
  let liteCount = 0;
  let stdCount = 0;

  const rowsHtml = discs.map((d) => {
    const doms = d.domains || [];
    const crits = doms.flatMap((dm) => (dm.categories || []).flatMap((c) => c.criteria || []));
    const hasExt = crits.some((cr) => cr.evidenceSource === 'external-operational');
    const isCore = (d.origin || d.scope || 'core') !== 'extended' && d.scope !== 'extended';
    const scopeLabel = isCore ? 'core' : 'extended';
    const tierSet = new Set(crits.flatMap((cr) => cr.tiers || ['comprehensive']));
    const rowLite = isCore ? crits.filter((cr) => (cr.tiers || []).includes('lite')).length : 0;
    const rowStd = isCore ? crits.filter((cr) => (cr.tiers || []).includes('standard')).length : 0;
    if (isCore && tierSet.has('lite')) liteCount += rowLite;
    if (isCore && tierSet.has('standard')) stdCount += rowStd;

    totalDomains += doms.length;
    totalCriteria += crits.length;
    externalCriteria += crits.filter((cr) => cr.evidenceSource === 'external-operational').length;

    const critItems = crits.map((cr) => {
      const tiers = (cr.tiers || ['comprehensive']).join(' / ');
      const extTag = cr.evidenceSource === 'external-operational'
        ? '<span class="tag-mono seal">EXTERNAL / OPERATIONAL</span>'
        : '<span class="tag-mono">INTERNAL REPO</span>';
      return `<li><code>${esc(cr.id)}</code> <span>${formatInlineTitle(cr.title, esc)}</span> ${extTag} <span class="tag-mono">${esc(tiers)}</span></li>`;
    }).join('');

    const tiersAttr = [...tierSet].join(',');
    const searchText = `${d.id} ${d.title} ${scopeLabel} ${crits.map((c) => `${c.id} ${c.title}`).join(' ')}`.replace(/`/g, '').toLowerCase();
    return `
              <tr data-scope="${scopeLabel}" data-ext="${hasExt ? '1' : '0'}" data-tiers="${esc(tiersAttr)}" data-crits="${crits.length}" data-lite-crits="${rowLite}" data-std-crits="${rowStd}" data-search="${esc(searchText)}">
                <td><code>${esc(d.id)}</code></td>
                <td>
                  <strong>${formatInlineTitle(d.title, esc)}</strong>
                  <details class="crit-det">
                    <summary>Inspect ${crits.length} criteria</summary>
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
    <section id="catalog" class="front-section last" aria-labelledby="rubrics-heading">
      <div class="container">
        <header class="section-head-full">
          <span class="section-mark">&sect; 2</span>
          <span class="kicker">Open YAML Rubric Corpus</span>
          <h2 id="rubrics-heading">Interactive Rubric Catalog</h2>
          <p>
            Every discipline, domain, category, and criterion is authored once in commented YAML under <code>rubrics/disciplines/</code> and compiled into deterministic evaluation tiers. Browse <strong>${discs.length} disciplines</strong>, <strong>${totalDomains} domains</strong>, and <strong>${totalCriteria} criteria</strong> (${externalCriteria} flagged <code>EXTERNAL / OPERATIONAL</code>).
          </p>
        </header>
        <div class="filter-strip">
          <div class="filter-bar">
            <input id="disc-filter" class="search-input" type="search" placeholder="Filter ID, title, or criterion..." aria-label="Filter rubric catalog" oninput="filterCatalog()" />
            <div class="station-pills-bar" role="group" aria-label="Filter rubric catalog by scope or tier">
              <button type="button" class="station-tab-btn btn-filter active" data-tier="ALL" onclick="filterSiteTier('ALL', this)">All (${discs.length})</button>
              <button type="button" class="station-tab-btn btn-filter" data-tier="core" onclick="filterSiteTier('core', this)">Core</button>
              <button type="button" class="station-tab-btn btn-filter" data-tier="extended" onclick="filterSiteTier('extended', this)">Extended</button>
              <button type="button" class="station-tab-btn btn-filter" data-tier="lite" onclick="filterSiteTier('lite', this)">Lite (${liteCount})</button>
              <button type="button" class="station-tab-btn btn-filter" data-tier="standard" onclick="filterSiteTier('standard', this)">Standard (${stdCount})</button>
              <button type="button" class="station-tab-btn btn-filter" data-tier="EXT" onclick="filterSiteTier('EXT', this)">External Ops</button>
            </div>
          </div>
          <div class="catalog-meta">
            <span id="catalog-count" class="kicker muted">Showing ${discs.length} of ${discs.length} disciplines (${totalCriteria} criteria)</span>
            <button id="toggle-expand-btn" type="button" class="station-tab-btn" style="border-right:1px solid var(--rule)" onclick="toggleAllCriteria(this)">Expand All Criteria</button>
          </div>
        </div>
        <div class="table-wrap">
          <table id="disc-table">
            <thead>
              <tr><th>Discipline ID</th><th>Title &amp; Criteria</th><th>Scope</th><th>Domains</th><th>Criteria</th><th>Evidence Track</th></tr>
            </thead>
            <tbody>${rowsHtml}
            </tbody>
          </table>
        </div>
      </div>
    </section>`;
}
