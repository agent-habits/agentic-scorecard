import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient } from '../api/client';
import type { PortfolioResponse, RepoListItem } from '../api/types';
import { PageHeader } from '../components/AppShell';
import { VerdictBadge } from '../components/Badges';
import { Sparkline } from '../components/Charts';
import { Field, Toggle } from '../components/Controls';
import { DataTable } from '../components/DataTable';
import { CopyCommand, pushToast } from '../components/Overlays';
import { ScoreMeter } from '../components/ScoreMeter';
import { EmptyState, ErrorPanel, Skeleton } from '../components/Widgets';
import { relativeTime } from '../lib/format';

export function ReposPage(): JSX.Element {
  const loc = useLocation();
  const [data, setData] = useState<PortfolioResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState<string | null>(null);

  const load = () => {
    setError(null);
    apiClient.portfolio().then(setData).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => { load(); }, []);

  const removeRepo = (name: string) => {
    setBusy(name);
    apiClient.removeRepo(name)
      .then(() => { pushToast(`Removed ${name} from active portal session.`); load(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(null));
  };

  const scanRepo = (name: string) => {
    setBusy(name);
    apiClient.startScan({ repo: name, profile: 'comprehensive', mode: 'static', asyncRun: true })
      .then(() => { pushToast(`Started scan for ${name}.`); loc.route('/scans'); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(null));
  };

  const repos = (data?.repos ?? []) as unknown as RepoListItem[];

  return (
    <>
      <PageHeader
        title="Repositories"
        question="Which repos am I tracking, and how healthy is each?"
        actions={<a class="btn primary" href="/repos/new">Add repository</a>}
      />
      {error && <ErrorPanel message={error} onRetry={load} />}
      {!data && !error && <div class="panel"><Skeleton rows={4} /></div>}
      {data && repos.length === 0 && (
        <EmptyState
          title="No repositories registered"
          reason="Add a local directory path to begin tracking posture, findings, and config drift."
          actionLabel="Add repository"
          onAction={() => loc.route('/repos/new')}
          cliCommand="python scorecard.py --serve-portal /path/to/repo --port 8765"
        />
      )}
      {data && repos.length > 0 && (
        <div class="panel">
          <DataTable
            rows={repos as unknown as Record<string, unknown>[]}
            rowKey={(r) => String(r.repoName)}
            columns={[
              {
                key: 'repo', label: 'Repository', sortable: true, sortValue: (r) => String(r.repoName),
                render: (r) => (
                  <div>
                    <a class="u-link" style={{ fontWeight: 500 }} href={`/repos/${encodeURIComponent(String(r.repoName))}`}>{String(r.repoName)}</a>
                    <div class="mono muted" style={{ fontSize: '11px' }}>{String(r.path ?? '')}</div>
                  </div>
                ),
              },
              {
                key: 'verdict', label: 'Verdict',
                render: (r) => { const v = r.verdict as RepoListItem['verdict']; return <VerdictBadge verdict={v?.verdict ?? 'not_scanned'} label={v?.label} />; },
              },
              {
                key: 'score', label: 'Score vs threshold', sortable: true, sortValue: (r) => Number(r.score ?? -1),
                render: (r) => {
                  const v = r.verdict as RepoListItem['verdict'];
                  return <ScoreMeter score={r.score as number | null} threshold={v?.threshold ?? 6.5} delta={(r.delta as number | null) ?? null} />;
                },
              },
              {
                key: 'trend', label: 'Trend',
                render: (r) => {
                  const v = r.verdict as RepoListItem['verdict'];
                  return <Sparkline scores={(r.trendScores as number[]) ?? []} threshold={v?.threshold ?? 6.5} />;
                },
              },
              {
                key: 'findings', label: 'Open findings', sortable: true, sortValue: (r) => Number(r.openFindings ?? 0),
                render: (r) => <span class="num">{String(r.openFindings ?? 0)}</span>,
              },
              {
                key: 'scanned', label: 'Last scanned',
                render: (r) => <span class="muted">{relativeTime(r.lastScannedAt as string | null)}</span>,
              },
              {
                key: 'actions', label: 'Actions',
                render: (r) => {
                  const name = String(r.repoName);
                  return (
                    <div class="row-actions">
                      <a class="btn sm ghost" href={`/repos/${encodeURIComponent(name)}`}>Open</a>
                      <button type="button" class="btn sm ghost" disabled={busy === name} onClick={() => scanRepo(name)}>Scan</button>
                      <button type="button" class="btn sm ghost" disabled={busy === name} onClick={() => removeRepo(name)}>Remove</button>
                    </div>
                  );
                },
              },
            ]}
          />
        </div>
      )}
    </>
  );
}

export function AddRepoPage(): JSX.Element {
  const loc = useLocation();
  const [repoPath, setRepoPath] = useState('');
  const [scanNow, setScanNow] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const onSubmit = (e: Event) => {
    e.preventDefault();
    const clean = repoPath.trim();
    if (!clean) { setError('Enter an existing local directory path.'); return; }
    setBusy(true);
    setError(null);
    apiClient.addRepo(clean, scanNow)
      .then((res) => {
        const name = String(res.workspace?.name ?? '');
        pushToast(`Added repository ${name}.`);
        loc.route(scanNow ? '/scans' : `/repos/${encodeURIComponent(name)}`);
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  return (
    <>
      <PageHeader
        title="Add repository"
        question="Which local directory should be tracked?"
        actions={<a class="btn ghost" href="/repos">← Back to repositories</a>}
      />
      <div class="panel" style={{ maxWidth: '680px' }}>
        <form onSubmit={onSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <Field id="add-repo-path" label="Local repository directory path">
            <input
              id="add-repo-path"
              class="input mono"
              type="text"
              value={repoPath}
              placeholder="/path/to/my-repo"
              onInput={(e) => setRepoPath((e.target as HTMLInputElement).value)}
            />
          </Field>
          <Toggle id="add-repo-scan" label="Start rules-only scan immediately after adding" checked={scanNow} onChange={setScanNow} />
          {error && <ErrorPanel message={error} />}
          <div style={{ display: 'flex', gap: '8px' }}>
            <button type="submit" class="btn primary" disabled={busy}>{busy ? 'Adding…' : (scanNow ? 'Save and scan' : 'Save repository')}</button>
            <a class="btn ghost" href="/repos">Cancel</a>
          </div>
        </form>
        <div style={{ marginTop: '20px', paddingTop: '16px', borderTop: '1px solid var(--rule)' }}>
          <div class="muted" style={{ fontSize: '12px', marginBottom: '6px' }}>CLI equivalent</div>
          <CopyCommand command={`python scorecard.py --target "${repoPath.trim() || '/path/to/repo'}" --feedback-report`} />
        </div>
      </div>
    </>
  );
}
