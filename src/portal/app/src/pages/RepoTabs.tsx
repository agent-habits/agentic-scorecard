import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient } from '../api/client';
import type { RepoSummaryResponse } from '../api/types';
import type { ComponentNodeItem, HierarchicalRollupSummary } from '../api/components-client';
import { ComponentTreeTable } from '../components/ComponentTreeTable';
import { formatDisciplineShort, Sparkline } from '../components/Charts';
import { Select, Toggle } from '../components/Controls';
import { DataTable } from '../components/DataTable';
import { pushToast } from '../components/Overlays';
import { RepoConfigPanel } from '../components/RepoConfigPanel';
import { ScoreMeter } from '../components/ScoreMeter';
import { ToolingAndScorePanel } from '../components/ToolingAndScorePanel';
import { ErrorPanel, Skeleton } from '../components/Widgets';
import { cleanDisplayTitle, formatScore, relativeTime } from '../lib/format';
import {
  filterScorecardTree,
  type ScorecardDiscipline,
} from '../lib/scorecard-helpers';

export function RepoSummaryTab({ repo, summary }: { repo: string; summary: RepoSummaryResponse }): JSX.Element {
  const verdict = (summary.verdict ?? {}) as { reasons?: string[]; threshold?: number };
  const observations = summary.posture?.observations ?? verdict.reasons ?? ['No observations recorded.'];
  const threshold = Number(summary.posture?.referenceScore ?? verdict.threshold ?? 6.5);
  const disciplines = (summary.disciplines ?? []) as Array<{ id: string; title?: string; score?: number }>;
  const trendScores = (summary.trend ?? []).map((t) => Number((t as { score?: number }).score)).filter((n) => Number.isFinite(n));

  return (
    <div class="grid-2">
      <div class="panel">
        <div class="panel-hdr"><h2 class="panel-title">Observed findings &amp; posture</h2></div>
        <ul style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>
          {observations.map((r, i) => <li key={i} class="sec-ink" style={{ marginBottom: '4px' }}>{r}</li>)}
        </ul>
        <div style={{ marginTop: '16px', paddingTop: '12px', borderTop: '1px solid var(--rule)' }}>
          <div class="muted" style={{ fontSize: '12px', marginBottom: '6px' }}>Recent run trend</div>
          <Sparkline scores={trendScores} threshold={threshold} width={220} height={44} />
        </div>
        <div style={{ marginTop: '12px' }}>
          <a class="u-link" style={{ fontSize: '13px' }} href={`/repos/${encodeURIComponent(repo)}/findings`}>Open repository findings →</a>
        </div>
      </div>

      <div class="panel">
        <div class="panel-hdr"><h2 class="panel-title">Disciplines</h2></div>
        {disciplines.length === 0 ? <p class="muted" style={{ margin: 0 }}>No disciplines scored yet.</p> : (
          <div>
            {disciplines.map((d) => (
              <div key={d.id} class="disc-bar-row">
                <a class="u-link" style={{ fontSize: '13px' }} href={`/repos/${encodeURIComponent(repo)}/scorecard?discipline=${encodeURIComponent(d.id)}`}>
                  {cleanDisplayTitle(d.title) || formatDisciplineShort(d.id)}
                </a>
                <ScoreMeter score={d.score ?? null} threshold={threshold} size="sm" />
              </div>
            ))}
          </div>
        )}
      </div>
      <ToolingAndScorePanel
        scoringBreakdown={summary.scoringBreakdown}
        toolingPosture={summary.toolingPosture}
        liveLlm={summary.liveLlm}
      />
      {summary.hierarchicalRollup && summary.hierarchicalRollup.compositeScore != null && (
        <div class="panel">
          <div class="panel-hdr">
            <h2 class="panel-title">Repo vs. Component Rollup</h2>
            <a class="u-link" style={{ fontSize: '12px' }} href={`/repos/${encodeURIComponent(repo)}/components`}>Open tree →</a>
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '16px', alignItems: 'center' }}>
            <div><div class="muted" style={{ fontSize: '11px' }}>Composite</div><div class="num" style={{ fontSize: '18px', fontWeight: 600 }}>{formatScore(summary.hierarchicalRollup.compositeScore)}</div></div>
            <div><div class="muted" style={{ fontSize: '11px' }}>Repo-Wide ({Math.round((summary.hierarchicalRollup.rollupWeights?.repoWide ?? 0.3) * 100)}%)</div><div class="num">{formatScore(summary.hierarchicalRollup.repoWideScore ?? null)}</div></div>
            <div><div class="muted" style={{ fontSize: '11px' }}>Components ({Math.round((summary.hierarchicalRollup.rollupWeights?.components ?? 0.7) * 100)}%)</div><div class="num">{formatScore(summary.hierarchicalRollup.componentRollupScore ?? null)}</div></div>
          </div>
        </div>
      )}
    </div>
  );
}

export function RepoScorecardTab({ repo, initialDiscipline = '', threshold = 6.5 }: { repo: string; initialDiscipline?: string; threshold?: number }): JSX.Element {
  const [data, setData] = useState<ScorecardDiscipline[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [discFilter, setDiscFilter] = useState(initialDiscipline);
  const [belowOnly, setBelowOnly] = useState(false);

  useEffect(() => {
    apiClient.repoScorecard(repo)
      .then((res) => setData((res.disciplines ?? []) as unknown as ScorecardDiscipline[]))
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  }, [repo]);

  if (error) return <ErrorPanel message={error} />;
  if (!data) return <div class="panel"><Skeleton rows={6} /></div>;

  const filtered = filterScorecardTree(data, { disciplineFilter: discFilter, belowThresholdOnly: belowOnly, threshold });
  const discOpts = [{ value: '', label: 'All disciplines' }, ...data.map((d) => ({ value: d.id, label: cleanDisplayTitle(d.title) || formatDisciplineShort(d.id) }))];

  return (
    <div>
      <div class="panel" style={{ display: 'flex', flexWrap: 'wrap', gap: '12px', alignItems: 'center', padding: '12px 14px' }}>
        <Select id="sc-disc-filter" ariaLabel="Filter by discipline" value={discFilter} options={discOpts} onChange={setDiscFilter} />
        <Toggle id="sc-below-only" label={`Below threshold only (< ${threshold.toFixed(2)})`} checked={belowOnly} onChange={setBelowOnly} />
      </div>
      {filtered.map((d) => (
        <details key={d.id} class="tree-group" open={Boolean(discFilter) || belowOnly}>
          <summary>
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
              <span>{cleanDisplayTitle(d.title) || formatDisciplineShort(d.id)}</span>
              <a class="u-link" style={{ fontSize: '12px', fontWeight: 400 }} href={`/repos/${encodeURIComponent(repo)}/policy/disciplines/${encodeURIComponent(d.id)}`} onClick={(e) => e.stopPropagation()}>Read guide</a>
            </span>
            <ScoreMeter score={d.score ?? null} threshold={threshold} size="sm" />
          </summary>
          <div class="tree-body">
            {(d.domains ?? []).map((dom) => (
              <div key={dom.id} style={{ paddingTop: '10px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px', fontWeight: 500, marginBottom: '6px' }}>
                  <a class="u-link" href={`/repos/${encodeURIComponent(repo)}/policy/domains/${encodeURIComponent(dom.id)}`}>{dom.title || dom.id}</a>
                  <span class="num muted">{formatScore(dom.score ?? null)}</span>
                </div>
                {(dom.categories ?? []).map((cat) => (
                  <div key={cat.id} style={{ paddingLeft: '12px', marginBottom: '6px' }}>
                    {(cat.criteria ?? []).map((cr) => (
                      <div key={cr.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '4px 0', borderBottom: '1px solid var(--rule)' }}>
                        <a class="u-link" style={{ fontSize: '13px' }} href={`/repos/${encodeURIComponent(repo)}/scorecard/${encodeURIComponent(cr.id)}`}>
                          {cr.title || cr.id}
                        </a>
                        <ScoreMeter score={cr.score ?? null} threshold={threshold} size="sm" />
                      </div>
                    ))}
                  </div>
                ))}
              </div>
            ))}
          </div>
        </details>
      ))}
    </div>
  );
}

export function RepoComponentsTab({ repo }: { repo: string }): JSX.Element {
  const loc = useLocation();
  const [data, setData] = useState<{ components: ComponentNodeItem[]; anomalies: Array<Record<string, unknown>>; rollup?: HierarchicalRollupSummary } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const scanSubtree = (compPath: string) => {
    setBusy(true);
    apiClient.startScan({ repo, profile: 'comprehensive', mode: 'live-ollama', scanScope: 'selective', includePaths: [compPath], maxBatches: 'all', asyncRun: true })
      .then((job) => { pushToast(`Queued subtree AI scan for ${compPath}.`); loc.route(`/scans/${encodeURIComponent(job.jobId)}`); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  useEffect(() => {
    apiClient.repoComponents(repo)
      .then((res) => setData({ components: res.components, anomalies: res.anomalies, rollup: res.hierarchicalRollup }))
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  }, [repo]);

  if (error) return <ErrorPanel message={error} />;
  if (!data) return <div class="panel"><Skeleton rows={4} /></div>;

  return (
    <ComponentTreeTable
      repo={repo}
      components={data.components}
      anomaliesCount={data.anomalies.length}
      rollup={data.rollup}
      busy={busy}
      onScanSubtree={scanSubtree}
    />
  );
}

export function RepoHistoryTab({ repo }: { repo: string }): JSX.Element {
  const [runs, setRuns] = useState<Array<Record<string, unknown>> | null>(null);
  const [diff, setDiff] = useState<Record<string, unknown> | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiClient.repoHistory(repo)
      .then((res) => {
        setRuns(res.runs);
        if (res.runs.length >= 2) {
          const a = String(res.runs[res.runs.length - 2].runId ?? 'prev');
          const b = String(res.runs[res.runs.length - 1].runId ?? 'curr');
          apiClient.repoRunDiff(repo, a, b).then(setDiff).catch(() => undefined);
        }
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  }, [repo]);

  if (error) return <ErrorPanel message={error} />;
  if (!runs) return <div class="panel"><Skeleton rows={4} /></div>;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div class="panel">
        <h2 class="panel-title" style={{ marginBottom: '12px' }}>Saved runs ({runs.length})</h2>
        <DataTable
          rows={runs}
          rowKey={(r) => String(r.runId)}
          emptyMessage="No saved runs yet."
          columns={[
            { key: 'date', label: 'Date', render: (r) => <span class="muted">{relativeTime(r.createdAt as string | null)}</span> },
            { key: 'branch', label: 'Branch', render: (r) => <span class="mono">{String(r.branch ?? '—')}</span> },
            { key: 'commit', label: 'Commit', render: (r) => <span class="mono muted">{String(r.commitSha ?? '').slice(0, 7) || '—'}</span> },
            { key: 'score', label: 'Score', render: (r) => <span class="num">{formatScore((r.hybridScore ?? r.staticScore) as number | null)}</span> },
            { key: 'tier', label: 'Tier', render: (r) => <span class="badge tone-neutral">{String(r.tier ?? '—')}</span> },
            { key: 'ver', label: 'Rubric', render: (r) => <span class="mono muted">{String(r.rubricVersion ?? '—')}</span> },
          ]}
        />
      </div>
      {diff && (
        <div class="panel">
          <h2 class="panel-title" style={{ marginBottom: '8px' }}>Latest run diff</h2>
          <pre class="diff-view">{JSON.stringify({ overallDelta: diff.overallDelta, comparability: diff.comparability, improvedCriteria: diff.improvedCriteria, regressedCriteria: diff.regressedCriteria }, null, 2)}</pre>
        </div>
      )}
    </div>
  );
}

export function RepoConfigTab({ repo }: { repo: string }): JSX.Element {
  return <RepoConfigPanel repo={repo} />;
}
