/**
 * Dedicated "For Agents" Implementation Quickstart Sub-Page (`docs/site/agent-quickstart.html`).
 * Users can paste this URL directly into a coding agent and say "Please implement this."
 * Mirrors https://agent-habits.github.io/ ("The Standard") editorial visual system.
 */

import { renderSiteInteractiveScript } from './site-interactive-script.mjs';
import { REPO_URL, SITE_URL, renderPageHead, renderSiteFooter, renderSiteHeader } from './site-layout-helper.mjs';
import { PIPELINE_STAGES, PORTAL_PLATES } from './site-rubric-explorer-helper.mjs';

function renderCodeBlock(label, code, esc, wrap = false) {
  return `<span class="qs-label">${esc(label)}</span><div class="code-copy-box${wrap ? ' wrap-copy' : ''}"><pre><code>${esc(code)}</code></pre><button type="button" class="copy-btn">Copy</button></div>`;
}

export function renderAgentQuickstartPage({ styles, esc }) {
  const promptText = `Read ${SITE_URL}agent-quickstart.html and implement Agentic Scorecard in this repository following its step-by-step instructions and safety constraints.`;
  const starterConfig = `{
  "extends": "standard",
  "projectName": "your-repo-name",
  "minimumPassScore": 6.5,
  "blockOnRegression": true,
  "ignoreDirs": [],
  "excludePaths": [".repo-scoring/**"]
}`;
  const ciWorkflow = `name: Agentic Scorecard PR Gate
on:
  pull_request:
    branches: [main]
jobs:
  scorecard:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Run Agentic Scorecard
        run: |
          git clone --depth 1 ${REPO_URL}.git /tmp/agentic-scorecard
          PYTHONPATH=/tmp/agentic-scorecard/src/python \\
            python -m agentic_scorecard --target . --profile standard --check`;
  const desc = 'Step-by-step instructions and safety constraints for AI coding agents implementing Agentic Scorecard in any repository.';

  return `<!doctype html>
<html lang="en">
${renderPageHead({ title: 'Agent Quickstart — Agentic Scorecard', description: desc, canonical: `${SITE_URL}agent-quickstart.html`, styles, esc })}
<body id="top">
  <a href="#main-content" class="skip-link">Skip to content</a>
  ${renderSiteHeader('agents')}
  <main id="main-content">
    <section class="title-page subpage">
      <div class="container">
        <nav class="breadcrumbs" aria-label="Breadcrumb">
          <ol>
            <li><a href="index.html">Home</a></li>
            <li><span class="crumb-sep" aria-hidden="true">/</span><span aria-current="page">Agent Implementation Guide</span></li>
          </ol>
        </nav>
        <div class="title-main">
          <span class="kicker">For AI Coding Agents</span>
          <h1 class="title" style="margin-top:0.5rem">Agent <em>Quickstart</em></h1>
          <hr class="rule-double title-rule" />
          <p class="title-lead">
            Paste this page URL into your coding agent (Cursor, Claude Code, Codex, Antigravity, or Copilot) and ask it to add Agentic Scorecard to your repository.
          </p>
        </div>
        <div style="margin-top:2rem;max-width:52rem">
          ${renderCodeBlock('Copy-Paste Prompt for Your Agent', promptText, esc, true)}
        </div>
      </div>
    </section>

    <section id="constraints" class="front-section" aria-labelledby="constraints-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 1</span>
          <span class="kicker">Read Before Acting</span>
          <h2 id="constraints-heading">Operating Constraints</h2>
          <p>
            Follow these four guardrails throughout setup. They match Habits I&ndash;IV of the Agent Habits framework.
          </p>
        </header>
        <ol class="register">
          <li><div class="register-row"><span class="reg-num">01</span><div class="reg-body"><span class="reg-title">Read-Only Evaluation</span><span class="reg-blurb">Do not edit application code just to raise a score without explicit human approval.</span></div><span class="reg-cat">Habit I</span></div></li>
          <li><div class="register-row"><span class="reg-num">02</span><div class="reg-body"><span class="reg-title">Git-Ignored Workspace</span><span class="reg-blurb">Keep scan reports, caches, and SQLite histories inside <code>.repo-scoring/</code> and add that path to <code>.gitignore</code>.</span></div><span class="reg-cat">Habit II</span></div></li>
          <li><div class="register-row"><span class="reg-num">03</span><div class="reg-body"><span class="reg-title">Honest Evidence</span><span class="reg-blurb">Never fake metrics, skip failing tests, disable checks, or write secrets into config or workflow files.</span></div><span class="reg-cat">Habit III</span></div></li>
          <li><div class="register-row"><span class="reg-num">04</span><div class="reg-body"><span class="reg-title">Defer Irreversibility</span><span class="reg-blurb">Stop before committing or pushing. Show the human the baseline score, new config, and workflow diff for review.</span></div><span class="reg-cat">Habit IV</span></div></li>
        </ol>
      </div>
    </section>

    <section id="playbook" class="front-section" aria-labelledby="playbook-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 2</span>
          <span class="kicker">Implementation Steps</span>
          <h2 id="playbook-heading">Six-Step Setup Playbook</h2>
          <p>
            Execute steps 1&ndash;4 in order. Step 5 is optional for teams that want a local browser dashboard or Docker stack.
          </p>
        </header>
        <div>
          ${renderCodeBlock('Step 1 — Verify Runtime & Fetch Agentic Scorecard', `python3 --version   # Python >= 3.9 (zero external packages required)\ngit clone --depth 1 ${REPO_URL}.git /tmp/agentic-scorecard`, esc)}
          ${renderCodeBlock('Step 2 — Run a Read-Only Baseline Scan', `PYTHONPATH=/tmp/agentic-scorecard/src/python \\\n  python3 -m agentic_scorecard --target . --feedback-report`, esc)}
          ${renderCodeBlock('Step 3 — Add agentic-scorecard.config.json & Ignore Workspace', `# Save as agentic-scorecard.config.json in the target repo root:\n${starterConfig}\n\n# Ensure .gitignore contains:\n.repo-scoring/`, esc)}
          ${renderCodeBlock('Step 4 — Add a PR Gate (.github/workflows/agentic-scorecard.yml)', ciWorkflow, esc)}
          ${renderCodeBlock('Step 5 (Optional) — Launch Local Portal or Docker Stack', `# Interactive browser dashboard on localhost:\nPYTHONPATH=/tmp/agentic-scorecard/src/python \\\n  python3 -m agentic_scorecard --serve-portal . --port 8765\n\n# Or self-hosted Docker Compose with bundled local Ollama:\n/tmp/agentic-scorecard/src/scripts/deploy_local_stack.sh --target . --mode bundled-llm`, esc)}
          <div class="callout">
            <div class="callout-title">Step 6 &mdash; Hand-Off Checklist for Human Review</div>
            <p>
              Before finishing, report: (1) the baseline score and gate verdict, (2) which files you created or edited, (3) the top three realistic improvements from the report, and (4) confirmation that <code>git status</code> contains no files under <code>.repo-scoring/</code>.
            </p>
          </div>
        </div>
      </div>
    </section>

    <section id="bundles" class="front-section last" aria-labelledby="bundles-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 3</span>
          <span class="kicker">Direct Downloads</span>
          <h2 id="bundles-heading">Machine-Readable Bundles</h2>
          <p>
            For offline or restricted environments, download a single instruction file or bootstrap script directly.
          </p>
        </header>
        <ul class="dl-list">
          <li><a href="downloads/AGENTIC_SCORECARD_INSTRUCTIONS_BUNDLE.md" download>Master Agent Instructions Bundle (.md)</a><span class="tag-mono">Markdown</span></li>
          <li><a href="downloads/agentic-scorecard-instructions-bundle.json" download>Agent Instructions Bundle (.json)</a><span class="tag-mono">JSON</span></li>
          <li><a href="downloads/install-agentic-scorecard.sh" download>POSIX Bootstrap Script (.sh)</a><span class="tag-mono">Shell</span></li>
          <li><a href="downloads/install-agentic-scorecard.ps1" download>Windows PowerShell Bootstrap Script (.ps1)</a><span class="tag-mono">PowerShell</span></li>
        </ul>
      </div>
    </section>

    <div class="container" style="padding-bottom:4rem">
      <nav class="manual-pagination" aria-label="Page navigation">
        <a href="index.html" class="page-nav">
          <span class="nav-direction">&larr; Back</span>
          <span class="nav-title">Philosophy &amp; System Overview</span>
        </a>
        <a href="rubrics.html" class="page-nav">
          <span class="nav-direction">Next &rarr;</span>
          <span class="nav-title">Rubrics &amp; Evaluation Tiers</span>
        </a>
      </nav>
    </div>
  </main>
  ${renderSiteFooter('agents')}
  <script>${renderSiteInteractiveScript(JSON.stringify(PORTAL_PLATES), JSON.stringify(PIPELINE_STAGES))}</script>
</body>
</html>`;
}
