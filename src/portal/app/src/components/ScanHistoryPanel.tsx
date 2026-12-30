import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { platformClient, type ScanHistoryResponse, type ScanHistoryRun } from '../api/platform-client';
import { Select } from './Controls';
import { ScanRunDetailDrawer } from './ScanRunDetailDrawer';
import { ErrorPanel, Skeleton } from './Widgets';
import { formatDelta, formatScore, relativeTime } from '../lib/format';

function fmtMs(ms: number | null | undefined): string {
  if (ms == null) return '—';
  return ms >= 1000 ? `${(ms / 1000).toFixed(1)}s` : `${ms.toFixed(0)} ms`;
}

function fmtDelta(d: number | null | undefined): JSX.Element {
  if (d == null) return <span class="muted num">—</span>;
  const color = d > 0 ? 'var(--pass)' : d < 0 ? 'var(--block)' : 'var(--ink-3)';
  return <span class="num" style={{ color, fontWeight: Math.abs(d) >= 0.01 ? 600 : 400 }}>{d > 0 ? '+' : ''}{d.toFixed(2)}</span>;
}

export function ScanHistoryPanel({
  repoScope,
  repoOptions = [],
  refreshKey = 0,
}: {
  repoScope?: string;
  repoOptions?: string[];
  refreshKey?: number;
}): JSX.Element {
  const [data, setData] = useState<ScanHistoryResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [repoFilter, setRepoFilter] = useState(repoScope || '');
  const [modeFilter, setModeFilter] = useState('');
  const [search, setSearch] = useState('');
  const [expanded, setExpanded] = useState<Record<string, boolean>>({});
  const [inspectTarget, setInspectTarget] = useState<{ repo: string; runId: string } | null>(null);

  const load = () => {
    setError(null);
    platformClient
      .scanHistory({ repo: repoScope || repoFilter || undefined, mode: modeFilter || undefined, limit: 80 })
      .then(setData)
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => { load(); }, [repoScope, repoFilter, modeFilter, refreshKey]);

  const toggleExpand = (runId: string) => {
    setExpanded((prev) => ({ ...prev, [runId]: !prev[runId] }));
  };

  const q = search.trim().toLowerCase();
  const visibleRuns: ScanHistoryRun[] = (data?.runs ?? []).filter((r) => {
    if (!q) return true;
    return `${r.repo} ${r.runId} ${r.branch ?? ''} ${r.commitSha ?? ''} ${r.models.primaryModel ?? ''} ${r.models.adversarialModel ?? ''}`.toLowerCase().includes(q);
  });

  const kpi = data?.summary;
  const colSpan = repoScope ? 8 : 9;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
      {kpi && (
        <div class="panel" style={{ padding: '14px' }}>
          <div class="panel-hdr" style={{ marginBottom: '10px' }}>
            <h2 class="panel-title">Scan history &amp; telemetry</h2>
            <span class="muted" style={{ fontSize: '12px' }}>Expand any row for deltas &amp; top findings, or Inspect for full phase timings</span>
          </div>
          <div class="tel-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))' }}>
            <div class="tel-stat">
              <div class="tel-stat-label">Total runs</div>
              <div class="tel-stat-val">{kpi.totalRuns}</div>
              <div class="tel-stat-sub">{kpi.staticRunsCount} rules · {kpi.aiRunsCount} AI</div>
            </div>
            <div class="tel-stat">
              <div class="tel-stat-label">Avg duration</div>
              <div class="tel-stat-val">{fmtMs(kpi.avgDurationMs)}</div>
              <div class="tel-stat-sub">Across runs w/ timings</div>
            </div>
            <div class="tel-stat">
              <div class="tel-stat-label">Tokens tracked</div>
              <div class="tel-stat-val">{kpi.totalTokens > 0 ? kpi.totalTokens.toLocaleString() : '0'}</div>
              <div class="tel-stat-sub">{kpi.totalPromptTokens.toLocaleString()}p / {kpi.totalOutputTokens.toLocaleString()}o</div>
            </div>
            <div class="tel-stat">
              <div class="tel-stat-label">Models observed</div>
              <div class="tel-stat-val">{kpi.modelsObserved.length || '—'}</div>
              <div class="tel-stat-sub" style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={kpi.modelsObserved.join(', ')}>
                {kpi.modelsObserved.length > 0 ? kpi.modelsObserved.join(', ') : 'No AI runs in filter'}
              </div>
            </div>
          </div>
        </div>
      )}

      <div class="panel" style={{ padding: '12px 14px', display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
        {!repoScope && (
          <Select
            id="sh-repo"
            ariaLabel="Filter history by repository"
            value={repoFilter}
            onChange={setRepoFilter}
            options={[{ value: '', label: 'All repositories' }, ...repoOptions.map((n) => ({ value: n, label: n }))]}
          />
        )}
        <Select
          id="sh-mode"
          ariaLabel="Filter history by scan mode"
          value={modeFilter}
          onChange={setModeFilter}
          options={[
            { value: '', label: 'All modes' },
            { value: 'live-ollama', label: 'Rules + AI review' },
            { value: 'static', label: 'Rules only' },
          ]}
        />
        <input
          class="input"
          style={{ minWidth: '180px', flex: 1 }}
          type="search"
          aria-label="Search scan history"
          placeholder="Search repo, run ID, branch, commit, or model..."
          value={search}
          onInput={(e) => setSearch((e.target as HTMLInputElement).value)}
        />
        <button type="button" class="btn sm ghost" onClick={load}>Refresh</button>
      </div>

      {error && <ErrorPanel message={error} onRetry={load} />}
      {!data && !error && <div class="panel"><Skeleton rows={6} /></div>}

      {data && (
        <div class="panel">
          {visibleRuns.length === 0 ? (
            <p class="muted" style={{ margin: 0 }}>No saved scan runs match the current filter.</p>
          ) : (
            <div class="table-wrap">
              <table class="data-table">
                <thead>
                  <tr>
                    <th style={{ width: '24px' }}><span class="sr-only">Expand</span></th>
                    <th>When</th>
                    {!repoScope && <th>Repository</th>}
                    <th>Mode</th>
                    <th>Score / Δ</th>
                    <th>Time</th>
                    <th>Scope</th>
                    <th>Tokens</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {visibleRuns.map((r) => {
                    const isOpen = Boolean(expanded[`${r.repo}:${r.runId}`]);
                    const key = `${r.repo}:${r.runId}`;
                    return (
                      <>
                        <tr key={key}>
                          <td>
                            <button
                              type="button"
                              class="btn sm ghost"
                              style={{ padding: '1px 5px', border: 'none' }}
                              aria-expanded={isOpen}
                              aria-label={isOpen ? `Collapse ${r.runId}` : `Expand ${r.runId}`}
                              onClick={() => toggleExpand(key)}
                            >
                              {isOpen ? '▾' : '▸'}
                            </button>
                          </td>
                          <td class="muted" style={{ fontSize: '12px', whiteSpace: 'nowrap' }} title={r.createdAt}>{relativeTime(r.createdAt)}</td>
                          {!repoScope && (
                            <td style={{ maxWidth: '160px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                              <a class="u-link" title={r.repo} href={`/repos/${encodeURIComponent(r.repo)}`}>{r.repo}</a>
                            </td>
                          )}
                          <td style={{ maxWidth: '130px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={r.models.primaryModel || (r.mode === 'live-ollama' ? 'AI' : 'Rules only')}>
                            <span class={`badge tone-${r.mode === 'live-ollama' ? 'pass' : 'neutral'}`} style={{ fontSize: '10.5px', padding: '1px 5px' }}>
                              {r.mode === 'live-ollama' ? 'AI' : 'Rules'}
                            </span>
                            {r.models.primaryModel && (
                              <span class="mono muted" style={{ fontSize: '10.5px', marginLeft: '4px' }}>{r.models.primaryModel.split(':')[0]}</span>
                            )}
                          </td>
                          <td class="num" style={{ whiteSpace: 'nowrap', fontSize: '12px' }}>
                            <strong>{formatScore(r.hybridScore)}</strong>{' '}
                            <span style={{ fontSize: '11px' }}>{fmtDelta(r.scoreDelta)}</span>
                          </td>
                          <td class="num muted" style={{ whiteSpace: 'nowrap', fontSize: '11.5px' }}>{fmtMs(r.durationMs)}</td>
                          <td class="num" style={{ whiteSpace: 'nowrap', fontSize: '11.5px' }} title={`${r.iterations.filesScanned} files · ${r.iterations.chunksScanned} chunks · ${r.iterations.batchesExecuted} LLM batches`}>
                            {r.iterations.filesScanned}f{r.iterations.batchesExecuted > 0 ? ` · ${r.iterations.batchesExecuted}b` : ''}
                          </td>
                          <td class="num muted" style={{ whiteSpace: 'nowrap', fontSize: '11.5px' }}>
                            {r.tokenomics.totalTokens > 0 ? r.tokenomics.totalTokens.toLocaleString() : '—'}
                          </td>
                          <td>
                            <button type="button" class="btn sm ghost" onClick={() => setInspectTarget({ repo: r.repo, runId: r.runId })}>
                              Inspect
                            </button>
                          </td>
                        </tr>
                        {isOpen && (
                          <tr key={`${key}:detail`}>
                            <td colSpan={colSpan} style={{ background: 'var(--bg-2)', padding: '12px 16px' }}>
                              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '14px', fontSize: '12px' }}>
                                <div>
                                  <div style={{ fontWeight: 600, marginBottom: '4px' }}>Delta vs previous scan</div>
                                  <div class="muted" style={{ marginBottom: '4px' }}>
                                    Rules {formatScore(r.staticScore)} ({r.staticDelta != null ? `${r.staticDelta > 0 ? '+' : ''}${r.staticDelta.toFixed(2)}` : '—'})
                                    {r.liveScore != null ? ` · AI ${formatScore(r.liveScore)} (${r.liveDelta != null ? `${r.liveDelta > 0 ? '+' : ''}${r.liveDelta.toFixed(2)}` : '—'})` : ''}
                                  </div>
                                  {r.disciplineDeltas.length === 0 ? (
                                    <span class="muted">No discipline score changes recorded.</span>
                                  ) : (
                                    r.disciplineDeltas.slice(0, 4).map((d) => (
                                      <div key={d.disciplineId}>
                                        {fmtDelta(d.delta)} <span class="mono">{d.disciplineId}</span>
                                      </div>
                                    ))
                                  )}
                                </div>
                                <div>
                                  <div style={{ fontWeight: 600, marginBottom: '4px' }}>Models &amp; tokenomics</div>
                                  <div>Models: <span class="mono">{r.models.primaryModel || '—'}{r.models.adversarialModel ? ` vs ${r.models.adversarialModel}` : ''}{r.models.arbiterModel ? ` / ${r.models.arbiterModel}` : ''}</span></div>
                                  <div>Tokens: <span class="num">{r.tokenomics.promptTokens.toLocaleString()}p / {r.tokenomics.outputTokens.toLocaleString()}o</span></div>
                                  <div>Branch: <span class="mono">{r.branch || '—'} @ {(r.commitSha || '').slice(0, 7) || '—'}</span></div>
                                  <div>Cache: <span class="num">{r.iterations.chunksCached} cached · {r.iterations.chunksFresh} fresh</span></div>
                                </div>
                                <div>
                                  <div style={{ fontWeight: 600, marginBottom: '4px' }}>Top findings</div>
                                  {r.topFindings.length === 0 ? (
                                    <span class="muted">No snapshot stored for this older run.</span>
                                  ) : (
                                    r.topFindings.slice(0, 3).map((f, i) => (
                                      <div key={f.id || i} style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                                        {f.id ? <a class="u-link" href={`/findings/${encodeURIComponent(f.id)}`}>{f.title}</a> : f.title}
                                        {f.estimatedGain != null ? <span class="muted num"> {formatDelta(f.estimatedGain)}</span> : ''}
                                      </div>
                                    ))
                                  )}
                                  <div style={{ marginTop: '8px' }}>
                                    <button type="button" class="btn sm primary" onClick={() => setInspectTarget({ repo: r.repo, runId: r.runId })}>
                                      Open full telemetry →
                                    </button>
                                  </div>
                                </div>
                              </div>
                            </td>
                          </tr>
                        )}
                      </>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      <ScanRunDetailDrawer target={inspectTarget} onClose={() => setInspectTarget(null)} />
    </div>
  );
}
