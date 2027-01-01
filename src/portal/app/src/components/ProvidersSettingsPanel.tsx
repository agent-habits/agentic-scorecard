import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { apiClient } from '../api/client';
import {
  runtimeClient,
  type DiscoveredModel,
  type ModelPullJob,
  type ProviderDiscoveryResponse,
} from '../api/runtime-client';
import { Field, Select } from './Controls';
import { pushToast } from './Overlays';
import { ErrorPanel, Skeleton } from './Widgets';

const CUSTOM_VAL = '__custom__';
const DEFAULT_URLS: Record<string, string> = {
  ollama: 'http://127.0.0.1:11434',
  'bundled-docker': 'http://127.0.0.1:11435',
  'openai-compatible': 'http://127.0.0.1:1234/v1',
};

function modelOptLabel(m: DiscoveredModel): string {
  const parts: string[] = [];
  if (m.sizeGB > 0) parts.push(`${m.sizeGB.toFixed(1)} GB`);
  if (m.family && m.family !== 'unknown') parts.push(m.family);
  if (m.isEmbedding) parts.push('embedding');
  else if (m.fitsVram === false) parts.push('exceeds VRAM');
  else if (m.fitsVram === true && m.sizeGB > 0) parts.push('fits VRAM');
  return parts.length > 0 ? `${m.name} (${parts.join(' · ')})` : m.name;
}

function RoleModelField({
  id, label, value, models, onChange,
}: {
  id: string; label: string; value: string; models: DiscoveredModel[]; onChange: (v: string) => void;
}): JSX.Element {
  const chatModels = models.filter((m) => !m.isEmbedding);
  const inList = chatModels.some((m) => m.name === value);
  const [customMode, setCustomMode] = useState(!inList && Boolean(value));

  useEffect(() => {
    if (chatModels.some((m) => m.name === value)) setCustomMode(false);
  }, [value, chatModels.length]);

  const opts = [
    { value: '', label: 'Auto / inherit' },
    ...chatModels.map((m) => ({ value: m.name, label: modelOptLabel(m) })),
    { value: CUSTOM_VAL, label: 'Custom model tag…' },
  ];

  return (
    <Field id={id} label={label}>
      <Select
        id={id}
        value={customMode ? CUSTOM_VAL : (inList ? value : (value ? CUSTOM_VAL : ''))}
        onChange={(v) => {
          if (v === CUSTOM_VAL) setCustomMode(true);
          else { setCustomMode(false); onChange(v); }
        }}
        options={opts}
      />
      {customMode && (
        <input
          class="input mono"
          aria-label={`${label} custom tag`}
          placeholder="e.g. qwen2.5-coder:7b"
          value={value}
          onInput={(e) => onChange((e.target as HTMLInputElement).value)}
          style={{ marginTop: '4px', fontSize: '12px' }}
        />
      )}
    </Field>
  );
}

export function ProvidersSettingsPanel(): JSX.Element {
  const [data, setData] = useState<ProviderDiscoveryResponse | null>(null);
  const [form, setForm] = useState({
    provider: 'ollama', baseUrl: 'http://127.0.0.1:11434',
    primaryModel: '', adversarialModel: '', arbiterModel: '', apiKey: '',
  });
  const [pulls, setPulls] = useState<ModelPullJob[]>([]);
  const [pullTag, setPullTag] = useState('');
  const [loading, setLoading] = useState(true);
  const [querying, setQuerying] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadDiscovery = (opts?: { provider?: string; baseUrl?: string }, syncForm = false) => {
    setQuerying(true);
    setError(null);
    runtimeClient.discoverProviders(opts)
      .then((res) => {
        setData(res);
        setPulls(res.pulls ?? []);
        if (syncForm) {
          setForm({
            provider: res.providers.provider || 'ollama',
            baseUrl: res.providers.baseUrl || 'http://127.0.0.1:11434',
            primaryModel: res.providers.primaryModel || '',
            adversarialModel: res.providers.adversarialModel || '',
            arbiterModel: res.providers.arbiterModel || '',
            apiKey: '',
          });
        }
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => { setLoading(false); setQuerying(false); });
  };

  useEffect(() => { loadDiscovery(undefined, true); }, []);

  useEffect(() => {
    if (!pulls.some((p) => p.status === 'pulling')) return;
    const t = window.setInterval(() => {
      runtimeClient.listPulls().then((res) => {
        setPulls(res.pulls ?? []);
        if (!(res.pulls ?? []).some((p) => p.status === 'pulling')) loadDiscovery({ provider: form.provider, baseUrl: form.baseUrl }, false);
      }).catch(() => undefined);
    }, 2000);
    return () => window.clearInterval(t);
  }, [pulls, form.provider, form.baseUrl]);

  const onProviderChange = (nextPrv: string) => {
    const isDefault = Object.values(DEFAULT_URLS).includes(form.baseUrl.replace(/\/+$/, ''));
    const nextUrl = isDefault ? (DEFAULT_URLS[nextPrv] || form.baseUrl) : form.baseUrl;
    setForm({ ...form, provider: nextPrv, baseUrl: nextUrl });
    loadDiscovery({ provider: nextPrv, baseUrl: nextUrl }, false);
  };

  const applyRecommended = () => {
    const roles = data?.discovery.recommendedRoleAssignments;
    if (!roles) return;
    const clean = (s: string) => s.includes('(recommended') ? '' : s;
    setForm((prev) => ({
      ...prev,
      primaryModel: clean(roles.codeDisciplineChair) || prev.primaryModel,
      adversarialModel: clean(roles.adversarialProsecutor) || prev.adversarialModel,
      arbiterModel: clean(roles.chiefArbiter) || prev.arbiterModel,
    }));
    pushToast('Applied VRAM-aware cross-family recommendations. Click Save settings to persist.');
  };

  const save = (e: Event) => {
    e.preventDefault();
    setSaving(true);
    apiClient.saveProviders({
      provider: form.provider, baseUrl: form.baseUrl, primaryModel: form.primaryModel,
      adversarialModel: form.adversarialModel, arbiterModel: form.arbiterModel,
      ...(form.apiKey.trim() ? { apiKey: form.apiKey.trim() } : {}),
    })
      .then(() => { pushToast('Saved model provider settings.'); setForm((p) => ({ ...p, apiKey: '' })); loadDiscovery({ provider: form.provider, baseUrl: form.baseUrl }, false); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setSaving(false));
  };

  const startPull = (tag: string) => {
    const t = tag.trim();
    if (!t) return;
    runtimeClient.pullModel(t, form.baseUrl)
      .then((res) => { setPulls(res.pulls ?? []); setPullTag(''); pushToast(`Started pulling ${t}…`); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  if (loading) return <div class="panel"><Skeleton rows={6} /></div>;
  if (error && !data) return <ErrorPanel message={error} onRetry={() => loadDiscovery(undefined, true)} />;

  const hw = data?.hardware;
  const disc = data?.discovery;
  const models = disc?.models ?? [];
  const roles = disc?.recommendedRoleAssignments;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div class="panel" style={{ display: 'flex', flexWrap: 'wrap', gap: '12px', alignItems: 'center', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
          <span class={`badge tone-${disc?.reachable ? 'pass' : 'block'}`}>
            {disc?.reachable ? `Reachable · ${disc.installedCount} model${disc.installedCount === 1 ? '' : 's'}` : 'Endpoint offline'}
          </span>
          {hw?.gpuName && (
            <span class="badge tone-advisory">
              {hw.gpuName}{hw.vramGb ? ` · ${hw.vramGb.toFixed(1)} GB VRAM` : ''}
            </span>
          )}
          <span class="badge tone-neutral">{hw?.os} · {hw?.cpuCount} cores</span>
          {(disc?.runningModels ?? []).length > 0 && (
            <span class="badge tone-pass">Loaded: {disc!.runningModels.map((r) => `${r.name} (${r.sizeVramGB.toFixed(1)} GB)`).join(', ')}</span>
          )}
        </div>
        <button type="button" class="btn sm" disabled={querying} onClick={() => loadDiscovery({ provider: form.provider, baseUrl: form.baseUrl }, false)}>
          {querying ? 'Querying…' : 'Query models'}
        </button>
      </div>

      {error && <ErrorPanel message={error} />}

      <div class="panel">
        <div class="panel-hdr">
          <h2 class="panel-title">Model provider &amp; debate roles</h2>
          {disc?.crossFamilyAdversarialPair && <span class="badge tone-pass">Cross-family diversity verified</span>}
        </div>
        <form onSubmit={save} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <div class="form-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
            <Field id="prv-type" label="Provider">
              <Select
                id="prv-type"
                value={form.provider}
                onChange={onProviderChange}
                options={[
                  { value: 'ollama', label: 'Host Ollama (native local)' },
                  { value: 'bundled-docker', label: 'Docker Compose Ollama' },
                  { value: 'openai-compatible', label: 'OpenAI-compatible (LM Studio / vLLM / API)' },
                ]}
              />
            </Field>
            <Field id="prv-url" label="Endpoint URL">
              <input id="prv-url" class="input mono" value={form.baseUrl} onInput={(e) => setForm({ ...form, baseUrl: (e.target as HTMLInputElement).value })} />
            </Field>
            {form.provider === 'openai-compatible' && (
              <Field id="prv-key" label={`API key${data?.providers.apiKeySet ? ' (saved — leave blank to keep)' : ''}`}>
                <input id="prv-key" type="password" class="input mono" placeholder={data?.providers.apiKeySet ? '••••••••' : 'Optional bearer token'} value={form.apiKey} onInput={(e) => setForm({ ...form, apiKey: (e.target as HTMLInputElement).value })} />
              </Field>
            )}
          </div>

          <div class="form-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
            <RoleModelField id="prv-m1" label="Primary Reviewer (Chair)" value={form.primaryModel} models={models} onChange={(v) => setForm({ ...form, primaryModel: v })} />
            <RoleModelField id="prv-m2" label="Adversarial Challenger" value={form.adversarialModel} models={models} onChange={(v) => setForm({ ...form, adversarialModel: v })} />
            <RoleModelField id="prv-m3" label="Chief Arbiter" value={form.arbiterModel} models={models} onChange={(v) => setForm({ ...form, arbiterModel: v })} />
          </div>

          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
            <button type="submit" class="btn primary" disabled={saving}>{saving ? 'Saving…' : 'Save settings'}</button>
            <button type="button" class="btn" disabled={!roles} onClick={applyRecommended}>Auto-recommend for my hardware</button>
            <a class="btn ghost" href="/settings/runtime">Configure Docker Runtime →</a>
          </div>
          {!disc?.reachable && disc?.error && <div class="muted" style={{ fontSize: '12px' }}>Discovery error: {disc.error}</div>}
        </form>
      </div>

      <div class="panel">
        <div class="panel-hdr">
          <h2 class="panel-title">Discovered models ({models.length})</h2>
        </div>
        {models.length === 0 ? (
          <p class="muted" style={{ margin: 0 }}>No models discovered yet. Start Ollama or Docker `llm-runtime`, then click Query models.</p>
        ) : (
          <div class="table-wrap" tabIndex={0} role="region" aria-label="Discovered models">
            <table class="data-table">
              <thead><tr><th>Model</th><th>Family</th><th>Params</th><th>Size</th><th>Fit</th><th>Assigned role</th></tr></thead>
              <tbody>
                {models.map((m) => {
                  const activeRoles: string[] = [];
                  if (form.primaryModel === m.name) activeRoles.push('Chair');
                  if (form.adversarialModel === m.name) activeRoles.push('Challenger');
                  if (form.arbiterModel === m.name) activeRoles.push('Arbiter');
                  return (
                    <tr key={m.name}>
                      <td class="mono">{m.name}</td>
                      <td>{m.family}</td>
                      <td class="num">{m.parameterSize || '—'}</td>
                      <td class="num">{m.sizeGB > 0 ? `${m.sizeGB.toFixed(1)} GB` : '—'}</td>
                      <td>{m.isEmbedding ? <span class="badge tone-neutral">Embedding</span> : m.fitsVram === false ? <span class="badge tone-hold">Exceeds VRAM</span> : <span class="badge tone-pass">Fits</span>}</td>
                      <td>{activeRoles.length > 0 ? activeRoles.join(', ') : <span class="muted">—</span>}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}

        {form.provider !== 'openai-compatible' && (
          <div style={{ marginTop: '14px', paddingTop: '12px', borderTop: '1px solid var(--rule)', display: 'flex', flexDirection: 'column', gap: '8px' }}>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
              <input class="input mono" aria-label="Pull Ollama model tag" placeholder="Pull model tag (e.g. deepseek-r1:8b)" value={pullTag} onInput={(e) => setPullTag((e.target as HTMLInputElement).value)} style={{ minWidth: '240px' }} />
              <button type="button" class="btn sm" disabled={!pullTag.trim()} onClick={() => startPull(pullTag)}>Pull model</button>
              {(disc?.pullRecommendations ?? []).slice(0, 3).map((rec) => (
                <button key={rec.model} type="button" class="btn sm ghost" onClick={() => startPull(rec.model)}>Pull {rec.model}</button>
              ))}
            </div>
            {pulls.length > 0 && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', fontSize: '12px' }}>
                {pulls.slice(0, 5).map((p) => (
                  <div key={p.jobId} class="mono muted">
                    <span class={`badge tone-${p.status === 'completed' ? 'pass' : p.status === 'failed' ? 'block' : 'advisory'}`} style={{ marginRight: '6px' }}>{p.status}</span>
                    {p.model} · {p.progressPct}% · {p.detail}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
