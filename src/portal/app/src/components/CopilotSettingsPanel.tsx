import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { assistantClient, type CopilotConfig } from '../api/assistant-client';
import { runtimeClient, type DiscoveredModel } from '../api/runtime-client';
import { Field, Select, Toggle } from './Controls';
import { pushToast } from './Overlays';
import { Skeleton } from './Widgets';

const ALL_ACTIONS = ['start_scan', 'run_gate', 'scan_branch', 'triage_finding', 'update_org_policy'];
const SCOPE_OPTIONS = [
  { key: 'agentHabits', label: 'Agent Habits' },
  { key: 'appDocs', label: 'App Docs' },
  { key: 'portfolio', label: 'Portfolio' },
  { key: 'activeRepo', label: 'Active Repo' },
  { key: 'topFindings', label: 'Top Findings' },
  { key: 'governance', label: 'Policies & Ops' },
];
const CUSTOM_VAL = '__custom__';

export function CopilotSettingsPanel({ onSaved }: { onSaved?: (cfg: CopilotConfig) => void }): JSX.Element {
  const [cfg, setCfg] = useState<CopilotConfig | null>(null);
  const [models, setModels] = useState<DiscoveredModel[]>([]);
  const [sysModel, setSysModel] = useState('');
  const [customModel, setCustomModel] = useState(false);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    assistantClient.getConfig().then((r) => setCfg(r.config)).catch(() => undefined);
    runtimeClient.discoverProviders().then((d) => {
      setModels((d.discovery.models ?? []).filter((m) => !m.isEmbedding));
      setSysModel(d.providers.primaryModel || '');
    }).catch(() => undefined);
  }, []);

  if (!cfg) return <div class="panel"><Skeleton rows={4} /></div>;

  const modelOpts = [
    { value: '', label: `Inherit system default${sysModel ? ` (${sysModel})` : ''}` },
    ...models.map((m) => ({
      value: m.name,
      label: `${m.name}${m.sizeGB > 0 ? ` (${m.sizeGB.toFixed(1)} GB · ${m.fitsVram === false ? 'exceeds VRAM' : 'fits VRAM'})` : ''}`,
    })),
    { value: CUSTOM_VAL, label: 'Custom model tag…' },
  ];
  const inList = !cfg.model || models.some((m) => m.name === cfg.model);

  const toggleAction = (act: string, checked: boolean) => {
    const next = checked
      ? Array.from(new Set([...(cfg.allowedActions ?? []), act]))
      : (cfg.allowedActions ?? []).filter((x) => x !== act);
    setCfg({ ...cfg, allowedActions: next });
  };

  const toggleScope = (key: string, checked: boolean) => {
    setCfg({ ...cfg, defaultScopes: { ...(cfg.defaultScopes ?? {}), [key]: checked } });
  };

  const save = (e: Event) => {
    e.preventDefault();
    setSaving(true);
    assistantClient.saveConfig(cfg)
      .then((res) => {
        setCfg(res.config);
        onSaved?.(res.config);
        pushToast('Saved Copilot configuration.');
      })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setSaving(false));
  };

  return (
    <form class="panel" onSubmit={save} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
      <div class="panel-hdr" style={{ marginBottom: 0 }}>
        <h2 class="panel-title">Copilot settings &amp; model selection</h2>
        <span class="badge tone-neutral">Dedicated override</span>
      </div>

      <div class="form-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))' }}>
        <Field id="cp-model" label="Copilot model">
          <Select
            id="cp-model"
            value={customModel || !inList ? CUSTOM_VAL : cfg.model}
            onChange={(v) => {
              if (v === CUSTOM_VAL) setCustomModel(true);
              else { setCustomModel(false); setCfg({ ...cfg, model: v }); }
            }}
            options={modelOpts}
          />
          {(customModel || !inList) && (
            <input
              class="input mono"
              aria-label="Custom Copilot model tag"
              placeholder="e.g. llama3.2:latest"
              value={cfg.model}
              onInput={(e) => setCfg({ ...cfg, model: (e.target as HTMLInputElement).value })}
              style={{ marginTop: '4px', fontSize: '12px' }}
            />
          )}
        </Field>
        <Field id="cp-url" label="Endpoint override (blank = inherit)">
          <input id="cp-url" class="input mono" placeholder="http://127.0.0.1:11434" value={cfg.baseUrl} onInput={(e) => setCfg({ ...cfg, baseUrl: (e.target as HTMLInputElement).value })} />
        </Field>
        <Field id="cp-temp" label={`Temperature (${cfg.temperature.toFixed(1)})`}>
          <input id="cp-temp" type="number" step="0.1" min="0" max="1.5" class="input mono" value={cfg.temperature} onInput={(e) => setCfg({ ...cfg, temperature: Number((e.target as HTMLInputElement).value) || 0 })} />
        </Field>
        <Field id="cp-ctx" label="Max context tokens">
          <Select id="cp-ctx" value={String(cfg.maxContextTokens)} onChange={(v) => setCfg({ ...cfg, maxContextTokens: Number(v) })} options={[
            { value: '4096', label: '4,096 tokens' }, { value: '8192', label: '8,192 tokens' },
            { value: '16384', label: '16,384 tokens' }, { value: '32768', label: '32,768 tokens' },
          ]} />
        </Field>
        <Field id="cp-turns" label="History turns sent">
          <Select id="cp-turns" value={String(cfg.maxHistoryTurns)} onChange={(v) => setCfg({ ...cfg, maxHistoryTurns: Number(v) })} options={[
            { value: '6', label: '6 turns' }, { value: '12', label: '12 turns' },
            { value: '20', label: '20 turns' }, { value: '30', label: '30 turns' },
          ]} />
        </Field>
        <Field id="cp-timeout" label="Request timeout">
          <Select id="cp-timeout" value={String(cfg.requestTimeoutSec ?? 180)} onChange={(v) => setCfg({ ...cfg, requestTimeoutSec: Number(v) })} options={[
            { value: '60', label: '60s (fast)' }, { value: '120', label: '120s' },
            { value: '180', label: '180s (Default)' }, { value: '300', label: '300s (heavy)' },
            { value: '600', label: '600s (max)' },
          ]} />
        </Field>
      </div>

      <div>
        <div style={{ fontSize: '12px', fontWeight: 500, marginBottom: '6px', color: 'var(--ink-2)' }}>Default context slices for new sessions</div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px 14px' }}>
          {SCOPE_OPTIONS.map((s) => (
            <label key={s.key} style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', fontSize: '12.5px', cursor: 'pointer' }}>
              <input type="checkbox" checked={Boolean(cfg.defaultScopes?.[s.key])} onChange={(e) => toggleScope(s.key, (e.target as HTMLInputElement).checked)} />
              <span>{s.label}</span>
            </label>
          ))}
        </div>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
        <Toggle id="cp-allow-act" label="Allow Copilot to propose actions & context-access requests (always requires your approval)" checked={cfg.allowActions} onChange={(v) => setCfg({ ...cfg, allowActions: v })} />
        {cfg.allowActions && (
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px 14px', paddingLeft: '22px' }}>
            {ALL_ACTIONS.map((act) => (
              <label key={act} style={{ display: 'inline-flex', alignItems: 'center', gap: '5px', fontSize: '12px', cursor: 'pointer' }}>
                <input type="checkbox" checked={(cfg.allowedActions ?? []).includes(act)} onChange={(e) => toggleAction(act, (e.target as HTMLInputElement).checked)} />
                <span class="mono">{act}</span>
              </label>
            ))}
          </div>
        )}
      </div>

      <Field id="cp-sys" label="Custom system instructions">
        <textarea id="cp-sys" class="textarea" rows={2} placeholder="e.g. Always answer in bullet points and prioritize security quick wins." value={cfg.systemInstructions} onInput={(e) => setCfg({ ...cfg, systemInstructions: (e.target as HTMLTextAreaElement).value })} />
      </Field>

      <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
        <button type="submit" class="btn primary" disabled={saving}>{saving ? 'Saving…' : 'Save Copilot settings'}</button>
        <a class="btn ghost" href="/settings/providers">Manage system providers →</a>
      </div>
    </form>
  );
}
