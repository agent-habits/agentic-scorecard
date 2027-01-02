/**
 * Evergreen landing showcase (`index.html`) and dedicated concept page (`philosophy.html`).
 * Zero volatile criterion dumps, zero slop words, consistent "Governance Console" naming.
 */

import { renderSiteInteractiveScript } from './site-interactive-script.mjs';
import {
  SITE_URL,
  escapeHtml,
  renderBreadcrumbs,
  renderCodeBlock,
  renderPageHead,
  renderPagination,
  renderSiteFooter,
  renderSiteHeader
} from './site-layout-helper.mjs';

export const CURATED_HOME_PLATES = [
  { fig: 'Fig. 1', file: 'portal-dark.png', alt: 'Governance Console Posture Overview', caption: 'Cross-repository posture overview showing discipline health, drift flags, and quick triage actions.' },
  { fig: 'Fig. 2', file: 'portal-rubrics.png', alt: 'Governance Cockpit, Presets and Rubric Reading Rooms', caption: 'Named presets, plain-English dials, scope cascade resets, and Markdown-backed Rubric Reading Rooms.' },
  { fig: 'Fig. 3', file: 'portal-scan-manager.png', alt: 'Workspace Repositories and Local Scan Manager', caption: 'Register local repositories, verify Ollama availability, and launch deterministic or model-assisted scans.' },
  { fig: 'Fig. 4', file: 'report-tab1.png', alt: '5-Tab Governance Report Overview and Trends', caption: 'Repository report overview pairing observational scores with trend history and top next steps.' }
];

export function renderIndexPage({ styles, schemaVer }) {
  const esc = escapeHtml;
  const badgeSnippet = '[![Practices Effective Agent Habits](https://agent-habits.github.io/assets/badges/practices-agent-habits.svg)](https://agent-habits.github.io/)';
  const desc = 'Human-Above-the-Loop governance for repositories built with AI coding agents. Concrete evidence, readable Markdown standards, and local posture tracking.';

  const platesHtml = CURATED_HOME_PLATES.map((p, idx) => `
        <figure class="plate">
          <a href="../assets/screenshots/${esc(p.file)}" onclick="return openLightbox(${idx})" aria-label="Enlarge ${esc(p.fig)}: ${esc(p.alt)}">
            <img src="../assets/screenshots/${esc(p.file)}" alt="${esc(p.alt)}" width="1440" height="900" loading="lazy" />
          </a>
          <figcaption><b>${esc(p.fig)}</b>${esc(p.caption)}</figcaption>
        </figure>`).join('');

  return `<!doctype html>
<html lang="en">
${renderPageHead({ title: 'Agentic Scorecard — Agentic Systems Habits', description: desc, canonical: SITE_URL, styles, depth: 0, esc })}
<body id="top">
  <a href="#main-content" class="skip-link">Skip to content</a>
  ${renderSiteHeader('home', 0)}
  <main id="main-content">
    <section class="title-page">
      <div class="container title-grid">
        <div class="title-meta">
          <span class="kicker">Agent Habits Extension</span>
          <span class="kicker muted">Human-Above-the-Loop</span>
          <span class="kicker muted">Schema v${esc(schemaVer)} &middot; MIT</span>
        </div>
        <div class="title-main">
          <h1 class="title">Agentic <em>Scorecard</em></h1>
          <hr class="rule-double title-rule" />
          <p class="title-lead">
            AI agents write code faster than humans can inspect every diff. <strong>Agentic Scorecard</strong> reads your repo, checks explicit Markdown standards, scores posture with file evidence, and outputs clear next steps.
          </p>
          <div class="title-actions">
            <a href="ways-to-use.html" class="btn btn-primary">Ways to Use <span aria-hidden="true">&rarr;</span></a>
            <a href="agent-quickstart.html" class="btn btn-secondary">Implement with an Agent</a>
            <a href="philosophy.html" class="btn btn-secondary">Read the Philosophy</a>
          </div>
        </div>
      </div>
    </section>

    <section id="portal" class="front-section" aria-labelledby="portal-heading">
      <div class="container">
        <header class="section-head-full">
          <span class="section-mark">&sect; 1</span>
          <span class="kicker">Interactive Preview</span>
          <h2 id="portal-heading">Governance Console &amp; 5-Tab Reports</h2>
          <p>
            Run the local Governance Console on your workstation to tune policy presets, read discipline guides, launch scans, and review findings. Select any plate to inspect it full-size.
          </p>
        </header>
        <div class="gallery-grid">${platesHtml}
        </div>
      </div>
    </section>

    <section id="pillars" class="front-section" aria-labelledby="pillars-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 2</span>
          <span class="kicker">Enduring Design</span>
          <h2 id="pillars-heading">Four Core Pillars</h2>
          <p>
            Built for teams moving from manual diff review to explicit, auditable repository governance.
          </p>
        </header>
        <ol class="register">
          <li><div class="register-row"><span class="reg-num">01</span><div class="reg-body"><span class="reg-title">Evidence Over Vibes</span><span class="reg-blurb">Every score cites concrete file paths, metrics, or operational feeds. Unsupported claims are capped automatically.</span></div><span class="reg-cat">Audit</span></div></li>
          <li><div class="register-row"><span class="reg-num">02</span><div class="reg-body"><span class="reg-title">Observational Posture First</span><span class="reg-blurb">Scoring reports what it finds without dictating decisions. Blocking PR gates stay opt-in under explicit org policy.</span></div><span class="reg-cat">Posture</span></div></li>
          <li><div class="register-row"><span class="reg-num">03</span><div class="reg-body"><span class="reg-title">Human-First Markdown Rubrics</span><span class="reg-blurb">Standards live in readable Markdown files with plain-English rationale, trade-offs, and annotated references.</span></div><span class="reg-cat">Clarity</span></div></li>
          <li><div class="register-row"><span class="reg-num">04</span><div class="reg-body"><span class="reg-title">Local-First &amp; Zero Runtime Bloat</span><span class="reg-blurb">Pure Python (&ge; 3.9) and Node (&ge; 18) standard libraries run offline. Local Ollama or Docker AI review is optional.</span></div><span class="reg-cat">Portable</span></div></li>
        </ol>
      </div>
    </section>

    <section id="explore" class="front-section" aria-labelledby="explore-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 3</span>
          <span class="kicker">Navigate the Site</span>
          <h2 id="explore-heading">Explore by Topic</h2>
          <p>
            Each concept, guide, and discipline has its own fast, shareable page.
          </p>
        </header>
        <ol class="register">
          <li><a class="register-row link-row" href="philosophy.html"><span class="reg-num">01</span><span class="reg-body"><span class="reg-title">Philosophy &amp; Human-First Governance</span><span class="reg-blurb">Human-Above-the-Loop model, observational posture vs. opt-in policies, orthogonal ranks, and human-first policy ergonomics.</span></span><span class="reg-cat">Read &rarr;</span></a></li>
          <li><a class="register-row link-row" href="habits.html"><span class="reg-num">02</span><span class="reg-body"><span class="reg-title">The Seven Agent Habits</span><span class="reg-blurb">Verbatim Agent Habits principles mapped to repository checks and operational telemetry evidence.</span></span><span class="reg-cat">Read &rarr;</span></a></li>
          <li><a class="register-row link-row" href="ways-to-use.html"><span class="reg-num">03</span><span class="reg-body"><span class="reg-title">Ways to Use</span><span class="reg-blurb">Interactive pipeline overview plus focused guides for the Governance Console, CLI, reports, CI, and Docker.</span></span><span class="reg-cat">Guides &rarr;</span></a></li>
          <li><a class="register-row link-row" href="rubrics.html"><span class="reg-num">04</span><span class="reg-body"><span class="reg-title">Rubric Reading Rooms</span><span class="reg-blurb">Browse every discipline, domain, and criterion with fast global search and deep-linkable Markdown narratives.</span></span><span class="reg-cat">Browse &rarr;</span></a></li>
          <li><a class="register-row link-row" href="agent-quickstart.html"><span class="reg-num">05</span><span class="reg-body"><span class="reg-title">Agent Quickstart Guide</span><span class="reg-blurb">Paste one URL into your coding agent for read-only setup, starter config, and opt-in CI disclosure.</span></span><span class="reg-cat">Adopt &rarr;</span></a></li>
        </ol>
      </div>
    </section>

    <section id="badge" class="front-section last" aria-labelledby="badge-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 4</span>
          <span class="kicker">Signal Your Design Intent</span>
          <h2 id="badge-heading">Adopt the Agent Habits Badge</h2>
          <p>
            Display the badge in your README to signal bounded authority, explicit constraints, and visible accountability.
          </p>
        </header>
        <div class="badge-block">
          <div class="badge-specimen">
            <img src="../assets/badges/practices-agent-habits.svg" alt="Practices Effective Agent Habits" width="270" height="38" />
          </div>
          ${renderCodeBlock('Markdown for your README', badgeSnippet, true)}
          <p style="font-size:0.85rem;color:var(--ink-3);margin-bottom:0">
            Badge usage is self-attested. <a href="https://agent-habits.github.io/badge/usage/" target="_blank" rel="noopener">Read the badge usage guidelines</a>.
          </p>
        </div>
      </div>
    </section>
  </main>

  <dialog id="plate-lightbox" class="lightbox" aria-label="Governance Console screenshot viewer">
    <div class="lb-bar">
      <strong id="lb-fig" class="kicker">Fig. 1</strong>
      <div class="lb-controls">
        <button type="button" class="station-tab-btn" onclick="stepLightbox(-1)" aria-label="Previous screenshot">&larr; Prev</button>
        <button type="button" class="station-tab-btn" onclick="stepLightbox(1)" aria-label="Next screenshot">Next &rarr;</button>
        <button type="button" class="station-tab-btn" onclick="closeLightbox()" aria-label="Close lightbox">Close &times;</button>
      </div>
    </div>
    <div class="lb-body"><img id="lb-img" src="" alt="" /></div>
    <div class="lb-foot"><span id="lb-caption"></span><a id="lb-raw" href="#" target="_blank" rel="noopener" class="kicker">Open Raw PNG &nearr;</a></div>
  </dialog>

  ${renderSiteFooter(0)}
  <script>${renderSiteInteractiveScript({ plates: CURATED_HOME_PLATES, depth: 0, isHome: true })}</script>
</body>
</html>`;
}

export function renderPhilosophyPage({ styles }) {
  const esc = escapeHtml;
  const desc = 'Why Agentic Scorecard moves humans above the loop with observational scoring, orthogonal ranks, explainable parameters, and human-first policy ergonomics.';
  return `<!doctype html>
<html lang="en">
${renderPageHead({ title: 'Philosophy — Agentic Scorecard', description: desc, canonical: `${SITE_URL}philosophy.html`, styles, depth: 0, esc })}
<body id="top">
  <a href="#main-content" class="skip-link">Skip to content</a>
  ${renderSiteHeader('philosophy', 0)}
  <main id="main-content">
    <section class="title-page subpage">
      <div class="container">
        ${renderBreadcrumbs([{ label: 'Home', href: 'index.html' }, { label: 'Philosophy' }])}
        <div class="title-main">
          <span class="kicker">Core Thesis</span>
          <h1 class="title" style="margin-top:0.5rem">Review the System, <em>Not Every Line</em></h1>
          <hr class="rule-double title-rule" />
          <p class="title-lead">
            Compilers ended manual assembly review. Clear, human-readable governance standards end rubber-stamped pull requests.
          </p>
        </div>
      </div>
    </section>

    <section class="front-section" aria-labelledby="loop-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 1</span>
          <span class="kicker">Authority Model</span>
          <h2 id="loop-heading">Human-in-the-Loop vs. Above-the-Loop</h2>
          <p>
            When coding agents produce thousands of lines daily, line-by-line review turns humans into a bottleneck or a rubber stamp.
          </p>
        </header>
        <div class="prose">
          <p>
            <strong>Agentic Scorecard</strong> lifts the human operator one level higher. You define the standards, trade-offs, and target posture once; deterministic probes and optional local models evaluate every change and cite concrete file evidence.
          </p>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Dimension</th><th>Human-in-the-Loop</th><th>Human-Above-the-Loop</th></tr></thead>
              <tbody>
                <tr><td><strong>Human Role</strong></td><td>Line-by-line diff reviewer</td><td>Policy architect and product governor</td></tr>
                <tr><td><strong>Change Check</strong></td><td>Manual inspection per PR</td><td>Automated rubric evaluation + trend tracking</td></tr>
                <tr><td><strong>Quality Signal</strong></td><td>Subjective &ldquo;LGTM&rdquo; comments</td><td>Calibrated 1&ndash;10 scores with cited file paths</td></tr>
                <tr><td><strong>Observational Default</strong></td><td>Ad-hoc blocking comments</td><td>Reports findings neutrally; org policies opt into gates</td></tr>
                <tr><td><strong>Agent Guidance</strong></td><td>Repeated prompt reminders</td><td>Bounded personas, detractors, and concrete next steps</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    <section class="front-section" aria-labelledby="ortho-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 2</span>
          <span class="kicker">Measurement Model</span>
          <h2 id="ortho-heading">Orthogonal Ranks, Tiers &amp; Modes</h2>
          <p>
            Evaluation depth measures how hard the scorecard looks&mdash;not how strict the scale is.
          </p>
        </header>
        <div class="prose">
          <p>
            A repository can score <code>10/10</code> on <code>lite</code> because it satisfied the quick checks, yet score lower on <code>comprehensive</code> when deeper probes surface hidden gaps.
          </p>
          <ol class="register">
            <li><div class="register-row"><span class="reg-num">01</span><div class="reg-body"><span class="reg-title">1&ndash;10 Maturity Ranks</span><span class="reg-blurb">Every criterion spans ranks 1&ndash;10 as an enablement ladder, from absent basics to disciplined, observable practice.</span></div><span class="reg-cat">Scale</span></div></li>
            <li><div class="register-row"><span class="reg-num">02</span><div class="reg-body"><span class="reg-title">Depth Tiers (lite &rarr; full-catalog)</span><span class="reg-blurb">Controls how many criteria and domains run, balancing speed and token budget against inspection depth.</span></div><span class="reg-cat">Effort</span></div></li>
            <li><div class="register-row"><span class="reg-num">03</span><div class="reg-body"><span class="reg-title">Assessment Modes</span><span class="reg-blurb">Distinguishes zero-token static checks (<code>No-LLM</code>), hybrid checks, and external operational telemetry feeds.</span></div><span class="reg-cat">Source</span></div></li>
            <li><div class="register-row"><span class="reg-num">04</span><div class="reg-body"><span class="reg-title">Explainable Parameters (&ldquo;Why this number?&rdquo;)</span><span class="reg-blurb">Thresholds such as file-length bounds document their rationale, safe ranges, and org/repo overrides instead of opaque magic numbers.</span></div><span class="reg-cat">Tune</span></div></li>
          </ol>
        </div>
      </div>
    </section>

    <section class="front-section last" aria-labelledby="ergo-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 3</span>
          <span class="kicker">Human-First Policy Ergonomics</span>
          <h2 id="ergo-heading">Standards Built for Humans First</h2>
          <p>
            Governance fails when rules read like opaque machine config. Every rule and dial explains what it means, why it matters, and what changes when you tune it.
          </p>
        </header>
        <div class="prose">
          <ol class="register">
            <li><div class="register-row"><span class="reg-num">01</span><div class="reg-body"><span class="reg-title">Canonical Markdown Rubrics</span><span class="reg-blurb">Every discipline, domain, and criterion is authored in <code>.md</code> with compact YAML frontmatter, perspectives, trade-offs, and annotated references.</span></div><span class="reg-cat">Author</span></div></li>
            <li><div class="register-row"><span class="reg-num">02</span><div class="reg-body"><span class="reg-title">Commented <code>scorecard.yaml</code> &amp; 4 Named Presets</span><span class="reg-blurb">Start in &le; 15 readable lines using <code>prototype-solo</code>, <code>team-production</code>, <code>enterprise-governed</code>, or <code>observe-only</code> with a 6-layer inheritance cascade.</span></div><span class="reg-cat">Config</span></div></li>
            <li><div class="register-row"><span class="reg-num">03</span><div class="reg-body"><span class="reg-title">Human-Approved AI Policy Diff Cards</span><span class="reg-blurb">Ask the local Copilot to translate team intent into a policy diff and impact preview. Nothing changes until a human clicks Approve.</span></div><span class="reg-cat">Co-Author</span></div></li>
            <li><div class="register-row"><span class="reg-num">04</span><div class="reg-body"><span class="reg-title">Self-Scored Governance Ergonomics</span><span class="reg-blurb">The framework grades its own readability, justification depth, control-plane safety, and human-above-the-loop co-authoring.</span></div><span class="reg-cat">Verify</span></div></li>
          </ol>
        </div>
      </div>
    </section>

    ${renderPagination({ href: 'index.html', label: 'Overview & Showcase' }, { href: 'habits.html', label: 'The Seven Agent Habits' })}
  </main>
  ${renderSiteFooter(0)}
  <script>${renderSiteInteractiveScript({ depth: 0 })}</script>
</body>
</html>`;
}
