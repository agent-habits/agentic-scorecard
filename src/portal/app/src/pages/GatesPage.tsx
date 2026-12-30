import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient } from '../api/client';
import type { GateRunResponse, RepoListItem } from '../api/types';
import { PageHeader } from '../components/AppShell';
import { VerdictBadge } from '../components/Badges';
import { Field, Select } from '../components/Controls';
import { DataTable } from '../components/DataTable';
import { CopyCommand, pushToast } from '../components/Overlays';
import { RepoBranchesPanel } from '../components/RepoBranchesPanel';
import { EmptyState, ErrorPanel, Skeleton } from '../components/Widgets';
import { formatDelta, formatScore } from '../lib/format';
import { buildGateCliCommand, mapGateVerdictKey } from '../lib/ops-helpers';

export function GatesPage({ gateId, repoScope }: { gateId?: string; repoScope?: string }): JSX.Element {
  const loc = useLocation();
  const [gates, setGates] = useState<GateRunResponse[] | null>(null);
  const [repos, setRepos] = useState<RepoListItem[]>([]);
  const [active, setActive] = useState<GateRunResponse | null>(null);
  const [repo, setRepo] = useState(repoScope || '');
  const [baseBranch, setBaseBranch] = useState('main');
  const [minScore, setMinScore] = useState(6.5);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    setError(null);
    apiClient.gates().then((res) => setGates(res.gates ?? [])).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => {
    load();
    apiClient.portfolio()
      .then((pf) => {
        const list = (pf.repos ?? []) as unknown as RepoListItem[];
        setRepos(list);
        if (list.length > 0 && !repo) setRepo(list[0].repoName);
      })
      .catch(() => undefined);
  }, []);

  useEffect(() => {
    if (!gateId) return;
    apiClient.gateDetail(gateId).then(setActive).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  }, [gateId]);

  useEffect(() => {
    const target = repoScope || repo;
    if (!target) return;
    apiClient.governanceEffective(target)
      .then((eff) => {
        if (eff.defaultBaseBranch) setBaseBranch(eff.defaultBaseBranch);
        if (eff.minimumPassScore != null) setMinScore(eff.minimumPassScore);
      })
      .catch(() => undefined);
  }, [repoScope, repo]);

  const onRun = (e: Event) => {
    e.preventDefault();
    if (!repo) { pushToast('Select a repository.'); return; }
    setBusy(true);
    setError(null);
    apiClient.runGate(repo, baseBranch.trim() || 'main', Number(minScore))
      .then((res) => {
        setActive(res);
        load();
        pushToast(`Live gate complete: ${res.verdict}`);
        loc.route(`/gates/${encodeURIComponent(res.gateId)}`);
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const renderCard = (g: GateRunResponse) => {
    const cmp = ((g as unknown as Record<string, unknown>).comparison ?? {}) as Record<string, unknown>;
    return (
      <div class="panel">
        <div class="panel-hdr">
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
            <VerdictBadge verdict={mapGateVerdictKey(g.verdict)} label={g.verdict} />
            <span class="badge tone-advisory">Live, not saved</span>
            <span class="mono muted" style={{ fontSize: '12px' }}>{g.gateId}</span>
          </div>
          <span class="num" style={{ fontSize: '16px', fontWeight: 600 }}>
            {formatScore(g.score)} / {formatScore(g.minScore)}
          </span>
        </div>
        <div class="sec-ink" style={{ fontSize: '13px', marginBottom: '10px' }}>
          Repository: <strong>{g.repoName}</strong> · Baseline: <code>{String(cmp.status ?? 'NO_PRIOR_BASELINE')}</code> · Delta: <span class="num">{formatDelta(Number(cmp.delta ?? 0))}</span>
        </div>
        {g.blockingReasons.length > 0 && (
          <div style={{ marginBottom: '10px' }}>
            <strong style={{ fontSize: '12px' }}>Blocking reasons</strong>
            <ul style={{ margin: '4px 0 0', paddingLeft: '18px', fontSize: '13px' }}>
              {g.blockingReasons.map((r, i) => <li key={i}>{r}</li>)}
            </ul>
          </div>
        )}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
          <strong style={{ fontSize: '12px' }}>PR comment Markdown</strong>
          <button type="button" class="btn sm ghost" onClick={() => { navigator.clipboard?.writeText(g.prCommentMarkdown); pushToast('Copied PR comment Markdown.'); }}>Copy comment</button>
        </div>
        <pre class="diff-view">{g.prCommentMarkdown}</pre>
      </div>
    );
  };

  const visibleGates = gates ? (repoScope ? gates.filter((g) => g.repoName === repoScope) : gates) : null;

  return (
    <>
      {!repoScope && (
        <PageHeader
          title="Gates"
          question="Did this change regress?"
          actions={gateId ? <a class="btn ghost" href="/gates">← All gates</a> : undefined}
        />
      )}

      {!gateId && (
        <div class="panel">
          <form onSubmit={onRun} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <div class="form-grid">
              <Field id="gate-repo" label="Repository">
                <Select id="gate-repo" value={repo} onChange={setRepo} options={repos.map((r) => ({ value: r.repoName, label: r.repoName }))} />
              </Field>
              <Field id="gate-branch" label="Base branch">
                <input id="gate-branch" class="input mono" value={baseBranch} onInput={(e) => setBaseBranch((e.target as HTMLInputElement).value)} />
              </Field>
              <Field id="gate-min" label="Minimum pass score">
                <input id="gate-min" class="input num" type="number" step="0.1" min="1" max="10" value={minScore} onInput={(e) => setMinScore(Number((e.target as HTMLInputElement).value))} />
              </Field>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flexWrap: 'wrap' }}>
              <button type="submit" class="btn primary" disabled={busy || !repo}>{busy ? 'Running gate…' : 'Run gate'}</button>
              <span class="muted" style={{ fontSize: '12px' }}>Evaluates live without overwriting saved run history.</span>
            </div>
            <CopyCommand command={buildGateCliCommand({ baseBranch, minScore })} />
          </form>
        </div>
      )}

      {error && <ErrorPanel message={error} onRetry={load} />}
      {active && renderCard(active)}
      {!gateId && (repoScope || repo) && <RepoBranchesPanel repo={repoScope || repo} baseBranch={baseBranch} minScore={Number(minScore)} />}

      {!gateId && (
        <div class="panel">
          <h2 class="panel-title" style={{ marginBottom: '10px' }}>Recent live gate runs</h2>
          {!visibleGates ? <Skeleton rows={3} /> : visibleGates.length === 0 ? (
            <EmptyState title="No gate runs in this session" reason="Run a live PR non-regression check above to preview a pass, hold, or block decision." />
          ) : (
            <DataTable
              rows={visibleGates as unknown as Record<string, unknown>[]}
              rowKey={(r) => String(r.gateId)}
              columns={[
                { key: 'id', label: 'Gate ID', render: (r) => <a class="u-link mono" href={`/gates/${encodeURIComponent(String(r.gateId))}`}>{String(r.gateId)}</a> },
                { key: 'repo', label: 'Repository', render: (r) => <span>{String(r.repoName)}</span> },
                { key: 'verdict', label: 'Verdict', render: (r) => <VerdictBadge verdict={mapGateVerdictKey(String(r.verdict))} label={String(r.verdict)} /> },
                { key: 'score', label: 'Score', render: (r) => <span class="num">{formatScore(Number(r.score))}</span> },
                { key: 'tag', label: 'Persistence', render: () => <span class="badge tone-advisory">Live, not saved</span> },
              ]}
            />
          )}
        </div>
      )}
    </>
  );
}
