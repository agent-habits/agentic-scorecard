import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient, type GovernanceSnapshot } from '../api/client';
import { platformClient } from '../api/platform-client';
import type { CustomPolicyDetailResponse } from '../api/policy-types';
import { PageHeader } from './AppShell';
import { Field, Select, Toggle } from './Controls';
import { pushToast } from './Overlays';
import { ErrorPanel, Skeleton } from './Widgets';

type TabKey = 'config' | 'usage';

export function CustomPolicyDetail({ policyId }: { policyId: string }): JSX.Element {
  const loc = useLocation();
  const [tab, setTab] = useState<TabKey>('config');
  const [data, setData] = useState<CustomPolicyDetailResponse | null>(null);
  const [gov, setGov] = useState<GovernanceSnapshot | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const [title, setTitle] = useState('');
  const [desc, setDesc] = useState('');
  const [disc, setDisc] = useState('engineering-design');
  const [sev, setSev] = useState<'critical' | 'high' | 'medium' | 'low'>('medium');
  const [pattern, setPattern] = useState('');
  const [enabled, setEnabled] = useState(true);

  const load = () => {
    setError(null);
    Promise.all([platformClient.customPolicyDetail(policyId), apiClient.governance().catch(() => null)])
      .then(([det, g]) => {
        setData(det);
        if (g) setGov(g);
        setTitle(det.policy.title);
        setDesc(det.policy.description || '');
        setDisc(det.policy.disciplineId || 'engineering-design');
        setSev(det.policy.severity || 'medium');
        setPattern(det.policy.rulePattern || '');
        setEnabled(Boolean(det.policy.enabled));
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => { load(); }, [policyId]);

  if (error) return (<><PageHeader title="Custom policy" question={policyId} actions={<a class="btn ghost" href="/policy">← Back to policy catalog</a>} /><ErrorPanel message={error} onRetry={load} /></>);
  if (!data) return (<><PageHeader title="Custom policy" question={policyId} actions={<a class="btn ghost" href="/policy">← Back to policy catalog</a>} /><div class="panel"><Skeleton rows={5} /></div></>);

  const save = (e: Event) => {
    e.preventDefault();
    if (!title.trim()) { pushToast('Policy title is required.'); return; }
    setBusy(true);
    apiClient.updateCustomPolicy(policyId, { title: title.trim(), description: desc.trim(), disciplineId: disc.trim(), severity: sev, rulePattern: pattern.trim(), enabled })
      .then(() => { pushToast('Saved custom policy changes.'); load(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const remove = () => {
    setBusy(true);
    apiClient.deleteCustomPolicy(policyId)
      .then(() => { pushToast('Deleted custom policy.'); loc.route('/policy'); })
      .catch((err: unknown) => { pushToast(err instanceof Error ? err.message : String(err)); setBusy(false); });
  };

  const toggleRepo = (repoSlug: string, nextOn: boolean) => {
    if (!gov) return;
    setBusy(true);
    const cur = new Set(gov.repos?.[repoSlug]?.disabledCustomPolicies || []);
    if (nextOn) cur.delete(policyId); else cur.add(policyId);
    apiClient.updateRepoPolicy(repoSlug, { disabledCustomPolicies: Array.from(cur) })
      .then(() => { pushToast(`${nextOn ? 'Enabled' : 'Disabled'} policy for ${repoSlug}.`); load(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const sum = data.summary;
  const scopeLabel = data.policy.scope === 'org' ? 'Org (all repos)' : `${data.policy.scope}: ${data.policy.scopeTarget}`;

  return (
    <>
      <PageHeader
        title={data.policy.title}
        question={`${scopeLabel} · ${data.policy.id}`}
        actions={<a class="btn ghost" href="/policy">← Back to policy catalog</a>}
      />

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(145px, 1fr))', gap: '10px', marginBottom: '14px' }}>
        <div class="panel" style={{ marginBottom: 0, padding: '10px 12px' }}><div class="muted" style={{ fontSize: '11px' }}>Applicable</div><div class="num" style={{ fontSize: '18px', fontWeight: 600 }}>{sum.reposApplicable} / {sum.reposTotal}</div></div>
        <div class="panel" style={{ marginBottom: 0, padding: '10px 12px' }}><div class="muted" style={{ fontSize: '11px' }}>Enabled</div><div class="num" style={{ fontSize: '18px', fontWeight: 600 }}>{sum.reposEnabled}</div></div>
        <div class="panel" style={{ marginBottom: 0, padding: '10px 12px' }}><div class="muted" style={{ fontSize: '11px' }}>Passing checks</div><div class="num" style={{ fontSize: '18px', fontWeight: 600 }}>{sum.reposPassing}</div></div>
        <div class="panel" style={{ marginBottom: 0, padding: '10px 12px' }}><div class="muted" style={{ fontSize: '11px' }}>Violations</div><div class="num" style={{ fontSize: '18px', fontWeight: 600 }}>{sum.reposViolating}</div></div>
      </div>

      <div role="tablist" aria-label="Custom policy sections" style={{ display: 'flex', gap: '4px', borderBottom: '1px solid var(--border)', marginBottom: '14px' }}>
        <button type="button" role="tab" aria-selected={tab === 'config'} class={`btn sm ${tab === 'config' ? 'primary' : 'ghost'}`} style={{ borderBottomLeftRadius: 0, borderBottomRightRadius: 0 }} onClick={() => setTab('config')}>Configuration</button>
        <button type="button" role="tab" aria-selected={tab === 'usage'} class={`btn sm ${tab === 'usage' ? 'primary' : 'ghost'}`} style={{ borderBottomLeftRadius: 0, borderBottomRightRadius: 0 }} onClick={() => setTab('usage')}>Usage &amp; Checks ({sum.reposTotal})</button>
      </div>

      {tab === 'config' && (
        <div class="panel">
          <form onSubmit={save} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 12px', border: '1px solid var(--border)', borderRadius: 'var(--r-sm)' }}>
              <div>
                <strong style={{ fontSize: '13px' }}>Global policy enabled</strong>
                <div class="muted" style={{ fontSize: '12px' }}>Applies to {scopeLabel} unless overridden per repository.</div>
              </div>
              <Toggle id="cp-det-enabled" label={enabled ? 'Enabled' : 'Disabled'} checked={enabled} onChange={setEnabled} />
            </div>
            <Field id="cp-det-title" label="Policy title">
              <input id="cp-det-title" class="input" value={title} onInput={(e) => setTitle((e.target as HTMLInputElement).value)} />
            </Field>
            <Field id="cp-det-desc" label="Description">
              <input id="cp-det-desc" class="input" value={desc} onInput={(e) => setDesc((e.target as HTMLInputElement).value)} />
            </Field>
            <div class="form-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))' }}>
              <Field id="cp-det-disc" label="Discipline ID">
                <input id="cp-det-disc" class="input mono" value={disc} onInput={(e) => setDisc((e.target as HTMLInputElement).value)} />
              </Field>
              <Field id="cp-det-sev" label="Severity">
                <Select id="cp-det-sev" value={sev} onChange={(v) => setSev(v as 'critical' | 'high' | 'medium' | 'low')} options={[
                  { value: 'critical', label: 'Critical' }, { value: 'high', label: 'High' },
                  { value: 'medium', label: 'Medium' }, { value: 'low', label: 'Low' },
                ]} />
              </Field>
              <Field id="cp-det-pat" label="File / glob rule pattern">
                <input id="cp-det-pat" class="input mono" placeholder="e.g. .github/CODEOWNERS" value={pattern} onInput={(e) => setPattern((e.target as HTMLInputElement).value)} />
              </Field>
            </div>
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
              <button type="submit" class="btn primary" disabled={busy}>Save changes</button>
              <button type="button" class="btn ghost" disabled={busy} onClick={remove}>Delete policy</button>
            </div>
          </form>
        </div>
      )}

      {tab === 'usage' && (
        <div class="panel">
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Repository</th><th>Applicability</th><th>Check status</th><th>Matched files</th><th>Repo override</th></tr></thead>
              <tbody>
                {data.usageByRepo.map((r) => (
                  <tr key={r.repo}>
                    <td class="mono">{r.repo}</td>
                    <td><span class={`badge tone-${r.applicable ? 'neutral' : 'hold'}`}>{r.applicable ? 'Applicable' : 'Out of scope'}</span></td>
                    <td><span class={`badge tone-${r.checkStatus === 'pass' ? 'pass' : r.checkStatus === 'violation' ? 'block' : r.checkStatus === 'advisory' ? 'advisory' : 'neutral'}`}>{r.checkStatus.replace('_', ' ')}</span></td>
                    <td class="mono muted" style={{ fontSize: '11.5px' }}>{r.matchedFiles.length > 0 ? r.matchedFiles.join(', ') : '—'}</td>
                    <td>{r.applicable ? <Toggle id={`cp-repo-${r.repo}`} label={r.effectiveEnabled ? 'On' : 'Off'} checked={!r.disabledByRepo} onChange={(v) => toggleRepo(r.repo, v)} /> : <span class="muted">—</span>}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </>
  );
}
