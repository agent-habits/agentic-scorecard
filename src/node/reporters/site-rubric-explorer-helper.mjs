/**
 * Shared interactive pipeline schematic, tier-composition scale visual,
 * and curated Governance Console plate definitions for the layered docs site.
 */

export const PIPELINE_STAGES = [
  { num: '01', label: 'Inputs', note: 'Reads your source tree, human-readable Markdown rubrics (.md + YAML frontmatter), commented scorecard.yaml, and optional local operational JSON feeds.' },
  { num: '02', label: 'Evaluate', note: 'Pure Python (>= 3.9) and Node (>= 18) checks inspect files, tests, security, and docs. Local Ollama or Docker LLM review is opt-in.' },
  { num: '03', label: 'Verify', note: 'An anti-inflation audit caps unsupported high scores. SHA-256 plan locks flag unreviewed rubric edits before an opt-in PR gate runs.' },
  { num: '04', label: 'Outputs', note: 'Outputs observational scores, concrete detractors, machine-readable reports, HTML dashboards, and SQLite trend history under git-ignored .repo-scoring/.' }
];

export const CONSOLE_GUIDE_PLATES = [
  { fig: 'Fig. 1', file: 'portal-rubrics.png', alt: 'Governance Cockpit, Presets and Rubric Reading Rooms', caption: 'Named presets, plain-English dials, 6-layer cascade pill bar, and Markdown-backed Rubric Reading Rooms.' },
  { fig: 'Fig. 2', file: 'portal-integrations.png', alt: 'Integrations and Operational Feeds Hub', caption: 'Configure GitHub Actions PR gates, SIEM/operational adapters, and offline ZIP bundles.' }
];

export function renderArchitectureSchematicSvg(esc) {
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
                  <text x="20" y="64" font-family="Source Serif 4, Georgia, serif" font-size="14" font-weight="600" fill="var(--ink)">Repo + MD Rubrics</text>
                  <text x="20" y="84" font-family="IBM Plex Sans, sans-serif" font-size="10.5" fill="var(--ink-3)">Markdown + scorecard.yaml</text>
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
                  <text x="650" y="64" font-family="Source Serif 4, Georgia, serif" font-size="14" font-weight="600" fill="var(--ink)">CLI / Reports / Console</text>
                  <text x="650" y="84" font-family="IBM Plex Sans, sans-serif" font-size="10.5" fill="var(--ink-3)">Local SQLite + HTML tabs</text>
                  <text x="650" y="99" font-family="IBM Plex Sans, sans-serif" font-size="10.5" fill="var(--ink-3)">Git-ignored .repo-scoring/</text>
                </g>
              </svg>
            </div>
            <div class="schematic-note" id="pipeline-stage-note">
              <strong id="pipeline-stage-label">Stage 01 &middot; Inputs</strong>
              <span id="pipeline-stage-text">${esc(PIPELINE_STAGES[0].note)}</span>
            </div>
            <figcaption style="padding-bottom:0.75rem"><b>Fig. 1</b>Deterministic governance pipeline from single-source Markdown rubrics to local posture telemetry and optional gates. Select a stage to inspect.</figcaption>
          </figure>`;
}

export function renderTierScaleVisual(tierStats, esc) {
  const rows = (tierStats || []).filter((r) => r && typeof r.total === 'number');
  if (!rows.length) return '';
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
            <figcaption><b>Fig. 1</b>Proportional criterion count computed live from the rubric store, separating internal repository checks from external operational feeds.</figcaption>
          </figure>`;
}
