import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient } from '../api/client';
import type { RepoListItem, ScanJob } from '../api/types';
import { PageHeader } from '../components/AppShell';
import { StatusBadge } from '../components/Badges';
import { Field, Select } from '../components/Controls';
import { DataTable } from '../components/DataTable';
import { CopyCommand, Dialog, pushToast } from '../components/Overlays';
import { RepoExportDialog } from '../components/RepoExportDialog';
import { ScanHistoryPanel } from '../components/ScanHistoryPanel';
import { ErrorPanel, Skeleton } from '../components/Widgets';
import { relativeTime } from '../lib/format';
import { buildScanCliCommand } from '../lib/ops-helpers';

export function ScansPage({ scanId, repoScope }: { scanId?: string; repoScope?: string }): JSX.Element {
  const loc = useLocation();
  const [jobs, setJobs] = useState<ScanJob[] | null>(null);
  const [repos, setRepos] = useState<RepoListItem[]>([]);
  const [activeJob, setActiveJob] = useState<(ScanJob & { stage?: string; startedAt?: string; durationMs?: number; result?: Record<string, unknown>; error?: string }) | null>(null);
  const [sseLines, setSseLines] = useState<string[]>([]);
  const [error, setError] = useState<string | null>(null);

  const [newOpen, setNewOpen] = useState(false);
  const [selRepo, setSelRepo] = useState(repoScope || '');
  const [profile, setProfile] = useState('comprehensive');
  const [mode, setMode] = useState('static');
  const [ollamaUrl, setOllamaUrl] = useState('http://127.0.0.1:11434');
  const [primaryModel, setPrimaryModel] = useState('');
  const [adversarialModel, setAdversarialModel] = useState('');
  const [scanStrategy, setScanStrategy] = useState('dual-cross');
  const [scanScope, setScanScope] = useState<'full' | 'gaps' | 'selective'>('full');
  const [includePathsText, setIncludePathsText] = useState('');
  const [maxBatches, setMaxBatches] = useState('all');
  const [probeStatus, setProbeStatus] = useState<string | null>(null);
  const [discoveredModels, setDiscoveredModels] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [exportOpen, setExportOpen] = useState(false);
  const [histTick, setHistTick] = useState(0);

  const loadList = () => {
    setError(null);
    apiClient.scans()
      .then((res) => setJobs(res.jobs ?? []))
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
    setHistTick((n) => n + 1);
  };

  useEffect(() => {
    loadList();
    apiClient.portfolio()
      .then((pf) => {
        const list = (pf.repos ?? []) as unknown as RepoListItem[];
        setRepos(list);
        if (list.length > 0 && !selRepo) setSelRepo(list[0].repoName);
      })
      .catch(() => undefined);
    apiClient.providers()
      .then((prv) => {
        const url = prv.baseUrl ? String(prv.baseUrl) : 'http://127.0.0.1:11434';
        if (prv.baseUrl) setOllamaUrl(url);
        if (prv.primaryModel) setPrimaryModel(String(prv.primaryModel));
        if (prv.adversarialModel) setAdversarialModel(String(prv.adversarialModel));
        apiClient.testProviders(url).then((st) => {
          if (st.reachable) { setMode('live-ollama'); setDiscoveredModels(((st.models as Array<{ name?: string }>) ?? []).map((m) => String(m.name || '')).filter(Boolean)); }
        }).catch(() => undefined);
      })
      .catch(() => undefined);
  }, []);

  useEffect(() => {
    if (!scanId) { setActiveJob(null); return; }
    apiClient.scanDetail(scanId)
      .then((j) => {
        setActiveJob(j);
        setSseLines(j.logs ?? []);
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));

    if (typeof EventSource === 'undefined') return;
    const es = new EventSource(`/api/v1/scans/${encodeURIComponent(scanId)}/events`);
    es.addEventListener('log', (ev) => {
      try {
        const d = JSON.parse((ev as MessageEvent).data) as { line?: string };
        if (d.line) setSseLines((prev) => (prev.includes(d.line!) ? prev : [...prev, d.line!]));
      } catch { /* ignore malformed line */ }
    });
    es.addEventListener('done', () => {
      es.close();
      apiClient.scanDetail(scanId).then(setActiveJob).catch(() => undefined);
      loadList();
    });
    es.onerror = () => { es.close(); };
    return () => { es.close(); };
  }, [scanId]);

  const testProvider = () => {
    setProbeStatus('Checking…');
    apiClient.testProviders(ollamaUrl)
      .then((res) => {
        const ok = Boolean(res.reachable);
        const cnt = Number(res.installedCount ?? 0);
        if (ok) setDiscoveredModels(((res.models as Array<{ name?: string }>) ?? []).map((m) => String(m.name || '')).filter(Boolean));
        setProbeStatus(ok ? `Reachable (${cnt} model${cnt === 1 ? '' : 's'} installed)` : `Unreachable: ${String(res.error ?? 'offline')}`);
      })
      .catch((err: unknown) => setProbeStatus(err instanceof Error ? err.message : String(err)));
  };

  const launchScan = (e: Event) => {
    e.preventDefault();
    if (!selRepo) { pushToast('Select a repository to scan.'); return; }
    setBusy(true);
    apiClient.startScan({
      repo: selRepo, profile, mode, scanStrategy, scanScope, maxBatches,
      includePaths: scanScope === 'selective' ? includePathsText.split(',').map((s) => s.trim()).filter(Boolean) : undefined,
      ollamaUrl: mode === 'live-ollama' ? ollamaUrl : undefined,
      primaryModel: primaryModel || undefined,
      adversarialModel: adversarialModel || undefined,
      asyncRun: true,
    })
      .then((job) => {
        pushToast(`Launched scan ${job.jobId}.`);
        setNewOpen(false);
        loadList();
        loc.route(`/scans/${encodeURIComponent(job.jobId)}`);
      })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const cancel = (id: string) => {
    apiClient.cancelScan(id)
      .then((j) => { pushToast(`Cancelled scan ${id}.`); setActiveJob(j); loadList(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  if (scanId) {
    return (
      <>
        <PageHeader
          title={`Scan ${scanId}`}
          question="What ran, what is running, and how did it go?"
          actions={
            <>
              {activeJob && (activeJob.status === 'queued' || activeJob.status === 'running') && (
                <button type="button" class="btn" onClick={() => cancel(scanId)}>Cancel scan</button>
              )}
              <a class="btn ghost" href="/scans">← All scans</a>
            </>
          }
        />
        {error ? <ErrorPanel message={error} /> : !activeJob ? <div class="panel"><Skeleton rows={5} /></div> : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div class="panel" style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '16px' }}>
              <StatusBadge status={activeJob.status} />
              <span class="mono">{activeJob.repo}</span>
              <span class="muted">{activeJob.profile} · {activeJob.mode === 'live-ollama' ? 'Rules + AI review' : 'Rules only'}</span>
              <span class="num" style={{ marginLeft: 'auto' }}>{activeJob.progressPct}%</span>
            </div>
            <div class="panel">
              <h2 class="panel-title" style={{ marginBottom: '10px' }}>Phase timeline</h2>
              <ol style={{ margin: 0, paddingLeft: '20px', fontSize: '13px' }}>
                {(activeJob.phases ?? []).map((ph, i) => (
                  <li key={i} class="sec-ink" style={{ marginBottom: '4px' }}>
                    <strong>{String(ph.name ?? 'Phase')}</strong> <span class="num muted">({String(ph.pct ?? 0)}%)</span>
                  </li>
                ))}
              </ol>
              {activeJob.result && (
                <div style={{ marginTop: '14px', paddingTop: '12px', borderTop: '1px solid var(--rule)', display: 'flex', gap: '12px', alignItems: 'center' }}>
                  <span class="num">Result score: {String(activeJob.result.finalScore ?? '—')}</span>
                  <button type="button" class="btn sm primary" onClick={() => setExportOpen(true)}>Export agent brief</button>
                  <a class="u-link" href={`/repos/${encodeURIComponent(activeJob.repo)}`}>Open repository →</a>
                </div>
              )}
              {activeJob.error && <div style={{ marginTop: '12px' }}><ErrorPanel message={activeJob.error} /></div>}
            </div>
            <div class="panel">
              <h2 class="panel-title" style={{ marginBottom: '8px' }}>Log stream</h2>
              <pre class="diff-view" style={{ maxHeight: '300px' }}>{sseLines.join('\n') || 'Waiting for log output…'}</pre>
            </div>
            <RepoExportDialog open={exportOpen} repo={activeJob.repo} onClose={() => setExportOpen(false)} />
          </div>
        )}
      </>
    );
  }

  const queueAllAi = async () => {
    if (repos.length === 0) { pushToast('No tracked repositories to queue.'); return; }
    setBusy(true);
    let queued = 0;
    try {
      for (const r of repos) {
        await apiClient.startScan({
          repo: r.repoName, profile: 'comprehensive', mode: 'live-ollama',
          ollamaUrl, primaryModel: primaryModel || undefined, adversarialModel: adversarialModel || undefined,
          maxBatches: 2, rediscover: true, asyncRun: true,
        });
        queued += 1;
      }
      pushToast(`Queued ${queued} sequential AI scan${queued === 1 ? '' : 's'} (Ollama FIFO).`);
      loadList();
    } catch (err: unknown) {
      pushToast(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  };

  const visibleJobs = jobs ? (repoScope ? jobs.filter((j) => j.repo === repoScope) : jobs) : null;

  return (
    <>
      {!repoScope ? (
        <PageHeader
          title="Scans"
          question="What ran, what is running, and how did it go?"
          actions={
            <>
              <button type="button" class="btn" disabled={busy || repos.length === 0} onClick={queueAllAi}>Scan all (AI queue)</button>
              <button type="button" class="btn primary" onClick={() => setNewOpen(true)}>New scan</button>
            </>
          }
        />
      ) : (
        <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: '12px' }}>
          <button type="button" class="btn primary" onClick={() => { setSelRepo(repoScope); setNewOpen(true); }}>New scan for {repoScope}</button>
        </div>
      )}
      {error && <ErrorPanel message={error} onRetry={loadList} />}
      {!visibleJobs && !error && <div class="panel"><Skeleton rows={4} /></div>}
      {visibleJobs && visibleJobs.length > 0 && (
        <div class="panel">
          <div class="panel-hdr"><h2 class="panel-title">Active &amp; session scan jobs ({visibleJobs.length})</h2></div>
          <DataTable
            rows={visibleJobs as unknown as Record<string, unknown>[]}
            rowKey={(r) => String(r.jobId)}
            columns={[
              { key: 'status', label: 'Status', render: (r) => <StatusBadge status={String(r.status)} /> },
              { key: 'repo', label: 'Repository', render: (r) => <a class="u-link" href={`/repos/${encodeURIComponent(String(r.repo))}`}>{String(r.repo)}</a> },
              { key: 'profile', label: 'Depth', render: (r) => <span class="mono">{String(r.profile)}</span> },
              { key: 'mode', label: 'Mode', render: (r) => <span>{r.mode === 'live-ollama' ? 'Rules + AI review' : 'Rules only'}</span> },
              { key: 'started', label: 'Started', render: (r) => <span class="muted">{relativeTime(r.startedAt as string | null)}</span> },
              { key: 'pct', label: 'Progress', render: (r) => <span class="num">{r.status === 'queued' && Number(r.queuePosition ?? 0) > 0 ? `Q#${String(r.queuePosition)}` : `${String(r.progressPct ?? 0)}%`}</span> },
              {
                key: 'actions', label: 'Actions',
                render: (r) => {
                  const id = String(r.jobId);
                  const active = r.status === 'queued' || r.status === 'running';
                  return (
                    <div class="row-actions">
                      <a class="btn sm ghost" href={`/scans/${encodeURIComponent(id)}`}>Details</a>
                      {active && <button type="button" class="btn sm ghost" onClick={() => cancel(id)}>Cancel</button>}
                    </div>
                  );
                },
              },
            ]}
          />
        </div>
      )}
      <ScanHistoryPanel repoScope={repoScope} repoOptions={repos.map((r) => r.repoName)} refreshKey={histTick} />

      <Dialog open={newOpen} title="Launch new scan" onClose={() => setNewOpen(false)}>
        <form onSubmit={launchScan} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <div class="form-grid">
            <Field id="sc-repo" label="Repository">
              <Select id="sc-repo" value={selRepo} onChange={setSelRepo} options={repos.map((r) => ({ value: r.repoName, label: r.repoName }))} />
            </Field>
            <Field id="sc-prof" label="Depth profile">
              <Select id="sc-prof" value={profile} onChange={setProfile} options={[
                { value: 'lite', label: 'lite' }, { value: 'standard', label: 'standard' },
                { value: 'comprehensive', label: 'comprehensive' }, { value: 'full-catalog', label: 'full-catalog' },
              ]} />
            </Field>
            <Field id="sc-mode" label="Review mode">
              <Select id="sc-mode" value={mode} onChange={setMode} options={[
                { value: 'static', label: 'Rules only' },
                { value: 'live-ollama', label: 'Rules + AI review' },
              ]} />
            </Field>
          </div>
          <div class="form-grid">
            <Field id="sc-scope" label="Scan scope">
              <Select id="sc-scope" value={scanScope} onChange={(v) => setScanScope(v as 'full' | 'gaps' | 'selective')} options={[
                { value: 'full', label: 'Full repo (all batches)' },
                { value: 'gaps', label: 'Complete coverage gaps only' },
                { value: 'selective', label: 'Selective directories / components' },
              ]} />
            </Field>
            {scanScope === 'selective' && (
              <Field id="sc-paths" label="Target paths (comma-separated)">
                <input id="sc-paths" class="input mono" value={includePathsText} placeholder="src, public, tests" onInput={(e) => setIncludePathsText((e.target as HTMLInputElement).value)} />
              </Field>
            )}
          </div>
          {mode === 'live-ollama' && (
            <div class="panel" style={{ marginBottom: 0 }}>
              <div class="form-grid">
                <Field id="sc-url" label="Provider endpoint">
                  <input id="sc-url" class="input mono" value={ollamaUrl} onInput={(e) => setOllamaUrl((e.target as HTMLInputElement).value)} />
                </Field>
                <Field id="sc-m1" label="Reviewer model (optional)">
                  <input id="sc-m1" list="sc-discovered-models" class="input mono" value={primaryModel} placeholder="Auto" onInput={(e) => setPrimaryModel((e.target as HTMLInputElement).value)} />
                </Field>
                <Field id="sc-m2" label="Challenger model (optional)">
                  <input id="sc-m2" list="sc-discovered-models" class="input mono" value={adversarialModel} placeholder="Auto" onInput={(e) => setAdversarialModel((e.target as HTMLInputElement).value)} />
                </Field>
                <datalist id="sc-discovered-models">{discoveredModels.map((m) => <option key={m} value={m} />)}</datalist>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '8px' }}>
                <button type="button" class="btn sm" onClick={testProvider}>Test connection</button>
                {probeStatus && <span class="muted" style={{ fontSize: '12px' }}>{probeStatus}</span>}
              </div>
            </div>
          )}
          <details>
            <summary class="muted" style={{ cursor: 'pointer', fontSize: '12px' }}>Advanced orchestration</summary>
            <div class="form-grid" style={{ marginTop: '8px' }}>
              <Field id="sc-strat" label="Scan strategy">
                <Select id="sc-strat" value={scanStrategy} onChange={setScanStrategy} options={[
                  { value: 'dual-cross', label: 'dual-cross' },
                  { value: 'file-first', label: 'file-first' },
                  { value: 'discipline-first', label: 'discipline-first' },
                ]} />
              </Field>
              <Field id="sc-batch" label="Max batches">
                <input id="sc-batch" class="input mono" value={maxBatches} onInput={(e) => setMaxBatches((e.target as HTMLInputElement).value)} />
              </Field>
            </div>
          </details>
          <div>
            <div class="muted" style={{ fontSize: '12px', marginBottom: '4px' }}>CLI equivalent</div>
            <CopyCommand command={buildScanCliCommand({ profile, mode, scanStrategy, maxBatches })} />
          </div>
          <div style={{ display: 'flex', gap: '8px' }}>
            <button type="submit" class="btn primary" disabled={busy || !selRepo}>{busy ? 'Starting…' : 'Start scan'}</button>
            <button type="button" class="btn ghost" onClick={() => setNewOpen(false)}>Cancel</button>
          </div>
        </form>
      </Dialog>
    </>
  );
}
