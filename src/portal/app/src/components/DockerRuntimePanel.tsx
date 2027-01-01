import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import {
  runtimeClient,
  type ComposeActionResponse,
  type RuntimeConfig,
  type RuntimeSnapshotResponse,
} from '../api/runtime-client';
import { Field, Select, Toggle } from './Controls';
import { CopyCommand, pushToast } from './Overlays';
import { ErrorPanel, Skeleton } from './Widgets';

export function DockerRuntimePanel(): JSX.Element {
  const [snap, setSnap] = useState<RuntimeSnapshotResponse | null>(null);
  const [cfg, setCfg] = useState<RuntimeConfig | null>(null);
  const [extraText, setExtraText] = useState('');
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState<string | null>(null);
  const [confirmAction, setConfirmAction] = useState<'up' | 'down' | null>(null);
  const [actionResult, setActionResult] = useState<ComposeActionResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    setError(null);
    runtimeClient.getRuntime()
      .then((res) => {
        setSnap(res);
        setCfg(res.config);
        setExtraText((res.config.extraModels ?? []).join(', '));
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => setLoading(false));
  };

  useEffect(() => { load(); }, []);

  if (loading || !cfg || !snap) {
    return error ? <ErrorPanel message={error} onRetry={load} /> : <div class="panel"><Skeleton rows={6} /></div>;
  }

  const hw = snap.hardware;
  const gen = snap.generated;
  const canControl = Boolean(hw.canControlDocker);
  const enabledCount = Number(cfg.services.llmRuntime) + Number(cfg.services.scoringDb) + Number(cfg.services.scoringService);

  const normalizedCfg = (): RuntimeConfig => ({
    ...cfg,
    extraModels: extraText.split(',').map((s) => s.trim()).filter(Boolean),
  });

  const saveAndGenerate = (override?: RuntimeConfig) => {
    const next = override ?? normalizedCfg();
    setBusy('generate');
    setError(null);
    runtimeClient.saveRuntime(next)
      .then((res) => {
        setSnap(res);
        setCfg(res.config);
        setExtraText((res.config.extraModels ?? []).join(', '));
        pushToast(`Saved & wrote ${res.generated.composePath}`);
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(null));
  };

  const runAction = (action: 'up' | 'down' | 'restart' | 'ps' | 'logs', confirm = false) => {
    setBusy(action);
    setConfirmAction(null);
    setError(null);
    runtimeClient.runRuntimeAction({ action, config: normalizedCfg(), confirm })
      .then((res) => {
        setActionResult(res);
        if (res.ok) pushToast(`Docker action '${action}' completed.`);
        else pushToast(res.error || `Action '${action}' returned exit code ${res.exitCode}.`);
        load();
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(null));
  };

  const setSvc = (k: keyof RuntimeConfig['services'], v: boolean) => setCfg({ ...cfg, services: { ...cfg.services, [k]: v } });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div class="panel" style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
          <span class={`badge tone-${hw.dockerInstalled ? 'pass' : 'block'}`}>Docker CLI: {hw.dockerInstalled ? 'Yes' : 'No'}</span>
          <span class={`badge tone-${hw.composeAvailable ? 'pass' : 'block'}`}>Compose v2: {hw.composeAvailable ? 'Yes' : 'No'}</span>
          <span class={`badge tone-${hw.dockerDaemonRunning ? 'pass' : 'hold'}`}>Daemon: {hw.dockerDaemonRunning ? `Running (${hw.dockerServerVersion || 'ok'})` : 'Offline'}</span>
          <span class={`badge tone-${hw.nvidiaGpuDetected ? 'advisory' : 'neutral'}`}>
            {hw.gpuName ? `${hw.gpuName}${hw.vramGb ? ` · ${hw.vramGb.toFixed(1)} GB` : ''}` : 'CPU only'}
          </span>
          <span class={`badge tone-${snap.hostOllamaReachable ? 'pass' : 'neutral'}`}>Host Ollama: {snap.hostOllamaReachable ? 'Listening' : 'Offline'}</span>
          {hw.insideContainer && (
            <span class={`badge tone-${hw.dockerSocketAvailable ? 'advisory' : 'hold'}`}>
              {hw.dockerSocketAvailable ? 'Container + docker.sock' : 'Container (no socket)'}
            </span>
          )}
        </div>
        <button type="button" class="btn sm" disabled={Boolean(busy)} onClick={load}>Refresh host</button>
      </div>

      {error && <ErrorPanel message={error} />}

      {gen.warnings.map((w, i) => (
        <div key={i} role="status" style={{ padding: '8px 12px', borderRadius: 'var(--r-sm)', background: 'var(--hold-wash)', border: '1px solid var(--hold)', color: 'var(--ink)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '10px', flexWrap: 'wrap', fontSize: '12.5px' }}>
          <span>{w}</span>
          {w.includes('11435') && (
            <button type="button" class="btn sm" onClick={() => saveAndGenerate({ ...normalizedCfg(), ollamaPort: 11435 })}>Use port 11435</button>
          )}
          {w.includes('8766') && (
            <button type="button" class="btn sm" onClick={() => saveAndGenerate({ ...normalizedCfg(), portalPort: 8766 })}>Use port 8766</button>
          )}
        </div>
      ))}

      <div class="panel">
        <div class="panel-hdr">
          <h2 class="panel-title">Dynamic Docker Compose service builder</h2>
          <span class="mono muted" style={{ fontSize: '12px' }}>{enabledCount} service{enabledCount === 1 ? '' : 's'} enabled</span>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '10px', marginBottom: '14px' }}>
          <div style={{ padding: '10px 12px', background: 'var(--surface-2)', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)' }}>
            <Toggle id="rt-svc-llm" label="llm-runtime (Bundled Ollama)" checked={cfg.services.llmRuntime} onChange={(v) => setSvc('llmRuntime', v)} />
            <p class="muted" style={{ fontSize: '11.5px', margin: '6px 0 0' }}>Auto-pulls your configured Primary, Challenger, and Arbiter models into a persistent volume.</p>
          </div>
          <div style={{ padding: '10px 12px', background: 'var(--surface-2)', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)' }}>
            <Toggle id="rt-svc-db" label="scoring-db (PostgreSQL 16)" checked={cfg.services.scoringDb} onChange={(v) => setSvc('scoringDb', v)} />
            <p class="muted" style={{ fontSize: '11.5px', margin: '6px 0 0' }}>Optional persistent PostgreSQL container for multi-user or centralized score storage.</p>
          </div>
          <div style={{ padding: '10px 12px', background: 'var(--surface-2)', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)' }}>
            <Toggle id="rt-svc-app" label="scoring-service (Portal + API)" checked={cfg.services.scoringService} onChange={(v) => setSvc('scoringService', v)} />
            <p class="muted" style={{ fontSize: '11.5px', margin: '6px 0 0' }}>Containerized Console &amp; API mounting {snap.workspaceCount} tracked workspace{snap.workspaceCount === 1 ? '' : 's'} read-only.</p>
          </div>
        </div>

        <div class="form-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', marginBottom: '12px' }}>
          <Field id="rt-gpu" label="GPU acceleration">
            <Select id="rt-gpu" value={cfg.gpuMode} onChange={(v) => setCfg({ ...cfg, gpuMode: v as RuntimeConfig['gpuMode'] })} options={[
              { value: 'auto', label: 'auto (detect GPU)' },
              { value: 'nvidia', label: 'nvidia (force GPU)' },
              { value: 'cpu', label: 'cpu (no GPU reservation)' },
            ]} />
          </Field>
          <Field id="rt-oll-port" label="Ollama host port">
            <input id="rt-oll-port" type="number" class="input mono" value={cfg.ollamaPort} onInput={(e) => setCfg({ ...cfg, ollamaPort: Number((e.target as HTMLInputElement).value) || 11434 })} />
          </Field>
          <Field id="rt-pg-port" label="Postgres host port">
            <input id="rt-pg-port" type="number" class="input mono" value={cfg.postgresPort} onInput={(e) => setCfg({ ...cfg, postgresPort: Number((e.target as HTMLInputElement).value) || 5432 })} />
          </Field>
          <Field id="rt-portal-port" label="Container Portal port">
            <input id="rt-portal-port" type="number" class="input mono" value={cfg.portalPort} onInput={(e) => setCfg({ ...cfg, portalPort: Number((e.target as HTMLInputElement).value) || 8766 })} />
          </Field>
          <Field id="rt-api-port" label="Container API port">
            <input id="rt-api-port" type="number" class="input mono" value={cfg.apiPort} onInput={(e) => setCfg({ ...cfg, apiPort: Number((e.target as HTMLInputElement).value) || 8780 })} />
          </Field>
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '12px', alignItems: 'flex-end', marginBottom: '14px' }}>
          <div style={{ flex: 1, minWidth: '240px' }}>
            <Field id="rt-extra" label="Extra models to pre-pull (comma-separated)">
              <input id="rt-extra" class="input mono" placeholder="e.g. deepseek-r1:8b, nomic-embed-text:latest" value={extraText} onInput={(e) => setExtraText((e.target as HTMLInputElement).value)} />
            </Field>
          </div>
          <Toggle id="rt-mount" label="Mount all tracked workspaces (:ro)" checked={cfg.mountWorkspaces} onChange={(v) => setCfg({ ...cfg, mountWorkspaces: v })} />
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
          <button type="button" class="btn primary" disabled={Boolean(busy)} onClick={() => saveAndGenerate()}>
            {busy === 'generate' ? 'Generating…' : 'Save & Generate Compose'}
          </button>
          <button type="button" class="btn" disabled={Boolean(busy) || !canControl || enabledCount === 0} onClick={() => setConfirmAction('up')}>
            {busy === 'up' ? 'Starting…' : 'Start selected containers'}
          </button>
          <button type="button" class="btn" disabled={Boolean(busy) || !canControl} onClick={() => runAction('restart', true)}>Restart</button>
          <button type="button" class="btn ghost" disabled={Boolean(busy) || !canControl} onClick={() => setConfirmAction('down')}>Stop stack</button>
          <button type="button" class="btn ghost" disabled={Boolean(busy) || !canControl} onClick={() => runAction('ps')}>Refresh status</button>
          <button type="button" class="btn ghost" disabled={Boolean(busy) || !canControl} onClick={() => runAction('logs')}>View logs</button>
        </div>

        {confirmAction && (
          <div style={{ marginTop: '10px', padding: '8px 12px', background: 'var(--surface-2)', border: '1px solid var(--rule-strong)', borderRadius: 'var(--r-sm)', display: 'flex', gap: '10px', alignItems: 'center', flexWrap: 'wrap', fontSize: '12.5px' }}>
            <span>{confirmAction === 'up' ? `Run docker compose up -d --build for ${enabledCount} service(s)?` : 'Stop and remove containers in this Compose stack (volumes are preserved)?'}</span>
            <button type="button" class="btn sm primary" onClick={() => runAction(confirmAction, true)}>Confirm {confirmAction}</button>
            <button type="button" class="btn sm ghost" onClick={() => setConfirmAction(null)}>Cancel</button>
          </div>
        )}

        {!canControl && (
          <p class="muted" style={{ fontSize: '12px', margin: '8px 0 0' }}>
            Direct container start/stop is disabled because Docker daemon control is unavailable in this process. Save &amp; copy the generated command below to run manually.
          </p>
        )}
      </div>

      <div class="panel">
        <h2 class="panel-title" style={{ marginBottom: '8px' }}>Managed containers</h2>
        {(snap.containers.containers ?? []).length === 0 ? (
          <p class="muted" style={{ margin: 0, fontSize: '13px' }}>{snap.containers.note || snap.containers.error || 'No containers currently running for this generated stack.'}</p>
        ) : (
          <div class="table-wrap" tabIndex={0} role="region" aria-label="Managed containers">
            <table class="data-table">
              <thead><tr><th>Service</th><th>Container</th><th>State</th><th>Health</th><th>Ports</th></tr></thead>
              <tbody>
                {snap.containers.containers.map((c) => (
                  <tr key={c.name || c.service}>
                    <td class="mono">{c.service}</td>
                    <td class="mono muted">{c.name}</td>
                    <td><span class={`badge tone-${c.state === 'running' ? 'pass' : 'neutral'}`}>{c.state}</span></td>
                    <td>{c.health || '—'}</td>
                    <td class="mono" style={{ fontSize: '12px' }}>{c.ports || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div class="panel" style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
        <div class="muted" style={{ fontSize: '12px' }}>Generated Compose command</div>
        <CopyCommand command={gen.commandString} />
        <details>
          <summary style={{ cursor: 'pointer', fontSize: '12.5px', fontWeight: 500 }}>Preview generated docker-compose.generated.yml ({gen.composeExists ? 'saved on disk' : 'preview'})</summary>
          <pre class="diff-view" style={{ marginTop: '8px', maxHeight: '340px' }}>{gen.composeYaml}</pre>
        </details>
        {actionResult && (actionResult.stdout || actionResult.stderr || actionResult.error) && (
          <details open>
            <summary style={{ cursor: 'pointer', fontSize: '12.5px', fontWeight: 500 }}>Last action output ({actionResult.action})</summary>
            <pre class="diff-view" style={{ marginTop: '8px', maxHeight: '260px' }}>{[actionResult.stdout, actionResult.stderr, actionResult.error].filter(Boolean).join('\n')}</pre>
          </details>
        )}
      </div>
    </div>
  );
}
