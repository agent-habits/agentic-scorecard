/**
 * Ways to Use hub (`ways-to-use.html`) and 4 focused individual guide sub-pages (`guides/*.html`).
 * Delegates exhaustive specs to the GitHub repository and interactive portal docs to `/help/*`.
 */

import { renderSiteInteractiveScript } from './site-interactive-script.mjs';
import {
  REPO_BLOB_URL,
  SITE_URL,
  WIKI_URL,
  escapeHtml,
  renderBreadcrumbs,
  renderCodeBlock,
  renderPageHead,
  renderPagination,
  renderSiteFooter,
  renderSiteHeader
} from './site-layout-helper.mjs';
import { CONSOLE_GUIDE_PLATES, PIPELINE_STAGES, renderArchitectureSchematicSvg } from './site-rubric-explorer-helper.mjs';

function guideShell({ slug, title, kicker, lead, description, styles, bodyHtml, prev, next, plates = [] }) {
  const esc = escapeHtml;
  const lb = plates.length
    ? `<dialog id="plate-lightbox" class="lightbox" aria-label="Screenshot viewer"><div class="lb-bar"><strong id="lb-fig" class="kicker">Fig. 1</strong><div class="lb-controls"><button type="button" class="station-tab-btn" onclick="stepLightbox(-1)" aria-label="Previous screenshot">&larr; Prev</button><button type="button" class="station-tab-btn" onclick="stepLightbox(1)" aria-label="Next screenshot">Next &rarr;</button><button type="button" class="station-tab-btn" onclick="closeLightbox()" aria-label="Close lightbox">Close &times;</button></div></div><div class="lb-body"><img id="lb-img" src="" alt="" /></div><div class="lb-foot"><span id="lb-caption"></span><a id="lb-raw" href="#" target="_blank" rel="noopener" class="kicker">Open Raw PNG &nearr;</a></div></dialog>`
    : '';
  return `<!doctype html>
<html lang="en">
${renderPageHead({ title: `${title} — Agentic Scorecard`, description, canonical: `${SITE_URL}guides/${slug}`, styles, depth: 1, esc })}
<body id="top">
  <a href="#main-content" class="skip-link">Skip to content</a>
  ${renderSiteHeader('ways', 1)}
  <main id="main-content">
    <section class="title-page subpage">
      <div class="container">
        ${renderBreadcrumbs([{ label: 'Home', href: '../index.html' }, { label: 'Ways to Use', href: '../ways-to-use.html' }, { label: title }])}
        <div class="title-main">
          <span class="kicker">${esc(kicker)}</span>
          <h1 class="title" style="margin-top:0.5rem">${esc(title)}</h1>
          <hr class="rule-double title-rule" />
          <p class="title-lead">${lead}</p>
        </div>
      </div>
    </section>
    ${bodyHtml}
    ${renderPagination(prev, next)}
  </main>
  ${lb}
  ${renderSiteFooter(1)}
  <script>${renderSiteInteractiveScript({ plates, depth: 1 })}</script>
</body>
</html>`;
}

export function renderWaysToUsePage({ styles }) {
  const esc = escapeHtml;
  const desc = 'Choose how to run Agentic Scorecard: Governance Console, Python or Node CLI, machine-readable reports, or opt-in CI and Docker.';
  return `<!doctype html>
<html lang="en">
${renderPageHead({ title: 'Ways to Use — Agentic Scorecard', description: desc, canonical: `${SITE_URL}ways-to-use.html`, styles, depth: 0, esc })}
<body id="top">
  <a href="#main-content" class="skip-link">Skip to content</a>
  ${renderSiteHeader('ways', 0)}
  <main id="main-content">
    <section class="title-page subpage">
      <div class="container">
        ${renderBreadcrumbs([{ label: 'Home', href: 'index.html' }, { label: 'Ways to Use' }])}
        <div class="title-main">
          <span class="kicker">Adoption Pathways</span>
          <h1 class="title" style="margin-top:0.5rem">Ways to <em>Use</em></h1>
          <hr class="rule-double title-rule" />
          <p class="title-lead">
            Every workflow runs the same deterministic pipeline against your repository. Pick the brief guide that fits your team today.
          </p>
        </div>
      </div>
    </section>

    <section class="front-section" aria-labelledby="pipeline-heading">
      <div class="container">
        <header class="section-head-full">
          <span class="section-mark">&sect; 1</span>
          <span class="kicker">Four-Stage Pipeline</span>
          <h2 id="pipeline-heading">How Every Evaluation Runs</h2>
          <p>Select any stage below to inspect its inputs, verification step, and outputs.</p>
        </header>
        ${renderArchitectureSchematicSvg(esc)}
      </div>
    </section>

    <section class="front-section last" aria-labelledby="guides-dir-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 2</span>
          <span class="kicker">Focused Guides</span>
          <h2 id="guides-dir-heading">Choose Your Interface</h2>
          <p>Each guide stays brief here and links straight to the authoritative repository docs or local Console Help.</p>
        </header>
        <ol class="register">
          <li><a class="register-row link-row" href="guides/governance-console.html"><span class="reg-num">01</span><span class="reg-body"><span class="reg-title">Governance Console</span><span class="reg-blurb">Interactive local web app with presets, dials, scope cascade resets, impact previews, Reading Rooms, and AI Copilot diff cards.</span></span><span class="reg-cat">Guide &rarr;</span></a></li>
          <li><a class="register-row link-row" href="guides/cli.html"><span class="reg-num">02</span><span class="reg-body"><span class="reg-title">Python &amp; Node CLI</span><span class="reg-blurb">Run local scans, explain config inheritance, check rubric readability, and scaffold new Markdown criteria.</span></span><span class="reg-cat">Guide &rarr;</span></a></li>
          <li><a class="register-row link-row" href="guides/machine-readable-reports.html"><span class="reg-num">03</span><span class="reg-body"><span class="reg-title">Machine-Readable Reports</span><span class="reg-blurb">Export JSON, YAML, pure-scores CSV, full scorecard CSV, and compact coding-agent briefs.</span></span><span class="reg-cat">Guide &rarr;</span></a></li>
          <li><a class="register-row link-row" href="guides/ci-and-docker.html"><span class="reg-num">04</span><span class="reg-body"><span class="reg-title">CI, Docker &amp; Offline ZIP</span><span class="reg-blurb">Optional human-opt-in GitHub Actions, self-hosted Docker Compose stacks, and air-gapped rubric bundles.</span></span><span class="reg-cat">Guide &rarr;</span></a></li>
          <li><a class="register-row link-row" href="agent-quickstart.html"><span class="reg-num">05</span><span class="reg-body"><span class="reg-title">Agent Quickstart Guide</span><span class="reg-blurb">Copy one prompt for Cursor, Claude Code, Codex, Antigravity, or Copilot with read-only safety constraints.</span></span><span class="reg-cat">Adopt &rarr;</span></a></li>
        </ol>
      </div>
    </section>

    ${renderPagination({ href: 'habits.html', label: 'The Seven Agent Habits' }, { href: 'rubrics.html', label: 'Rubric Reading Rooms' })}
  </main>
  ${renderSiteFooter(0)}
  <script>${renderSiteInteractiveScript({ stages: PIPELINE_STAGES, depth: 0 })}</script>
</body>
</html>`;
}

export function renderGuidePages({ stylesDepth1 }) {
  const esc = escapeHtml;
  const platesHtml = CONSOLE_GUIDE_PLATES.map((p, i) => `
        <figure class="plate">
          <a href="../../assets/screenshots/${esc(p.file)}" onclick="return openLightbox(${i})" aria-label="Enlarge ${esc(p.fig)}: ${esc(p.alt)}">
            <img src="../../assets/screenshots/${esc(p.file)}" alt="${esc(p.alt)}" width="1440" height="900" loading="lazy" />
          </a>
          <figcaption><b>${esc(p.fig)}</b>${esc(p.caption)}</figcaption>
        </figure>`).join('');

  const consoleBody = `
    <section class="front-section"><div class="container section-grid">
      <header class="section-head"><span class="section-mark">&sect; 1</span><span class="kicker">Launch Locally</span><h2>Start in One Command</h2><p>Opens a single-pane local web workbench on your workstation.</p></header>
      <div>
        ${renderCodeBlock('Launch the Governance Console', 'python scorecard.py --serve-portal . --port 8765')}
        <ol class="register">
          <li><div class="register-row"><span class="reg-num">01</span><div class="reg-body"><span class="reg-title">Governance Cockpit &amp; Presets</span><span class="reg-blurb">Switch between 4 named presets, enforcement modes, evaluation depth, and target reference score with a 6-layer cascade pill bar and 1-click Reset.</span></div><span class="reg-cat">Policy</span></div></li>
          <li><div class="register-row"><span class="reg-num">02</span><div class="reg-body"><span class="reg-title">Live Impact Preview &amp; Reading Rooms</span><span class="reg-blurb">Simulate score and finding deltas before saving. Read discipline, domain, and criterion guides overlaid with live violations.</span></div><span class="reg-cat">Inspect</span></div></li>
          <li><div class="register-row"><span class="reg-num">03</span><div class="reg-body"><span class="reg-title">AI Copilot Policy Diff Cards</span><span class="reg-blurb">Translate plain-English team intent into reviewable before/after policy diffs (org, repo, or component). Changes only apply after explicit human approval.</span></div><span class="reg-cat">Co-Author</span></div></li>
          <li><div class="register-row"><span class="reg-num">04</span><div class="reg-body"><span class="reg-title">Hierarchical Component Trees &amp; Rollups</span><span class="reg-blurb">Browse nested multi-level monorepo components, N-layer policy overrides, weighted 30/70 rollups, selective subtree scans, and per-component agent briefs.</span></div><span class="reg-cat">Components</span></div></li>
        </ol>
        <div class="callout"><div class="callout-title">Deep Portal Docs Live Inside /help/*</div><p>Open the running Console&rsquo;s built-in <strong>Help &amp; Docs</strong> section (<code>/help/*</code>) for the interactive Onboarding checklist, Glossary, live OpenAPI 3.1 explorer, MCP server setup/tester, and AI Copilot settings.</p></div>
      </div>
    </div></section>
    <section class="front-section last"><div class="container"><div class="gallery-grid">${platesHtml}</div></div></section>`;

  const cliBody = `
    <section class="front-section last"><div class="container section-grid">
      <header class="section-head"><span class="section-mark">&sect; 1</span><span class="kicker">Cross-Platform CLI</span><h2>Scan, Explain &amp; Author</h2><p>Python (&ge; 3.9) is primary; Node (&ge; 18) is kept in lockstep parity.</p></header>
      <div>
        ${renderCodeBlock('Baseline Scan & Report', 'python scorecard.py --target . --feedback-report')}
        ${renderCodeBlock('Human-First Config & Presets', 'python scorecard.py --config presets\npython scorecard.py --target . --config explain\npython scorecard.py --target . --config export-yaml')}
        ${renderCodeBlock('Hierarchical Components & Scoped Briefs', 'python scorecard.py --target . --score-components --rollup-report\npython scorecard.py --target . --config explain --component src/portal\npython scorecard.py --target . --export-agent-report brief.md --component src/portal')}
        ${renderCodeBlock('Markdown Rubric Readability & Scaffolding', 'python scorecard.py --human-readability\npython scorecard.py --scaffold-criterion my.domain.rule --title "Rule Title"')}
        ${renderCodeBlock('Companion Node.js CLI', 'node src/node/bin/agentic-scorecard.mjs --target . --mode once --profile standard')}
        <ul class="dl-list">
          <li><a href="${REPO_BLOB_URL}/README.md" target="_blank" rel="noopener">Full CLI Flag Reference (README.md) &nearr;</a><span class="tag-mono">GitHub</span></li>
          <li><a href="${REPO_BLOB_URL}/rubrics/source/RUBRIC_FORMAT_SPEC.md" target="_blank" rel="noopener">Markdown Rubric Format Specification &nearr;</a><span class="tag-mono">Spec</span></li>
          <li><a href="${WIKI_URL}/01-Quickstart-and-Adoption-Guide.md" target="_blank" rel="noopener">01 &mdash; Quickstart &amp; Adoption Guide &nearr;</a><span class="tag-mono">Wiki</span></li>
        </ul>
      </div>
    </div></section>`;

  const reportsBody = `
    <section class="front-section last"><div class="container section-grid">
      <header class="section-head"><span class="section-mark">&sect; 1</span><span class="kicker">Structured Outputs</span><h2>Export for Pipelines &amp; Agents</h2><p>Every scan emits identical canonical values across human and machine-readable formats.</p></header>
      <div>
        ${renderCodeBlock('JSON, YAML, CSV & Agent Brief Exports', 'python scorecard.py --target . --profile standard --format json -o report.json\npython scorecard.py --target . --profile standard --format yaml -o report.yaml\npython scorecard.py --target . --profile standard --format scores-csv -o scores.csv\npython scorecard.py --target . --profile standard --format csv -o scorecard.csv\npython scorecard.py --target . --export-agent-report brief.yaml')}
        <ul class="dl-list">
          <li><a href="${REPO_BLOB_URL}/docs/MACHINE_READABLE_REPORT_FORMATS.md" target="_blank" rel="noopener">Machine-Readable Report Formats Spec &nearr;</a><span class="tag-mono">Spec</span></li>
          <li><a href="${REPO_BLOB_URL}/examples/machine-readable-reports/README.md" target="_blank" rel="noopener">Sample Export Files &amp; Schemas &nearr;</a><span class="tag-mono">Examples</span></li>
        </ul>
      </div>
    </div></section>`;

  const ciBody = `
    <section class="front-section last"><div class="container section-grid">
      <header class="section-head"><span class="section-mark">&sect; 1</span><span class="kicker">Automation &amp; Packaging</span><h2>CI, Docker &amp; Air-Gapped Kits</h2><p>Keep PR automation opt-in and local-first so teams control cost and enforcement.</p></header>
      <div>
        <div class="callout" style="margin:0 0 1.25rem"><div class="callout-title">Human Opt-In Required for GitHub Actions</div><p>GitHub-hosted runners have no LLM out of the box and consume runner minutes. Default workflows stay deterministic (<code>--static-only</code>); live AI review and blocking <code>--check</code> flags require explicit human controller opt-in.</p></div>
        ${renderCodeBlock('Self-Hosted Docker Compose Stack', '# Using host Ollama or static checks:\npython scorecard.py docker --target . --mode byo-host\n\n# Or with a bundled Ollama container:\npython scorecard.py docker --target . --mode bundled-llm')}
        ${renderCodeBlock('Air-Gapped Offline ZIP Bundle', 'python scorecard.py --export-zip --zip-tier standard')}
        <ul class="dl-list">
          <li><a href="${REPO_BLOB_URL}/docker/README.md" target="_blank" rel="noopener">Docker Compose Stack Guide (docker/README.md) &nearr;</a><span class="tag-mono">Docker</span></li>
          <li><a href="${REPO_BLOB_URL}/docs/PACKAGING_AND_DISTRIBUTION.md" target="_blank" rel="noopener">Packaging &amp; Distribution (PyPI/npm Coming Soon) &nearr;</a><span class="tag-mono">Spec</span></li>
          <li><a href="${WIKI_URL}/03-Scoring-Routines-and-PR-Gating.md" target="_blank" rel="noopener">03 &mdash; Scoring Routines &amp; PR Gating &nearr;</a><span class="tag-mono">Wiki</span></li>
        </ul>
      </div>
    </div></section>`;

  return {
    'governance-console.html': guideShell({ slug: 'governance-console.html', title: 'Governance Console', kicker: 'Interactive Workbench', lead: 'Launch the local Governance Console to tune named presets, preview policy impact, read full discipline narratives, and approve AI Copilot policy diffs.', description: 'Brief guide to the local Agentic Scorecard Governance Console.', styles: stylesDepth1, bodyHtml: consoleBody, prev: { href: '../ways-to-use.html', label: 'Ways to Use' }, next: { href: 'cli.html', label: 'Python & Node CLI' }, plates: CONSOLE_GUIDE_PLATES }),
    'cli.html': guideShell({ slug: 'cli.html', title: 'Python & Node CLI', kicker: 'Command-Line Interface', lead: 'Run deterministic or model-assisted scans from any shell with zero third-party runtime dependencies.', description: 'Quick CLI guide covering scans, config explain, YAML export, and rubric authoring.', styles: stylesDepth1, bodyHtml: cliBody, prev: { href: 'governance-console.html', label: 'Governance Console' }, next: { href: 'machine-readable-reports.html', label: 'Machine-Readable Reports' } }),
    'machine-readable-reports.html': guideShell({ slug: 'machine-readable-reports.html', title: 'Machine-Readable Reports', kicker: 'Structured Exports', lead: 'Feed clean JSON, YAML, CSV, and agent-brief exports into dashboards, spreadsheets, or coding agents.', description: 'Overview of JSON, YAML, CSV, and agent-brief report exports.', styles: stylesDepth1, bodyHtml: reportsBody, prev: { href: 'cli.html', label: 'Python & Node CLI' }, next: { href: 'ci-and-docker.html', label: 'CI, Docker & Offline ZIP' } }),
    'ci-and-docker.html': guideShell({ slug: 'ci-and-docker.html', title: 'CI, Docker & Offline ZIP', kicker: 'Self-Hosted & Opt-In Automation', lead: 'Run locally in Docker, export air-gapped ZIP bundles, or opt into static GitHub Actions checks with explicit human approval.', description: 'Overview of optional GitHub Actions CI, Docker Compose, and offline ZIP bundles.', styles: stylesDepth1, bodyHtml: ciBody, prev: { href: 'machine-readable-reports.html', label: 'Machine-Readable Reports' }, next: { href: '../agent-quickstart.html', label: 'Agent Quickstart Guide' } })
  };
}
