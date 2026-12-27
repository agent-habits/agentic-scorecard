import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { apiClient } from '../api/client';
import type { HealthResponse } from '../api/types';
import { PageHeader } from '../components/AppShell';
import { Field, Select } from '../components/Controls';
import { CopyCommand, pushToast } from '../components/Overlays';
import { ErrorPanel, Skeleton } from '../components/Widgets';

const SECTIONS = [
  { key: 'providers', label: 'Providers' },
  { key: 'workspaces', label: 'Workspaces' },
  { key: 'integrations', label: 'Integrations' },
  { key: 'exports', label: 'Exports' },
  { key: 'diagnostics', label: 'Diagnostics' },
];

export function SettingsPage({ section = 'providers' }: { section?: string }): JSX.Element {
  const active = SECTIONS.some((s) => s.key === section) ? section : 'providers';
  const [providerCfg, setProviderCfg] = useState<{ provider: string; baseUrl: string; primaryModel: string; adversarialModel: string } | null>(null);
  const [testResult, setTestResult] = useState<string | null>(null);
  const [workspaces, setWorkspaces] = useState<Array<Record<string, unknown>> | null>(null);
  const [integrations, setIntegrations] = useState<Array<Record<string, unknown>> | null>(null);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [zipTier, setZipTier] = useState('full-catalog');
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setError(null);
    if (active === 'providers') {
      apiClient.providers()
        .then((res) => setProviderCfg({
          provider: String(res.provider ?? 'ollama'),
          baseUrl: String(res.baseUrl ?? 'http://127.0.0.1:11434'),
          primaryModel: String(res.primaryModel ?? ''),
          adversarialModel: String(res.adversarialModel ?? ''),
        }))
        .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
    } else if (active === 'workspaces') {
      apiClient.repos().then((res) => setWorkspaces(res.repos ?? [])).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
    } else if (active === 'integrations') {
      apiClient.integrations().then((res) => setIntegrations(res.integrations ?? [])).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
    } else if (active === 'diagnostics') {
      apiClient.health().then(setHealth).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
    }
  }, [active]);

  const saveProviders = (e: Event) => {
    e.preventDefault();
    if (!providerCfg) return;
    apiClient.saveProviders(providerCfg)
      .then(() => pushToast('Saved model provider settings.'))
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const testConn = () => {
    setTestResult('Testing…');
    apiClient.testProviders(providerCfg?.baseUrl)
      .then((res) => setTestResult(res.reachable ? `Reachable (${String(res.installedCount ?? 0)} model(s) installed)` : `Unreachable: ${String(res.error ?? 'offline')}`))
      .catch((err: unknown) => setTestResult(err instanceof Error ? err.message : String(err)));
  };

  return (
    <>
      <PageHeader title="Settings" question="How are providers, workspaces, and exports configured?" />
      <nav class="tabs" role="tablist" aria-label="Settings sections">
        {SECTIONS.map((s) => (
          <a key={s.key} href={`/settings/${s.key}`} role="tab" aria-selected={active === s.key} class={`tab-link${active === s.key ? ' active' : ''}`}>
            {s.label}
          </a>
        ))}
      </nav>
      {error && <ErrorPanel message={error} />}

      {active === 'providers' && (
        <div class="panel" style={{ maxWidth: '680px' }}>
          {!providerCfg ? <Skeleton rows={4} /> : (
            <form onSubmit={saveProviders} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div class="form-grid">
                <Field id="prv-type" label="Provider">
                  <Select id="prv-type" value={providerCfg.provider} onChange={(v) => setProviderCfg({ ...providerCfg, provider: v })} options={[
                    { value: 'ollama', label: 'ollama' },
                    { value: 'openai-compatible', label: 'openai-compatible' },
                    { value: 'bundled-docker', label: 'bundled-docker' },
                  ]} />
                </Field>
                <Field id="prv-url" label="Endpoint URL">
                  <input id="prv-url" class="input mono" value={providerCfg.baseUrl} onInput={(e) => setProviderCfg({ ...providerCfg, baseUrl: (e.target as HTMLInputElement).value })} />
                </Field>
                <Field id="prv-m1" label="Reviewer model">
                  <input id="prv-m1" class="input mono" value={providerCfg.primaryModel} onInput={(e) => setProviderCfg({ ...providerCfg, primaryModel: (e.target as HTMLInputElement).value })} />
                </Field>
                <Field id="prv-m2" label="Challenger model">
                  <input id="prv-m2" class="input mono" value={providerCfg.adversarialModel} onInput={(e) => setProviderCfg({ ...providerCfg, adversarialModel: (e.target as HTMLInputElement).value })} />
                </Field>
              </div>
              <div style={{ display: 'flex', gap: '8px', alignItems: 'center', flexWrap: 'wrap' }}>
                <button type="submit" class="btn primary">Save settings</button>
                <button type="button" class="btn" onClick={testConn}>Test connection</button>
                {testResult && <span class="muted" style={{ fontSize: '12px' }}>{testResult}</span>}
              </div>
            </form>
          )}
        </div>
      )}

      {active === 'workspaces' && (
        <div class="panel">
          <div class="panel-hdr">
            <h2 class="panel-title">Tracked workspaces</h2>
            <a class="btn sm primary" href="/repos/new">Add repository</a>
          </div>
          {!workspaces ? <Skeleton rows={3} /> : workspaces.length === 0 ? <p class="muted">No workspaces tracked.</p> : (
            <div class="table-wrap">
              <table class="data-table">
                <thead><tr><th>Name</th><th>Path</th><th>Storage</th><th>Action</th></tr></thead>
                <tbody>
                  {workspaces.map((w) => {
                    const name = String(w.name ?? '');
                    return (
                      <tr key={name}>
                        <td class="mono">{name}</td>
                        <td class="mono muted" style={{ fontSize: '12px' }}>{String(w.path ?? '')}</td>
                        <td class="mono muted" style={{ fontSize: '12px' }}>.repo-scoring/</td>
                        <td><button type="button" class="btn sm ghost" onClick={() => apiClient.removeRepo(name).then(() => { pushToast(`Removed ${name}`); setWorkspaces((prev) => (prev ?? []).filter((x) => x.name !== name)); })}>Remove</button></td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {active === 'integrations' && (
        <div class="panel">
          <h2 class="panel-title" style={{ marginBottom: '10px' }}>Integrations &amp; operational feeds</h2>
          {!integrations ? <Skeleton rows={4} /> : (
            <div class="table-wrap">
              <table class="data-table">
                <thead><tr><th>Integration</th><th>Status</th><th>Detail</th></tr></thead>
                <tbody>
                  {integrations.map((it, i) => (
                    <tr key={String(it.id ?? i)}>
                      <td><strong>{String(it.title ?? it.name ?? it.id)}</strong></td>
                      <td><span class={`badge tone-${it.status === 'ACTIVE' ? 'pass' : 'neutral'}`}>{String(it.status ?? 'UNKNOWN')}</span></td>
                      <td class="muted" style={{ fontSize: '12px' }}>{String(it.description ?? it.summary ?? '')}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {active === 'exports' && (
        <div class="panel" style={{ maxWidth: '680px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div>
            <h2 class="panel-title" style={{ marginBottom: '6px' }}>Air-gapped offline kit (.zip)</h2>
            <p class="sec-ink" style={{ margin: '0 0 10px', fontSize: '13px' }}>Single downloadable bundle containing YAML rubrics, agent skills, rules, and templates.</p>
            <div style={{ display: 'flex', gap: '10px', alignItems: 'center', marginBottom: '10px' }}>
              <Select id="exp-tier" value={zipTier} onChange={setZipTier} options={[
                { value: 'full-catalog', label: 'full-catalog' },
                { value: 'comprehensive', label: 'comprehensive' },
                { value: 'standard', label: 'standard' },
                { value: 'lite', label: 'lite' },
              ]} />
              <a class="btn primary" href={`/api/v1/exports/offline-zip?tier=${encodeURIComponent(zipTier)}`}>Download ZIP</a>
            </div>
            <CopyCommand command={`python scorecard.py --export-zip --zip-tier ${zipTier}`} />
          </div>
          <div style={{ borderTop: '1px solid var(--rule)', paddingTop: '12px' }}>
            <h2 class="panel-title" style={{ marginBottom: '6px' }}>Posture badge export</h2>
            <CopyCommand command="python scorecard.py --target . --export-badge docs/assets/badges/scorecard.svg" />
          </div>
        </div>
      )}

      {active === 'diagnostics' && (
        <div class="panel">
          <h2 class="panel-title" style={{ marginBottom: '8px' }}>System diagnostics (`/api/v1/health`)</h2>
          {!health ? <Skeleton rows={4} /> : <pre class="diff-view">{JSON.stringify(health, null, 2)}</pre>}
        </div>
      )}
    </>
  );
}
