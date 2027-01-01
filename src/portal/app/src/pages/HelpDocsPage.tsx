import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { platformClient, type McpInfoResponse, type OpenApiDocResponse } from '../api/platform-client';
import { PageHeader } from '../components/AppShell';
import { CopyCommand, pushToast } from '../components/Overlays';
import { ErrorPanel, Skeleton } from '../components/Widgets';
import { downloadTextFile } from '../lib/findings-helpers';

const TABS = [
  { key: 'onboarding', label: 'Onboarding & Tutorial' },
  { key: 'glossary', label: 'Concepts & Glossary' },
  { key: 'api', label: 'Full API Docs' },
  { key: 'mcp', label: 'MCP Server' },
];

const ONBOARDING_STEPS = [
  { id: 'add', title: '1. Discover & add your local repositories', body: 'Point the console at a parent workspace folder (like C:\\dev) to register all your Git repos at once.', href: '/repos/new', cta: 'Open Add repository' },
  { id: 'scan', title: '2. Run Rules-only or Rules + AI scans', body: 'Rules-only finishes in seconds; Rules + AI runs sequential local Ollama 3-agent reviews without VRAM contention.', href: '/scans', cta: 'Open Scans' },
  { id: 'roi', title: '3. Triage low-effort, high-reward quick wins', body: 'Sort Findings by Best ROI (value/effort) and read each finding’s plain-English "At a glance" card.', href: '/findings?sort=roi', cta: 'Open Quick wins' },
  { id: 'policy', title: '4. Configure Org policies & optional Decision Policy', body: 'Scoring reports factual posture by default. Enable Advisory or Enforced decision verdicts only when your org wants them.', href: '/policy', cta: 'Open Policy' },
  { id: 'integrations', title: '5. Connect GitHub, SIEM & MCP', body: 'Verify local gh CLI / PAT / Device Flow auth, configure SIEM event forwarding, and connect IDE agents via MCP.', href: '/settings/integrations', cta: 'Open Integrations' },
];

const GLOSSARY_CARDS = [
  { term: 'Observational Posture vs. Decision Policy', body: 'A scorecard measures and reports facts (Strong, On target, Near target, Below reference, gatekeeper gaps). It never blocks your team by default. Companion Decision Policies (/policy) let an org opt into Advisory or Enforced verdicts separately.' },
  { term: 'What "Gate" / "Run gate" Does', body: 'Runs a live non-regression check comparing a repository (or local branch via isolated git worktree) against its base branch (e.g. main). It previews a Pass/Hold/Block PR comment Markdown without overwriting saved scan history.' },
  { term: 'Merged AI + Non-AI Scoring', body: 'Deterministic rules, AST/SRP checks, and probes account for 65% of the merged score when live Ollama AI review (35%) is attached, or 100% in rules-only mode.' },
  { term: 'Prescribe & Govern Tooling', body: 'Agentic Scorecard runs only its own checks. Traditional linters, tests, SAST, and CI workflows are detected as repo posture criteria and consumed via operational evidence — never executed on your behalf.' },
  { term: 'Findings Value & ROI', body: 'Balances reward (score delta, gain, severity, required checks) divided by effort weight (Simple=1.0, Moderate=2.0, Complicated=3.5, Rewrite=5.5), clamping outlier raw gaps so low-effort high-reward Quick wins rank #1.' },
  { term: 'The 7 Agent Habits', body: '1) Clearly Bounded Role · 2) Embedded in Workflows · 3) Explicit Constraints · 4) Defers Irreversibility · 5) Optimizes for System Outcomes · 6) Progress Through Structure · 7) Visible Accountability.' },
];

export function HelpDocsPage({ tab = 'onboarding' }: { tab?: string }): JSX.Element {
  const active = TABS.some((t) => t.key === tab) ? tab : 'onboarding';
  const [done, setDone] = useState<Record<string, boolean>>(() => {
    try { return JSON.parse(localStorage.getItem('scorecard-onboarding-done') || '{}'); } catch { return {}; }
  });
  const [apiDoc, setApiDoc] = useState<OpenApiDocResponse | null>(null);
  const [apiFilter, setApiFilter] = useState('');
  const [apiTag, setApiTag] = useState('');
  const [mcp, setMcp] = useState<McpInfoResponse | null>(null);
  const [mcpTestOut, setMcpTestOut] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setError(null);
    if (active === 'api' && !apiDoc) {
      platformClient.openApiDocs().then(setApiDoc).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
    } else if (active === 'mcp' && !mcp) {
      platformClient.mcpInfo().then(setMcp).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
    }
  }, [active]);

  const toggleStep = (id: string) => {
    const next = { ...done, [id]: !done[id] };
    setDone(next);
    try { localStorage.setItem('scorecard-onboarding-done', JSON.stringify(next)); } catch { /* ignore */ }
  };

  const testMcp = () => {
    platformClient.mcpRpc('tools/list')
      .then((res) => {
        const tools = ((res.result?.tools as unknown[]) || []).length;
        setMcpTestOut(`OK — JSON-RPC 2.0 responded with ${tools} tools.`);
        pushToast(`MCP tools/list succeeded (${tools} tools).`);
      })
      .catch((err: unknown) => setMcpTestOut(`Error: ${err instanceof Error ? err.message : String(err)}`));
  };

  const completedCount = ONBOARDING_STEPS.filter((s) => done[s.id]).length;
  const tags = apiDoc ? Array.from(new Set(apiDoc.endpoints.map((e) => e.tag))) : [];
  const filteredEps = (apiDoc?.endpoints || []).filter((e) =>
    (!apiTag || e.tag === apiTag) &&
    (!apiFilter.trim() || `${e.method} ${e.path} ${e.summary} ${e.tag}`.toLowerCase().includes(apiFilter.trim().toLowerCase())),
  );

  const httpMcpSnippet = JSON.stringify({ mcpServers: { 'agentic-scorecard': { url: 'http://127.0.0.1:8765/api/v1/mcp' } } }, null, 2);
  const stdioMcpSnippet = JSON.stringify({ mcpServers: { 'agentic-scorecard': { command: 'python', args: ['-m', 'agentic_scorecard', '--serve-mcp', '--target', '.'] } } }, null, 2);

  return (
    <>
      <PageHeader title="Help & Docs" question="How do I operate the console, API, and MCP server?" />
      <nav class="tabs" role="tablist" aria-label="Help sections">
        {TABS.map((t) => (
          <a key={t.key} href={`/help/${t.key}`} role="tab" aria-selected={active === t.key} class={`tab-link${active === t.key ? ' active' : ''}`}>
            {t.label}
          </a>
        ))}
      </nav>
      {error && <ErrorPanel message={error} />}

      {active === 'onboarding' && (
        <div class="panel" style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <div class="panel-hdr">
            <h2 class="panel-title">Interactive quickstart checklist</h2>
            <span class="badge tone-pass">{completedCount} / {ONBOARDING_STEPS.length} complete</span>
          </div>
          {ONBOARDING_STEPS.map((st) => (
            <div key={st.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '12px', padding: '10px 12px', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)' }}>
              <label style={{ display: 'flex', gap: '10px', cursor: 'pointer', flex: 1 }}>
                <input type="checkbox" checked={Boolean(done[st.id])} onChange={() => toggleStep(st.id)} />
                <div>
                  <strong style={{ fontSize: '13px', textDecoration: done[st.id] ? 'line-through' : 'none' }}>{st.title}</strong>
                  <div class="sec-ink" style={{ fontSize: '12px', marginTop: '2px' }}>{st.body}</div>
                </div>
              </label>
              <a class="btn sm ghost" href={st.href}>{st.cta}</a>
            </div>
          ))}
          <div class="muted" style={{ fontSize: '12px', paddingTop: '6px', borderTop: '1px solid var(--rule)' }}>
            Shortcuts: <strong>Ctrl+K</strong> Command Palette · <strong>AI Copilot</strong> (top bar &amp; sidebar) opens the unified governance agent workspace · <strong>Paper / Console</strong> toggles theme.
          </div>
        </div>
      )}

      {active === 'glossary' && (
        <div class="grid-2">
          {GLOSSARY_CARDS.map((g) => (
            <div class="panel" key={g.term}>
              <h2 class="panel-title" style={{ marginBottom: '6px' }}>{g.term}</h2>
              <p class="sec-ink" style={{ margin: 0, fontSize: '13px', lineHeight: 1.5 }}>{g.body}</p>
            </div>
          ))}
        </div>
      )}

      {active === 'api' && (
        <div class="panel">
          <div class="panel-hdr" style={{ flexWrap: 'wrap', gap: '8px' }}>
            <div>
              <h2 class="panel-title">API v1 Reference (OpenAPI {apiDoc?.openapi || '3.1.0'})</h2>
              <div class="muted" style={{ fontSize: '12px' }}>{apiDoc ? `${apiDoc.endpoints.length} endpoints · v${apiDoc.info.version}` : 'Loading…'}</div>
            </div>
            {apiDoc && (
              <button type="button" class="btn sm primary" onClick={() => downloadTextFile('agentic-scorecard-openapi-3.1.json', JSON.stringify(apiDoc, null, 2), 'application/json')}>
                Download OpenAPI 3.1 JSON
              </button>
            )}
          </div>
          {!apiDoc ? <Skeleton rows={6} /> : (
            <>
              <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginBottom: '12px' }}>
                <input class="input" style={{ flex: '1 1 220px' }} placeholder="Filter endpoints..." value={apiFilter} onInput={(e) => setApiFilter((e.target as HTMLInputElement).value)} />
                <select class="select" value={apiTag} onChange={(e) => setApiTag((e.target as HTMLSelectElement).value)}>
                  <option value="">All tags ({tags.length})</option>
                  {tags.map((tg) => <option key={tg} value={tg}>{tg}</option>)}
                </select>
              </div>
              <div class="table-wrap">
                <table class="data-table">
                  <thead><tr><th>Method</th><th>Path</th><th>Tag</th><th>Summary</th></tr></thead>
                  <tbody>
                    {filteredEps.map((ep, i) => (
                      <tr key={`${ep.method}-${ep.path}-${i}`}>
                        <td><span class={`badge tone-${ep.method === 'GET' ? 'pass' : (ep.method === 'DELETE' ? 'block' : 'advisory')} mono`}>{ep.method}</span></td>
                        <td class="mono" style={{ fontSize: '12px', whiteSpace: 'nowrap' }}>{ep.path}</td>
                        <td class="muted" style={{ fontSize: '11px', whiteSpace: 'nowrap' }}>{ep.tag}</td>
                        <td class="sec-ink" style={{ fontSize: '12px' }}>{ep.summary}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </div>
      )}

      {active === 'mcp' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div class="panel">
            <div class="panel-hdr">
              <div>
                <h2 class="panel-title">Model Context Protocol (MCP) Server</h2>
                <div class="muted" style={{ fontSize: '12px' }}>Connect IDEs &amp; external coding agents directly to Scorecard data + your connected local Ollama model.</div>
              </div>
              <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                <span class={`badge tone-${mcp?.allowMutatingTools ? 'advisory' : 'pass'}`}>{mcp?.allowMutatingTools ? 'Mutations enabled' : 'Read-only safe'}</span>
                <button type="button" class="btn sm primary" onClick={testMcp}>Test MCP (tools/list)</button>
              </div>
            </div>
            {mcpTestOut && <div class="sec-ink mono" style={{ fontSize: '12px', marginBottom: '10px' }}>{mcpTestOut}</div>}
            {!mcp ? <Skeleton rows={4} /> : (
              <>
                <div class="grid-2" style={{ marginBottom: '12px' }}>
                  <div>
                    <strong style={{ fontSize: '12px', display: 'block', marginBottom: '4px' }}>HTTP MCP client config</strong>
                    <pre class="diff-view">{httpMcpSnippet}</pre>
                  </div>
                  <div>
                    <strong style={{ fontSize: '12px', display: 'block', marginBottom: '4px' }}>Stdio MCP client config</strong>
                    <pre class="diff-view">{stdioMcpSnippet}</pre>
                  </div>
                </div>
                <CopyCommand command="python -m agentic_scorecard --serve-mcp --target ." />
                <div class="table-wrap" style={{ marginTop: '12px' }}>
                  <table class="data-table">
                    <thead><tr><th>MCP Tool</th><th>Description</th></tr></thead>
                    <tbody>
                      {mcp.tools.map((t) => (
                        <tr key={t.name}>
                          <td class="mono" style={{ fontSize: '12px', whiteSpace: 'nowrap' }}>{t.name}</td>
                          <td class="sec-ink" style={{ fontSize: '12px' }}>{t.description}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </>
  );
}
