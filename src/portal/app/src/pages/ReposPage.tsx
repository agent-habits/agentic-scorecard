import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient } from '../api/client';
import type { PortfolioResponse, RepoListItem } from '../api/types';
import { PageHeader } from '../components/AppShell';
import { PostureBadge } from '../components/Badges';
import { Sparkline } from '../components/Charts';
import { Field, Select } from '../components/Controls';
import { DataTable } from '../components/DataTable';
import { CopyCommand, pushToast } from '../components/Overlays';
import { RepoExportDialog } from '../components/RepoExportDialog';
import { ScoreMeter } from '../components/ScoreMeter';
import { EmptyState, ErrorPanel, Skeleton } from '../components/Widgets';
import { formatScore, relativeTime } from '../lib/format';

export function ReposPage(): JSX.Element {
  const loc = useLocation();
  const [data, setData] = useState<PortfolioResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState<string | null>(null);
  const [exportRepo, setExportRepo] = useState<string | null>(null);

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
                    <a class="u-link repo-name-cell" style={{ fontWeight: 500 }} title={String(r.repoName)} href={`/repos/${encodeURIComponent(String(r.repoName))}`}>{String(r.repoName)}</a>
                    <div class="mono muted repo-name-cell" style={{ fontSize: '11px', maxWidth: '210px' }} title={String(r.path ?? '')}>{String(r.path ?? '')}</div>
                  </div>
                ),
              },
              {
                key: 'posture', label: 'Posture',
                render: (r) => {
                  const p = r.posture as RepoListItem['posture'];
                  return <PostureBadge status={p?.status ?? 'not_scanned'} label={p?.label ?? 'Not scanned'} tone={p?.tone ?? 'neutral'} />;
                },
              },
              {
                key: 'score', label: 'Merged score', sortable: true, sortValue: (r) => Number(r.mergedScore ?? r.score ?? -1),
                render: (r) => {
                  const p = r.posture as RepoListItem['posture'];
                  const v = r.verdict as RepoListItem['verdict'];
                  const bd = r.scoringBreakdown as RepoListItem['scoringBreakdown'];
                  return (
                    <div>
                      <ScoreMeter score={(r.mergedScore as number | null | undefined) ?? (r.score as number | null)} threshold={p?.referenceScore ?? v?.threshold ?? 6.5} delta={(r.delta as number | null) ?? null} />
                      {bd && <div class="muted num" style={{ fontSize: '11px', marginTop: '2px' }}>Rules {formatScore(bd.deterministicScore)}{bd.hasAiReview ? ` · AI ${formatScore(bd.aiReviewScore)}` : ''}</div>}
                    </div>
                  );
                },
              },
              {
                key: 'trend', label: 'Trend',
                render: (r) => {
                  const v = r.verdict as RepoListItem['verdict'];
                  return <Sparkline scores={(r.trendScores as number[]) ?? []} threshold={v?.threshold ?? 6.5} width={64} height={22} />;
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
                      <button type="button" class="btn sm ghost" onClick={() => setExportRepo(name)}>Export</button>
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
      <RepoExportDialog open={Boolean(exportRepo)} repo={exportRepo || ''} onClose={() => setExportRepo(null)} />
    </>
  );
}

export function AddRepoPage(): JSX.Element {
  const loc = useLocation();
  const [repoPath, setRepoPath] = useState('');
  const [scanMode, setScanMode] = useState<'none' | 'static' | 'live-ollama'>('static');
  const [parentDir, setParentDir] = useState('');
  const [discovered, setDiscovered] = useState<Array<{ name: string; path: string; hasExistingReport: boolean; alreadyTracked: boolean }>>([]);
  const [selected, setSelected] = useState<Record<string, boolean>>({});
  const [discoverBusy, setDiscoverBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const onSubmit = (e: Event) => {
    e.preventDefault();
    const clean = repoPath.trim();
    if (!clean) { setError('Enter an existing local directory path.'); return; }
    setBusy(true);
    setError(null);
    const shouldScan = scanMode !== 'none';
    apiClient.addRepo(clean, shouldScan, shouldScan ? { mode: scanMode, profile: 'comprehensive' } : undefined)
      .then((res) => {
        const name = String(res.workspace?.name ?? '');
        pushToast(`Added repository ${name}.`);
        loc.route(shouldScan ? '/scans' : `/repos/${encodeURIComponent(name)}`);
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const onDiscover = () => {
    const dir = parentDir.trim();
    if (!dir) { setError('Enter a parent folder path (e.g. C:\\dev).'); return; }
    setDiscoverBusy(true);
    setError(null);
    apiClient.discoverDir(dir)
      .then((res) => {
        setDiscovered(res.repos ?? []);
        const init: Record<string, boolean> = {};
        for (const r of res.repos ?? []) if (!r.alreadyTracked) init[r.path] = true;
        setSelected(init);
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => setDiscoverBusy(false));
  };

  const onBatchAdd = async () => {
    const chosen = discovered.filter((r) => selected[r.path] && !r.alreadyTracked);
    if (chosen.length === 0) return;
    setBusy(true);
    setError(null);
    const shouldScan = scanMode !== 'none';
    let added = 0;
    try {
      for (const item of chosen) {
        await apiClient.addRepo(item.path, shouldScan, shouldScan ? { mode: scanMode, profile: 'comprehensive' } : undefined);
        added += 1;
      }
      pushToast(`Added ${added} repositor${added === 1 ? 'y' : 'ies'}.`);
      loc.route(shouldScan ? '/scans' : '/repos');
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  };

  const chosenCount = discovered.filter((r) => selected[r.path] && !r.alreadyTracked).length;

  return (
    <>
      <PageHeader
        title="Add repository"
        question="Which local directory or workspace folder should be tracked?"
        actions={<a class="btn ghost" href="/repos">← Back to repositories</a>}
      />
      <div class="grid-2">
        <div class="panel">
          <h2 class="panel-title" style={{ marginBottom: '12px' }}>Single repository</h2>
          <form onSubmit={onSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
            <Field id="add-repo-path" label="Local repository directory path">
              <input id="add-repo-path" class="input mono" type="text" value={repoPath} placeholder="/path/to/my-repo" onInput={(e) => setRepoPath((e.target as HTMLInputElement).value)} />
            </Field>
            <Field id="add-repo-mode" label="Scan after adding">
              <Select id="add-repo-mode" value={scanMode} onChange={(v) => setScanMode(v as 'none' | 'static' | 'live-ollama')} options={[
                { value: 'none', label: "Don't scan yet" },
                { value: 'static', label: 'Rules only (fast static check)' },
                { value: 'live-ollama', label: 'Rules + AI review (Ollama, queued sequentially)' },
              ]} />
            </Field>
            {error && <ErrorPanel message={error} />}
            <div style={{ display: 'flex', gap: '8px' }}>
              <button type="submit" class="btn primary" disabled={busy}>{busy ? 'Adding…' : (scanMode === 'none' ? 'Save repository' : 'Save and scan')}</button>
              <a class="btn ghost" href="/repos">Cancel</a>
            </div>
          </form>
          <div style={{ marginTop: '18px', paddingTop: '14px', borderTop: '1px solid var(--rule)' }}>
            <div class="muted" style={{ fontSize: '12px', marginBottom: '6px' }}>CLI equivalent</div>
            <CopyCommand command={`python scorecard.py --target "${repoPath.trim() || '/path/to/repo'}" --feedback-report${scanMode === 'live-ollama' ? ' --llm-live' : ''}`} />
          </div>
        </div>

        <div class="panel">
          <h2 class="panel-title" style={{ marginBottom: '12px' }}>Discover repositories in folder</h2>
          <div style={{ display: 'flex', gap: '8px', alignItems: 'flex-end', marginBottom: '12px' }}>
            <div style={{ flex: 1 }}>
              <Field id="discover-dir" label="Parent workspace folder">
                <input id="discover-dir" class="input mono" type="text" value={parentDir} placeholder="C:\dev or ~/src" onInput={(e) => setParentDir((e.target as HTMLInputElement).value)} />
              </Field>
            </div>
            <button type="button" class="btn" disabled={discoverBusy} onClick={onDiscover}>{discoverBusy ? 'Finding…' : 'Find repos'}</button>
          </div>
          {discovered.length > 0 && (
            <>
              <div style={{ maxHeight: '220px', overflowY: 'auto', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', padding: '8px', marginBottom: '12px' }}>
                {discovered.map((r) => (
                  <label key={r.path} style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '4px 0', fontSize: '13px', opacity: r.alreadyTracked ? 0.55 : 1 }}>
                    <input type="checkbox" disabled={r.alreadyTracked} checked={Boolean(selected[r.path])} onChange={(e) => setSelected((prev) => ({ ...prev, [r.path]: (e.target as HTMLInputElement).checked }))} />
                    <span class="mono">{r.name}</span>
                    {r.alreadyTracked && <span class="badge tone-neutral">Tracked</span>}
                    {!r.alreadyTracked && r.hasExistingReport && <span class="badge tone-pass">Report ready</span>}
                  </label>
                ))}
              </div>
              <button type="button" class="btn primary" disabled={busy || chosenCount === 0} onClick={onBatchAdd}>
                {busy ? 'Adding…' : `Add selected (${chosenCount})`}
              </button>
            </>
          )}
        </div>
      </div>
    </>
  );
}
