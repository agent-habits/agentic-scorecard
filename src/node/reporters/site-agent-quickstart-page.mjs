/**
 * Dedicated "For Agents" Implementation Quickstart Sub-Page (`docs/site/agent-quickstart.html`).
 * Updated for commented `scorecard.yaml`, `--config explain`, `--scaffold-criterion`,
 * and MCP pointers while preserving explicit human-opt-in CI disclosure.
 */

import { renderSiteInteractiveScript } from './site-interactive-script.mjs';
import {
  REPO_BLOB_URL,
  REPO_URL,
  SITE_URL,
  escapeHtml,
  renderBreadcrumbs,
  renderCodeBlock,
  renderPageHead,
  renderPagination,
  renderSiteFooter,
  renderSiteHeader
} from './site-layout-helper.mjs';

export function renderAgentQuickstartPage({ styles }) {
  const esc = escapeHtml;
  const promptText = `Read ${SITE_URL}agent-quickstart.html and implement Agentic Scorecard in this repository following its step-by-step instructions and safety constraints.`;
  const starterYaml = `# Save as scorecard.yaml in the target repo root (<= 15 lines).
# Existing agentic-scorecard.config.json remains supported indefinitely.
preset: team-production     # prototype-solo | team-production | enterprise-governed | observe-only
projectName: your-repo-name
enforcementMode: advisory   # observe | advisory | enforced
evaluationDepth: standard   # lite | standard | comprehensive
targetReferenceScore: 6.5
blockOnRegression: false
excludePaths:
  - .repo-scoring/**`;
  const ciWorkflow = `# OPTIONAL — add only after explicit human controller opt-in.
# Runs deterministic static checks only ($0 LLM tokens).
# GitHub-hosted runners have NO LLM out of the box; live AI review requires
# separate human-configured secrets/endpoints or self-hosted runners.
name: Agentic Scorecard (Optional Static Check)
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
      - name: Run Agentic Scorecard (static-only)
        run: |
          git clone --depth 1 ${REPO_URL}.git /tmp/agentic-scorecard
          # Advisory by default. Add --check only if the human controller opts into blocking PRs.
          python /tmp/agentic-scorecard/scorecard.py --target . --profile standard --static-only`;
  const desc = 'Step-by-step instructions and safety constraints for AI coding agents implementing Agentic Scorecard in any repository.';

  return `<!doctype html>
<html lang="en">
${renderPageHead({ title: 'Agent Quickstart — Agentic Scorecard', description: desc, canonical: `${SITE_URL}agent-quickstart.html`, styles, depth: 0, esc })}
<body id="top">
  <a href="#main-content" class="skip-link">Skip to content</a>
  ${renderSiteHeader('agents', 0)}
  <main id="main-content">
    <section class="title-page subpage">
      <div class="container">
        ${renderBreadcrumbs([{ label: 'Home', href: 'index.html' }, { label: 'Agent Quickstart' }])}
        <div class="title-main">
          <span class="kicker">For AI Coding Agents</span>
          <h1 class="title" style="margin-top:0.5rem">Agent <em>Quickstart</em></h1>
          <hr class="rule-double title-rule" />
          <p class="title-lead">
            Paste this page URL into your coding agent (Cursor, Claude Code, Codex, Antigravity, or Copilot) and ask it to add Agentic Scorecard to your repository.
          </p>
        </div>
        <div style="margin-top:2rem;max-width:52rem">
          ${renderCodeBlock('Copy-Paste Prompt for Your Agent', promptText, true)}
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
          <li><div class="register-row"><span class="reg-num">04</span><div class="reg-body"><span class="reg-title">Defer Irreversibility</span><span class="reg-blurb">Stop before committing, pushing, or adding CI automation. Never create GitHub Actions workflows, cloud/API integrations, or paid tooling without explicit opt-in from your human controller. Show the baseline score and config diff for review first.</span></div><span class="reg-cat">Habit IV</span></div></li>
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
            Execute steps 1&ndash;3 in order. Steps 4 and 5 are optional &mdash; ask your human controller to opt in before adding GitHub Actions workflows or launching services.
          </p>
        </header>
        <div>
          ${renderCodeBlock('Step 1 — Verify Runtime & Fetch Agentic Scorecard', `python3 --version   # Python >= 3.9 (zero external packages required)\ngit clone --depth 1 ${REPO_URL}.git /tmp/agentic-scorecard`)}
          ${renderCodeBlock('Step 2 — Run a Read-Only Baseline Scan (Human or Machine-Readable)', `python /tmp/agentic-scorecard/scorecard.py --target . --feedback-report\n\n# Machine-readable outputs for coding agents, CI, or analytics:\npython /tmp/agentic-scorecard/scorecard.py --target . --profile standard --format json -o report.json\npython /tmp/agentic-scorecard/scorecard.py --target . --profile standard --format yaml -o report.yaml\npython /tmp/agentic-scorecard/scorecard.py --target . --profile standard --format scores-csv -o scores.csv\npython /tmp/agentic-scorecard/scorecard.py --target . --export-agent-report brief.yaml`)}
          ${renderCodeBlock('Step 3 — Add scorecard.yaml & Inspect Config Provenance', `${starterYaml}\n\n# Verify effective preset + inherited values, or export from existing JSON:\npython /tmp/agentic-scorecard/scorecard.py --target . --config explain\npython /tmp/agentic-scorecard/scorecard.py --target . --config export-yaml\n\n# Optional: scaffold a new Markdown rubric criterion:\npython /tmp/agentic-scorecard/scorecard.py --scaffold-criterion custom.rule.id --title "Rule Title"\n\n# Ensure .gitignore contains:\n.repo-scoring/`)}
          <div class="callout" style="margin:0 0 1.15rem">
            <div class="callout-title">Step 4 (Optional &mdash; Ask Human Controller First) &mdash; GitHub Actions CI</div>
            <p>
              Do <strong>not</strong> create <code>.github/workflows/agentic-scorecard.yml</code> automatically. Ask your human controller to opt in first and disclose: <strong>(1) CI cost &amp; minutes</strong> (PR workflows consume GitHub Actions minutes and can incur charges on private repos or org quotas), <strong>(2) No LLM out of the box</strong> (GitHub-hosted runners lack local Ollama or LLM API keys, so default CI is deterministic <code>--static-only</code> and live AI review requires separate human-configured secrets/runners and recurring token cost), and <strong>(3) Observational vs. blocking</strong> (human chooses advisory output vs. failing PR builds with <code>--check</code>).
            </p>
          </div>
          ${renderCodeBlock('Optional Reference Workflow (.github/workflows/agentic-scorecard.yml — Only After Human Opt-In)', ciWorkflow)}
          ${renderCodeBlock('Step 5 (Optional) — Launch Local Governance Console, MCP or Docker Stack', `# Interactive Governance Console (includes /help/* OpenAPI 3.1 & MCP setup):\npython /tmp/agentic-scorecard/scorecard.py --serve-portal . --port 8765\n\n# Or self-hosted Docker Compose (byo-host or bundled-llm):\npython /tmp/agentic-scorecard/scorecard.py docker --target . --mode byo-host`)}
          <div class="callout">
            <div class="callout-title">Step 6 &mdash; Hand-Off Checklist for Human Review</div>
            <p>
              Before finishing, report: (1) the baseline score and observational posture, (2) which files you created or edited, (3) the top three realistic improvements from the report, (4) confirmation that <code>git status</code> contains no files under <code>.repo-scoring/</code>, and (5) an explicit opt-in question asking whether the human controller wants to add the optional GitHub Actions static workflow (noting CI runner minutes and separate LLM setup requirements).
            </p>
          </div>
        </div>
      </div>
    </section>

    <section id="bundles" class="front-section last" aria-labelledby="bundles-heading">
      <div class="container section-grid">
        <header class="section-head">
          <span class="section-mark">&sect; 3</span>
          <span class="kicker">Direct Downloads &amp; Specs</span>
          <h2 id="bundles-heading">Machine-Readable Bundles</h2>
          <p>
            For offline or restricted environments, download a single instruction bundle or jump to the Markdown rubric specification.
          </p>
        </header>
        <ul class="dl-list">
          <li><a href="downloads/AGENTIC_SCORECARD_INSTRUCTIONS_BUNDLE.md" download>Master Agent Instructions Bundle (.md)</a><span class="tag-mono">Markdown</span></li>
          <li><a href="downloads/agentic-scorecard-instructions-bundle.json" download>Agent Instructions Bundle (.json)</a><span class="tag-mono">JSON</span></li>
          <li><a href="downloads/install-agentic-scorecard.sh" download>POSIX Bootstrap Script (.sh)</a><span class="tag-mono">Shell</span></li>
          <li><a href="downloads/install-agentic-scorecard.ps1" download>Windows PowerShell Bootstrap Script (.ps1)</a><span class="tag-mono">PowerShell</span></li>
          <li><a href="${REPO_BLOB_URL}/rubrics/source/RUBRIC_FORMAT_SPEC.md" target="_blank" rel="noopener">Markdown Rubric Authoring Spec &nearr;</a><span class="tag-mono">Spec</span></li>
          <li><a href="${REPO_BLOB_URL}/docs/MACHINE_READABLE_REPORT_FORMATS.md" target="_blank" rel="noopener">Machine-Readable Report Formats &nearr;</a><span class="tag-mono">Spec</span></li>
        </ul>
      </div>
    </section>

    ${renderPagination({ href: 'ways-to-use.html', label: 'Ways to Use' }, { href: 'rubrics.html', label: 'Rubric Reading Rooms' })}
  </main>
  ${renderSiteFooter(0)}
  <script>${renderSiteInteractiveScript({ depth: 0 })}</script>
</body>
</html>`;
}
