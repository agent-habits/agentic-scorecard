import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { platformClient, type ScanRunDetailResponse } from '../api/platform-client';
import { SeverityBadge } from './Badges';
import { Drawer } from './Overlays';
import { RepoExportDialog } from './RepoExportDialog';
import { ErrorPanel, Skeleton } from './Widgets';
import { formatDelta, formatScore, relativeTime } from '../lib/format';

function fmtMs(ms: number | null | undefined): string {
  if (ms == null) return '—';
  return ms >= 1000 ? `${(ms / 1000).toFixed(2)}s` : `${ms.toFixed(0)} ms`;
}

function fmtDeltaText(d: number | null | undefined): string {
  if (d == null) return '—';
  return `${d > 0 ? '+' : ''}${d.toFixed(2)}`;
}

export function ScanRunDetailDrawer({
  target,
  onClose,
}: {
  target: { repo: string; runId: string } | null;
  onClose: () => void;
}): JSX.Element {
  const [detail, setDetail] = useState<ScanRunDetailResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [exportOpen, setExportOpen] = useState(false);

  useEffect(() => {
    if (!target) { setDetail(null); setError(null); return; }
    setDetail(null);
    setError(null);
    platformClient.scanHistoryDetail(target.repo, target.runId)
      .then(setDetail)
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  }, [target?.repo, target?.runId]);

  const ov = detail?.overview;
  const ch = detail?.changes;
  const tel = detail?.telemetry;
  const tm = tel?.timings ?? {};
  const it = tel?.iterations;
  const tk = tel?.tokenomics;
  const md = tel?.models;

  const phaseRows: Array<[string, number | undefined]> = [
    ['File discovery & coverage walk', tm.fileDiscoveryMs],
    ['Deterministic probes', tm.probesMs],
    ['Static analyzer adoption checks', tm.staticAnalyzersMs],
    ['AST & SRP line-bound lint', tm.astLintMs],
    ['4-level hierarchical rollup', tm.rollupMs],
    ['Static pipeline subtotal', tm.staticPipelineMs],
    ['Live Ollama 3-agent debate', tm.liveLlmMs],
    ['Total end-to-end', tm.totalEndToEndMs],
  ];

  return (
    <Drawer
      open={Boolean(target)}
      title={target ? `Scan telemetry · ${target.repo} (${target.runId})` : 'Scan telemetry'}
      onClose={onClose}
    >
      {error && <ErrorPanel message={error} />}
      {!detail && !error && <Skeleton rows={6} />}
      {detail && ov && ch && tel && it && tk && md && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {/* Level 1: Overview */}
          <div class="panel" style={{ padding: '12px', margin: 0 }}>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center', marginBottom: '8px' }}>
              <span class={`badge tone-${ov.mode === 'live-ollama' ? 'pass' : 'neutral'}`}>
                {ov.mode === 'live-ollama' ? 'Rules + AI review' : 'Rules only'}
              </span>
              <span class="mono muted" style={{ fontSize: '12px' }}>{ov.branch || '—'} @ {(ov.commitSha || '').slice(0, 7) || '—'}</span>
              <span class="muted" style={{ fontSize: '12px' }}>{relativeTime(ov.createdAt)}</span>
              <span class="num muted" style={{ fontSize: '12px', marginLeft: 'auto' }}>{fmtMs(ov.durationMs)}</span>
            </div>
            <div class="tel-grid" style={{ gridTemplateColumns: 'repeat(4, minmax(0, 1fr))' }}>
              <div class="tel-stat">
                <div class="tel-stat-label">Merged score</div>
                <div class="tel-stat-val">{formatScore(ov.hybridScore)}</div>
                <div class="tel-stat-sub">Δ {fmtDeltaText(ch.scoreDelta)} vs prev</div>
              </div>
              <div class="tel-stat">
                <div class="tel-stat-label">Rules score</div>
                <div class="tel-stat-val">{formatScore(ov.staticScore)}</div>
                <div class="tel-stat-sub">Δ {fmtDeltaText(ch.staticDelta)}</div>
              </div>
              <div class="tel-stat">
                <div class="tel-stat-label">AI score</div>
                <div class="tel-stat-val">{ov.liveScore != null ? formatScore(ov.liveScore) : '—'}</div>
                <div class="tel-stat-sub">{ov.liveScore != null ? `Δ ${fmtDeltaText(ch.liveDelta)}` : 'Not run'}</div>
              </div>
              <div class="tel-stat">
                <div class="tel-stat-label">Total tokens</div>
                <div class="tel-stat-val">{tk.totalTokens > 0 ? tk.totalTokens.toLocaleString() : '0'}</div>
                <div class="tel-stat-sub">{tk.promptTokens.toLocaleString()}p / {tk.outputTokens.toLocaleString()}o</div>
              </div>
            </div>
          </div>

          {/* Level 2: Changes & Top findings */}
          <div class="panel" style={{ padding: '12px', margin: 0 }}>
            <h3 class="panel-title" style={{ marginBottom: '8px', fontSize: '14px' }}>Changes since previous run</h3>
            {!ch.prevRunId ? (
              <p class="muted" style={{ margin: 0, fontSize: '12px' }}>First recorded run for this repository — no baseline diff yet.</p>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                <div class="muted" style={{ fontSize: '12px' }}>
                  Baseline <span class="mono">{ch.prevRunId}</span> ({formatScore(ch.prevScore ?? null)} → {formatScore(ov.hybridScore)}) ·{' '}
                  {ch.improvedCriteria.length} improved, {ch.regressedCriteria.length} regressed criteria.
                </div>
                {ch.disciplineDeltas.length > 0 && (
                  <div class="table-wrap">
                    <table class="data-table">
                      <thead><tr><th>Discipline</th><th>Prev</th><th>Curr</th><th>Δ</th></tr></thead>
                      <tbody>
                        {ch.disciplineDeltas.map((d) => (
                          <tr key={d.disciplineId}>
                            <td class="mono" style={{ fontSize: '11.5px' }}>{d.disciplineId}</td>
                            <td class="num muted">{d.prev.toFixed(2)}</td>
                            <td class="num">{d.curr.toFixed(2)}</td>
                            <td class="num" style={{ color: d.delta > 0 ? 'var(--pass)' : 'var(--block)', fontWeight: 600 }}>{fmtDeltaText(d.delta)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
                {(ch.improvedCriteria.length > 0 || ch.regressedCriteria.length > 0) && (
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', fontSize: '12px' }}>
                    <div>
                      <div style={{ fontWeight: 600, marginBottom: '4px', color: 'var(--pass)' }}>Top improved ({ch.improvedCriteria.length})</div>
                      {ch.improvedCriteria.length === 0 ? <span class="muted">None</span> : ch.improvedCriteria.slice(0, 6).map((c) => (
                        <div key={c.criterionId} style={{ marginBottom: '2px' }}>
                          <span class="num" style={{ color: 'var(--pass)' }}>{fmtDeltaText(c.delta)}</span> {c.title}
                        </div>
                      ))}
                    </div>
                    <div>
                      <div style={{ fontWeight: 600, marginBottom: '4px', color: 'var(--block)' }}>Top regressed ({ch.regressedCriteria.length})</div>
                      {ch.regressedCriteria.length === 0 ? <span class="muted">None</span> : ch.regressedCriteria.slice(0, 6).map((c) => (
                        <div key={c.criterionId} style={{ marginBottom: '2px' }}>
                          <span class="num" style={{ color: 'var(--block)' }}>{fmtDeltaText(c.delta)}</span> {c.title}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>

          <div class="panel" style={{ padding: '12px', margin: 0 }}>
            <div class="panel-hdr" style={{ marginBottom: '6px' }}>
              <h3 class="panel-title" style={{ fontSize: '14px' }}>Top findings</h3>
              {detail.findingsSource === 'latest-dossier' && <span class="muted" style={{ fontSize: '11px' }}>From latest saved dossier</span>}
            </div>
            {detail.topFindings.length === 0 ? (
              <p class="muted" style={{ margin: 0, fontSize: '12px' }}>No finding snapshot recorded for this historical run.</p>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                {detail.topFindings.map((f, i) => (
                  <div key={f.id || i} style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '12px' }}>
                    {f.severity && <SeverityBadge severity={f.severity as 'critical' | 'high' | 'medium' | 'low'} />}
                    {f.id ? <a class="u-link" href={`/findings/${encodeURIComponent(f.id)}`}>{f.title}</a> : <span>{f.title}</span>}
                    {f.estimatedGain != null && <span class="num muted" style={{ marginLeft: 'auto' }}>{formatDelta(f.estimatedGain)}</span>}
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Level 3: Models, Tokenomics, Iterations & Phase Latency */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            <div class="panel" style={{ padding: '12px', margin: 0, fontSize: '12px' }}>
              <h3 class="panel-title" style={{ fontSize: '13px', marginBottom: '6px' }}>Models &amp; orchestration</h3>
              <div>Provider: <span class="mono">{md.provider || '—'}</span></div>
              <div>Reviewer: <span class="mono">{md.primaryModel || '—'}</span></div>
              <div>Challenger: <span class="mono">{md.adversarialModel || '—'}</span></div>
              <div>Arbiter: <span class="mono">{md.arbiterModel || '—'}</span></div>
              <div>Debate mode: <span class="mono">{md.debateMode || (ov.mode === 'live-ollama' ? 'dual-cross' : 'static')}</span></div>
            </div>
            <div class="panel" style={{ padding: '12px', margin: 0, fontSize: '12px' }}>
              <h3 class="panel-title" style={{ fontSize: '13px', marginBottom: '6px' }}>Tokenomics</h3>
              <div>Prompt tokens: <span class="num">{tk.promptTokens.toLocaleString()}</span></div>
              <div>Output tokens: <span class="num">{tk.outputTokens.toLocaleString()}</span></div>
              <div>Max prompt / ctx: <span class="num">{tk.maxPromptTokensInBatch.toLocaleString()} / {tk.configuredNumCtx ? tk.configuredNumCtx.toLocaleString() : '—'}</span></div>
              <div>Limits verdict: <span class="mono">{tk.limitsCheckVerdict || '—'}</span></div>
              <div>Est. cost: <span class="num">${tk.estimatedCostUsd.toFixed(2)} (local)</span></div>
            </div>
          </div>

          <div class="panel" style={{ padding: '12px', margin: 0, fontSize: '12px' }}>
            <h3 class="panel-title" style={{ fontSize: '13px', marginBottom: '6px' }}>Iterations &amp; coverage</h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, minmax(0, 1fr))', gap: '8px' }}>
              <div>Batches: <strong class="num">{it.batchesExecuted} / {it.totalBatchesAvailable || it.batchesExecuted}</strong></div>
              <div>LLM files: <strong class="num">{it.filesSentToLlm} / {it.totalFilesQueued}</strong></div>
              <div>Static files: <strong class="num">{it.filesScanned}{it.totalRepoFiles ? ` / ${it.totalRepoFiles}` : ''}</strong></div>
              <div>Chunks: <strong class="num">{it.chunksScanned}</strong> <span class="muted">({it.chunksCached}c/{it.chunksFresh}f)</span></div>
              <div>Lines: <strong class="num">{it.linesScanned.toLocaleString()}</strong></div>
              <div>Criteria: <strong class="num">{it.criteriaEvaluated}</strong> <span class="muted">({it.gatekeepersFailed} GK gap)</span></div>
            </div>
          </div>

          {tel.hasRichTelemetry && (
            <div class="panel" style={{ padding: '12px', margin: 0 }}>
              <h3 class="panel-title" style={{ fontSize: '13px', marginBottom: '6px' }}>Phase timings</h3>
              <table class="data-table">
                <tbody>
                  {phaseRows.filter(([, v]) => v != null).map(([label, val]) => (
                    <tr key={label}>
                      <td style={{ fontSize: '12px' }}>{label}</td>
                      <td class="num" style={{ fontSize: '12px', textAlign: 'right' }}>{fmtMs(val)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {tel.batchReviews.length > 0 && (
            <div class="panel" style={{ padding: '12px', margin: 0 }}>
              <h3 class="panel-title" style={{ fontSize: '13px', marginBottom: '6px' }}>AI batch debate reviews ({tel.batchReviews.length})</h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', fontSize: '12px' }}>
                {tel.batchReviews.map((b, i) => (
                  <div key={b.batchId || i} style={{ padding: '6px 8px', borderRadius: '4px', background: 'var(--bg-2)' }}>
                    <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                      <strong class="mono">{b.group || b.batchId || `batch-${i + 1}`}</strong>
                      {b.score != null && <span class="num">score {Number(b.score).toFixed(2)}</span>}
                      {b.verdict && <span class="badge tone-neutral" style={{ fontSize: '10px' }}>{b.verdict}</span>}
                      {b.inferenceMs != null && <span class="num muted" style={{ marginLeft: 'auto' }}>{fmtMs(b.inferenceMs)}</span>}
                    </div>
                    {b.proposedChange && <div class="muted" style={{ marginTop: '2px' }}>{b.proposedChange}</div>}
                  </div>
                ))}
              </div>
            </div>
          )}

          <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
            <button type="button" class="btn sm primary" onClick={() => setExportOpen(true)}>Export agent brief</button>
            <a class="btn sm ghost" href={`/repos/${encodeURIComponent(ov.repo)}/telemetry`}>Repo telemetry tab →</a>
            <a class="btn sm ghost" href={`/repos/${encodeURIComponent(ov.repo)}`}>Open repository →</a>
          </div>
        </div>
      )}
      {target && <RepoExportDialog open={exportOpen} repo={target.repo} runId={target.runId} onClose={() => setExportOpen(false)} />}
    </Drawer>
  );
}
