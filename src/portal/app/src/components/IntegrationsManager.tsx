import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { platformClient, type ConfigurableIntegration, type SiemEventRecord } from '../api/platform-client';
import { Field, Select, Toggle } from './Controls';
import { pushToast } from './Overlays';
import { ErrorPanel, Skeleton } from './Widgets';

export function IntegrationsManager(): JSX.Element {
  const [items, setItems] = useState<ConfigurableIntegration[] | null>(null);
  const [siemEvents, setSiemEvents] = useState<SiemEventRecord[]>([]);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [draft, setDraft] = useState<Record<string, unknown>>({});
  const [busyId, setBusyId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    setError(null);
    platformClient.integrations()
      .then((res) => {
        setItems(res.integrations ?? []);
        setSiemEvents(res.recentSiemEvents ?? []);
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => { load(); }, []);

  const openEditor = (it: ConfigurableIntegration) => {
    if (editingId === it.id) { setEditingId(null); return; }
    setEditingId(it.id);
    setDraft({ ...(it.config || {}) });
  };

  const saveItem = (id: string) => {
    setBusyId(id);
    platformClient.saveIntegration(id, draft)
      .then(() => { pushToast(`Saved ${id} integration configuration.`); setEditingId(null); load(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusyId(null));
  };

  const testItem = (id: string) => {
    setBusyId(id);
    platformClient.testIntegration(id)
      .then((res) => { pushToast(res.message); load(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusyId(null));
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div class="panel">
        <div class="panel-hdr">
          <div>
            <h2 class="panel-title">Integrations &amp; operational feeds</h2>
            <div class="muted" style={{ fontSize: '12px', marginTop: '2px' }}>
              Configure real local-runtime integrations including SIEM audit forwarding, MCP Server, Ollama judges, and operational feeds.
            </div>
          </div>
          <button type="button" class="btn sm ghost" onClick={load}>Refresh</button>
        </div>

        {error && <ErrorPanel message={error} onRetry={load} />}
        {!items ? <Skeleton rows={4} /> : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {items.map((it) => {
              const isOpen = editingId === it.id;
              return (
                <div key={it.id} style={{ border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', padding: '10px 12px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '12px', flexWrap: 'wrap' }}>
                    <div style={{ flex: '1 1 320px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                        <strong style={{ fontSize: '13px' }}>{it.name}</strong>
                        <span class={`badge tone-${it.status === 'ACTIVE' ? 'pass' : (it.status === 'CONFIGURABLE' ? 'advisory' : 'neutral')}`}>{it.status}</span>
                        <span class="muted mono" style={{ fontSize: '11px' }}>{it.category}</span>
                      </div>
                      <div class="sec-ink" style={{ fontSize: '12px', marginTop: '3px' }}>{it.detail}</div>
                      {it.lastTestResult && (
                        <div class="muted" style={{ fontSize: '11px', marginTop: '2px' }}>
                          Last test ({it.lastTestResult.ok ? 'OK' : 'WARN'}): {it.lastTestResult.message}
                        </div>
                      )}
                    </div>
                    {it.configurable && (
                      <div style={{ display: 'flex', gap: '6px' }}>
                        <button type="button" class="btn sm" disabled={busyId === it.id} onClick={() => testItem(it.id)}>Test</button>
                        <button type="button" class="btn sm ghost" onClick={() => openEditor(it)}>{isOpen ? 'Close' : 'Configure'}</button>
                      </div>
                    )}
                  </div>

                  {isOpen && (
                    <div style={{ marginTop: '12px', paddingTop: '12px', borderTop: '1px solid var(--rule)', display: 'flex', flexDirection: 'column', gap: '10px' }}>
                      <div class="form-grid">
                        {it.fields.map((f) => {
                          const val = draft[f.key];
                          if (f.type === 'boolean') {
                            return (
                              <div key={f.key} style={{ display: 'flex', alignItems: 'center', paddingTop: '16px' }}>
                                <Toggle id={`int-${it.id}-${f.key}`} label={f.label} checked={Boolean(val)} onChange={(on) => setDraft((prev) => ({ ...prev, [f.key]: on }))} />
                              </div>
                            );
                          }
                          if (f.type === 'select') {
                            return (
                              <Field key={f.key} id={`int-${it.id}-${f.key}`} label={f.label}>
                                <Select id={`int-${it.id}-${f.key}`} value={String(val ?? f.options?.[0] ?? '')} onChange={(v) => setDraft((prev) => ({ ...prev, [f.key]: v }))} options={(f.options ?? []).map((o) => ({ value: o, label: o }))} />
                              </Field>
                            );
                          }
                          return (
                            <Field key={f.key} id={`int-${it.id}-${f.key}`} label={f.key === 'authHeader' && Boolean(it.config.secretConfigured) ? `${f.label} (saved — leave blank to keep)` : f.label}>
                              <input
                                id={`int-${it.id}-${f.key}`}
                                type={f.type === 'password' ? 'password' : (f.type === 'number' ? 'number' : 'text')}
                                class="input mono"
                                placeholder={f.placeholder || ''}
                                value={val == null ? '' : String(val)}
                                onInput={(e) => {
                                  const raw = (e.target as HTMLInputElement).value;
                                  setDraft((prev) => ({ ...prev, [f.key]: f.type === 'number' ? Number(raw) : raw }));
                                }}
                              />
                            </Field>
                          );
                        })}
                      </div>
                      <div style={{ display: 'flex', gap: '8px' }}>
                        <button type="button" class="btn sm primary" disabled={busyId === it.id} onClick={() => saveItem(it.id)}>Save configuration</button>
                        <button type="button" class="btn sm ghost" onClick={() => setEditingId(null)}>Cancel</button>
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>

      {siemEvents.length > 0 && (
        <div class="panel">
          <h2 class="panel-title" style={{ marginBottom: '8px' }}>Recent SIEM audit events ({siemEvents.length})</h2>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Time</th><th>Event</th><th>Severity</th><th>Driver / Format</th><th>Repo</th></tr></thead>
              <tbody>
                {siemEvents.slice(0, 8).map((ev, i) => (
                  <tr key={`${ev.timestamp}-${i}`}>
                    <td class="mono muted" style={{ fontSize: '11px', whiteSpace: 'nowrap' }}>{ev.timestamp}</td>
                    <td class="mono" style={{ fontSize: '12px' }}>{ev.eventType}</td>
                    <td><span class="badge tone-neutral">{ev.severity}</span></td>
                    <td class="mono muted" style={{ fontSize: '11px' }}>{ev.driver} · {ev.format.toUpperCase()}</td>
                    <td class="muted" style={{ fontSize: '12px' }}>{ev.repo || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
