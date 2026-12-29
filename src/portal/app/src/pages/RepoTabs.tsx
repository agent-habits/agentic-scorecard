import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient } from '../api/client';
import type { RepoSummaryResponse } from '../api/types';
import { formatDisciplineShort, Sparkline } from '../components/Charts';
import { Field, Select, Toggle } from '../components/Controls';
import { DataTable } from '../components/DataTable';
import { pushToast } from '../components/Overlays';
import { ScoreMeter } from '../components/ScoreMeter';
import { DiffView, ErrorPanel, Skeleton } from '../components/Widgets';
import { formatScore, relativeTime } from '../lib/format';
import {
  configToFormState,
  filterScorecardTree,
  formStateToConfigUpdates,
  type ConfigFormState,
  type ScorecardDiscipline,
} from '../lib/scorecard-helpers';

export function RepoSummaryTab({ repo, summary }: { repo: string; summary: RepoSummaryResponse }): JSX.Element {
  const verdict = (summary.verdict ?? {}) as { reasons?: string[]; threshold?: number };
  const threshold = Number(verdict.threshold ?? 6.5);
  const disciplines = (summary.disciplines ?? []) as Array<{ id: string; title?: string; score?: number }>;
  const trendScores = (summary.trend ?? []).map((t) => Number((t as { score?: number }).score)).filter((n) => Number.isFinite(n));

  return (
    <div class="grid-2">
      <div class="panel">
        <div class="panel-hdr"><h2 class="panel-title">Verdict reasons</h2></div>
        <ul style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>
          {(verdict.reasons ?? ['No reasons recorded.']).map((r, i) => <li key={i} class="sec-ink" style={{ marginBottom: '4px' }}>{r}</li>)}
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
                  {d.title || formatDisciplineShort(d.id)}
                </a>
                <ScoreMeter score={d.score ?? null} threshold={threshold} size="sm" />
                <span class="num muted" style={{ fontSize: '12px' }}>{formatScore(d.score ?? null)}</span>
              </div>
            ))}
          </div>
        )}
      </div>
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
  const discOpts = [{ value: '', label: 'All disciplines' }, ...data.map((d) => ({ value: d.id, label: d.title || formatDisciplineShort(d.id) }))];

  return (
    <div>
      <div class="panel" style={{ display: 'flex', flexWrap: 'wrap', gap: '12px', alignItems: 'center', padding: '12px 14px' }}>
        <Select id="sc-disc-filter" ariaLabel="Filter by discipline" value={discFilter} options={discOpts} onChange={setDiscFilter} />
        <Toggle id="sc-below-only" label={`Below threshold only (< ${threshold.toFixed(2)})`} checked={belowOnly} onChange={setBelowOnly} />
      </div>
      {filtered.map((d) => (
        <details key={d.id} class="tree-group" open={Boolean(discFilter) || belowOnly}>
          <summary>
            <span>{d.title || formatDisciplineShort(d.id)}</span>
            <ScoreMeter score={d.score ?? null} threshold={threshold} size="sm" />
          </summary>
          <div class="tree-body">
            {(d.domains ?? []).map((dom) => (
              <div key={dom.id} style={{ paddingTop: '10px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px', fontWeight: 500, marginBottom: '6px' }}>
                  <span>{dom.title || dom.id}</span>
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
  const [data, setData] = useState<{ components: Array<Record<string, unknown>>; anomalies: Array<Record<string, unknown>> } | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiClient.repoComponents(repo)
      .then((res) => setData({ components: res.components, anomalies: res.anomalies }))
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  }, [repo]);

  if (error) return <ErrorPanel message={error} />;
  if (!data) return <div class="panel"><Skeleton rows={4} /></div>;

  return (
    <div class="panel">
      <div class="panel-hdr">
        <h2 class="panel-title">Subsystems ({data.components.length})</h2>
        <span class="muted" style={{ fontSize: '12px' }}>{data.anomalies.length} anomal{data.anomalies.length === 1 ? 'y' : 'ies'}</span>
      </div>
      <DataTable
        rows={data.components}
        rowKey={(r) => String(r.id ?? r.path)}
        columns={[
          { key: 'id', label: 'Component', sortable: true, sortValue: (r) => String(r.id ?? r.path), render: (r) => <span class="mono">{String(r.id ?? r.path)}</span> },
          { key: 'maturity', label: 'Maturity', render: (r) => <span class="badge tone-neutral">{String(r.maturity ?? 'unknown')}</span> },
          { key: 'score', label: 'Score', sortable: true, sortValue: (r) => Number(r.score ?? 0), render: (r) => <span class="num">{formatScore(r.score as number | null)}</span> },
          { key: 'tags', label: 'Tags', render: (r) => <span class="muted" style={{ fontSize: '12px' }}>{Array.isArray(r.tags) ? r.tags.join(', ') : '—'}</span> },
          { key: 'action', label: 'Action', render: () => <a class="btn sm ghost" href={`/repos/${encodeURIComponent(repo)}/config`}>Edit config</a> },
        ]}
      />
    </div>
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
  const loc = useLocation();
  const [form, setForm] = useState<ConfigFormState | null>(null);
  const [diffText, setDiffText] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    apiClient.repoConfig(repo)
      .then((res) => setForm(configToFormState(res)))
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  }, [repo]);

  if (error) return <ErrorPanel message={error} />;
  if (!form) return <div class="panel"><Skeleton rows={5} /></div>;

  const onPreview = () => {
    setBusy(true); setSaved(false);
    apiClient.previewRepoConfig(repo, formStateToConfigUpdates(form))
      .then((res) => setDiffText(res.diff || 'No changes compared to current config.'))
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const onSave = () => {
    setBusy(true);
    apiClient.saveRepoConfig(repo, formStateToConfigUpdates(form))
      .then(() => { setSaved(true); pushToast('Saved repository config.'); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  return (
    <div class="panel">
      <div class="panel-hdr"><h2 class="panel-title">Configuration workbench</h2></div>
      <div class="form-grid" style={{ marginBottom: '12px' }}>
        <Field id="cfg-profile" label="Default profile">
          <Select id="cfg-profile" value={form.profile} onChange={(v) => setForm({ ...form, profile: v })} options={[
            { value: 'lite', label: 'lite' }, { value: 'standard', label: 'standard' },
            { value: 'comprehensive', label: 'comprehensive' }, { value: 'full-catalog', label: 'full-catalog' },
          ]} />
        </Field>
        <Field id="cfg-strict" label="Scoring strictness">
          <Select id="cfg-strict" value={form.scoringStrictness} onChange={(v) => setForm({ ...form, scoringStrictness: v })} options={[
            { value: 'enterprise-strict', label: 'enterprise-strict' }, { value: 'balanced', label: 'balanced' }, { value: 'lenient', label: 'lenient' },
          ]} />
        </Field>
        <Field id="cfg-horizon" label="Planning horizon">
          <Select id="cfg-horizon" value={form.planningHorizon} onChange={(v) => setForm({ ...form, planningHorizon: v })} options={[
            { value: 'conservative', label: 'conservative' }, { value: 'next-step', label: 'next-step' },
            { value: 'quarterly', label: 'quarterly' }, { value: 'aaa-north-star', label: 'aaa-north-star' },
          ]} />
        </Field>
        <Field id="cfg-min" label="Minimum pass score">
          <input id="cfg-min" class="input num" type="number" step="0.1" min="1" max="10" value={form.minimumPassScore} onInput={(e) => setForm({ ...form, minimumPassScore: Number((e.target as HTMLInputElement).value) })} />
        </Field>
        <Field id="cfg-lines" label="Max file lines">
          <input id="cfg-lines" class="input num" type="number" step="10" min="50" max="2000" value={form.maxFileLines} onInput={(e) => setForm({ ...form, maxFileLines: Number((e.target as HTMLInputElement).value) })} />
        </Field>
      </div>
      <div class="grid-2" style={{ marginBottom: '12px' }}>
        <Field id="cfg-excludes" label="Exclude paths (one glob per line)">
          <textarea id="cfg-excludes" class="textarea" value={form.excludePathsText} onInput={(e) => setForm({ ...form, excludePathsText: (e.target as HTMLTextAreaElement).value })} />
        </Field>
        <Field id="cfg-disabled" label="Disabled disciplines (one ID per line)">
          <textarea id="cfg-disabled" class="textarea" value={form.disabledDisciplinesText} onInput={(e) => setForm({ ...form, disabledDisciplinesText: (e.target as HTMLTextAreaElement).value })} />
        </Field>
      </div>
      <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginBottom: '12px' }}>
        <button type="button" class="btn" disabled={busy} onClick={onPreview}>Preview diff</button>
        <button type="button" class="btn primary" disabled={busy} onClick={onSave}>Save changes</button>
        {saved && (
          <button type="button" class="btn" onClick={() => apiClient.startScan({ repo, profile: form.profile, mode: 'static', asyncRun: true }).then(() => { pushToast('Started rescan.'); loc.route('/scans'); })}>
            Scan now
          </button>
        )}
      </div>
      {diffText && <DiffView diff={diffText} />}
    </div>
  );
}
