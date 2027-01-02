import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { apiClient } from '../api/client';
import type { HealthResponse } from '../api/types';
import { PageHeader } from '../components/AppShell';
import { Select } from '../components/Controls';
import { DockerRuntimePanel } from '../components/DockerRuntimePanel';
import { GitHubAuthCard } from '../components/GitHubAuthCard';
import { IntegrationsManager } from '../components/IntegrationsManager';
import { CopyCommand, pushToast } from '../components/Overlays';
import { ProvidersSettingsPanel } from '../components/ProvidersSettingsPanel';
import { ErrorPanel, Skeleton } from '../components/Widgets';

const SECTIONS = [
  { key: 'providers', label: 'AI Models & Cost Throttle', hint: 'Choose local or cloud models, endpoints, and context limits.' },
  { key: 'runtime', label: 'Scan Depth & Speed Throttle', hint: 'Control local/Docker execution containers and hardware usage.' },
  { key: 'workspaces', label: 'Repositories', hint: 'Manage local repositories tracked by this Governance Console.' },
  { key: 'integrations', label: 'Integrations', hint: 'Configure GitHub auth, SIEM exports, and operational feeds.' },
  { key: 'exports', label: 'Backup & Export', hint: 'Download offline rubric kits, badges, and system diagnostics.' },
] as const;

export function SettingsPage({ section = 'providers' }: { section?: string }): JSX.Element {
  const showDiagDefault = section === 'diagnostics';
  const active = showDiagDefault ? 'exports' : (SECTIONS.some((s) => s.key === section) ? section : 'providers');
  const activeMeta = SECTIONS.find((s) => s.key === active) ?? SECTIONS[0];
  const [workspaces, setWorkspaces] = useState<Array<Record<string, unknown>> | null>(null);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [zipTier, setZipTier] = useState('full-catalog');
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setError(null);
    if (active === 'workspaces') {
      apiClient.repos().then((res) => setWorkspaces(res.repos ?? [])).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
    } else if (active === 'exports') {
      apiClient.health().then(setHealth).catch(() => undefined);
    }
  }, [active]);

  return (
    <>
      <PageHeader title="Settings" question={activeMeta.hint} />
      <nav class="tabs" role="tablist" aria-label="Settings task groups">
        {SECTIONS.map((s) => (
          <a key={s.key} href={`/settings/${s.key}`} role="tab" aria-selected={active === s.key} class={`tab-link${active === s.key ? ' active' : ''}`}>
            {s.label}
          </a>
        ))}
      </nav>
      {error && <ErrorPanel message={error} />}

      {active === 'providers' && <ProvidersSettingsPanel />}
      {active === 'runtime' && <DockerRuntimePanel />}

      {active === 'workspaces' && (
        <div class="panel">
          <div class="panel-hdr">
            <h2 class="panel-title">Tracked repositories</h2>
            <a class="btn sm primary" href="/repos/new">Add repository</a>
          </div>
          {!workspaces ? <Skeleton rows={3} /> : workspaces.length === 0 ? <p class="muted">No repositories tracked yet.</p> : (
            <div class="table-wrap">
              <table class="data-table">
                <thead><tr><th>Name</th><th>Path</th><th>Local storage</th><th>Action</th></tr></thead>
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
        <>
          <GitHubAuthCard />
          <IntegrationsManager />
        </>
      )}

      {active === 'exports' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
          <div class="panel" style={{ maxWidth: '720px', display: 'flex', flexDirection: 'column', gap: '16px', marginBottom: 0 }}>
            <div>
              <h2 class="panel-title" style={{ marginBottom: '6px' }}>Air-gapped offline kit (.zip)</h2>
              <p class="sec-ink" style={{ margin: '0 0 10px', fontSize: '13px' }}>Portable bundle containing Markdown/YAML rubrics, agent skills, rules, and templates.</p>
              <div style={{ display: 'flex', gap: '10px', alignItems: 'center', marginBottom: '10px', flexWrap: 'wrap' }}>
                <Select id="exp-tier" ariaLabel="Select offline bundle tier" value={zipTier} onChange={setZipTier} options={[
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

          <details class="panel" open={showDiagDefault} style={{ marginBottom: 0, maxWidth: '720px' }}>
            <summary style={{ cursor: 'pointer', fontWeight: 600, fontSize: '13.5px' }}>System diagnostics (`/api/v1/health`)</summary>
            <div style={{ marginTop: '10px' }}>
              {!health ? <Skeleton rows={3} /> : <pre class="diff-view">{JSON.stringify(health, null, 2)}</pre>}
            </div>
          </details>
        </div>
      )}
    </>
  );
}
