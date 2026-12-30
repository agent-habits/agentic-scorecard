import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient, type EffectivePolicyResponse } from '../api/client';
import { downloadTextFile } from '../lib/findings-helpers';
import { configToFormState, formStateToConfigUpdates, type ConfigFormState } from '../lib/scorecard-helpers';
import { Field, Select } from './Controls';
import { Dialog, pushToast } from './Overlays';
import { DiffView, ErrorPanel, Skeleton } from './Widgets';

export function RepoConfigPanel({ repo }: { repo: string }): JSX.Element {
  const loc = useLocation();
  const [form, setForm] = useState<ConfigFormState | null>(null);
  const [effective, setEffective] = useState<EffectivePolicyResponse | null>(null);
  const [diffText, setDiffText] = useState<string | null>(null);
  const [importOpen, setImportOpen] = useState(false);
  const [importJson, setImportJson] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    setError(null);
    apiClient.repoConfig(repo)
      .then((res) => setForm(configToFormState(res)))
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
    apiClient.governanceEffective(repo).then(setEffective).catch(() => undefined);
  }, [repo]);

  if (error) return <ErrorPanel message={error} />;
  if (!form) return <div class="panel"><Skeleton rows={5} /></div>;

  const previewUpdates = (nextForm: ConfigFormState) => {
    setBusy(true); setSaved(false);
    apiClient.previewRepoConfig(repo, formStateToConfigUpdates(nextForm))
      .then((res) => setDiffText(res.diff || 'No changes compared to current config.'))
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const onSave = () => {
    setBusy(true);
    apiClient.saveRepoConfig(repo, formStateToConfigUpdates(form))
      .then(() => { setSaved(true); pushToast('Saved repository config.'); apiClient.governanceEffective(repo).then(setEffective).catch(() => undefined); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const onExport = () => {
    const payload = {
      schemaVersion: 1,
      repoName: repo,
      ...formStateToConfigUpdates(form),
      exportedFrom: 'agentic-scorecard-console',
    };
    downloadTextFile(`${repo}.agentic-scorecard.config.json`, JSON.stringify(payload, null, 2) + '\n', 'application/json;charset=utf-8');
    pushToast(`Exported ${repo}.agentic-scorecard.config.json`);
  };

  const applyImportedJson = (rawText: string) => {
    try {
      const parsed = JSON.parse(rawText) as Record<string, unknown>;
      const next = configToFormState({
        ...formStateToConfigUpdates(form),
        ...parsed,
      });
      setForm(next);
      setImportOpen(false);
      setImportJson('');
      pushToast('Imported config JSON — review diff before saving.');
      previewUpdates(next);
    } catch (err: unknown) {
      pushToast(`Invalid JSON: ${err instanceof Error ? err.message : String(err)}`);
    }
  };

  const onFilePick = (e: Event) => {
    const file = (e.target as HTMLInputElement).files?.[0];
    if (!file) return;
    file.text().then(setImportJson).catch(() => pushToast('Could not read selected file.'));
  };

  const discSrc = Object.entries(effective?.disciplineSources || {});
  const dp = (effective?.decisionPolicy || {}) as Record<string, unknown>;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      {effective && (
        <div class="panel">
          <div class="panel-hdr">
            <div>
              <h2 class="panel-title">Cascading Org &amp; Group policies</h2>
              <div class="muted" style={{ fontSize: '12px', marginTop: '2px' }}>
                Effective runtime policy for <code class="mono">{repo}</code> (precedence: local repo config → org → groups → repo override).
              </div>
            </div>
            <div style={{ display: 'flex', gap: '8px' }}>
              <a class="btn sm ghost" href="/policy">Org policies</a>
              <a class="btn sm" href={`/repos/${encodeURIComponent(repo)}/policy`}>Repo overrides</a>
            </div>
          </div>
          <div class="sec-ink" style={{ fontSize: '13px', display: 'flex', flexWrap: 'wrap', gap: '12px' }}>
            <span>Org: <strong>{effective.orgName}</strong></span>
            <span>Groups: <strong>{effective.groups.length > 0 ? effective.groups.join(', ') : 'none'}</strong></span>
            <span>Base branch: <code class="mono">{effective.defaultBaseBranch || 'main'}</code></span>
            <span>Ref score: <strong class="num">{effective.minimumPassScore.toFixed(2)}</strong></span>
            <span>Strictness: <code class="mono">{effective.strictness}</code></span>
            <span>Decision policy: <span class="badge tone-neutral">{dp.enabled ? String(dp.mode) : 'Observe-only'}</span></span>
          </div>
          {discSrc.length > 0 && (
            <div style={{ marginTop: '8px', display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
              {discSrc.slice(0, 10).map(([did, src]) => (
                <span key={did} class="badge tone-advisory mono" style={{ fontSize: '11px' }}>
                  disabled: {did} ({src})
                </span>
              ))}
            </div>
          )}
        </div>
      )}

      <div class="panel">
        <div class="panel-hdr">
          <h2 class="panel-title">Configuration workbench</h2>
          <div style={{ display: 'flex', gap: '8px' }}>
            <button type="button" class="btn sm" onClick={onExport} title="Download repository configuration as JSON">Export JSON</button>
            <button type="button" class="btn sm ghost" onClick={() => setImportOpen(true)} title="Import a JSON config file or paste JSON to preview changes">Import JSON</button>
          </div>
        </div>
        <div class="form-grid" style={{ marginBottom: '12px' }}>
          <Field id="cfg-profile" label="Default profile">
            <Select id="cfg-profile" value={form.profile} onChange={(v) => setForm({ ...form, profile: v })} options={[
              { value: 'lite', label: 'lite' }, { value: 'standard', label: 'standard' },
              { value: 'comprehensive', label: 'comprehensive' }, { value: 'full-catalog', label: 'full-catalog' },
            ]} />
          </Field>
          <Field id="cfg-strict" label="Scoring strictness">
            <Select id="cfg-strict" value={form.scoringStrictness} onChange={(v) => setForm({ ...form, scoringStrictness: v })} options={[
              { value: 'enterprise-strict', label: 'enterprise-strict' }, { value: 'balanced', label: 'balanced' }, { value: 'lenient', label: 'lenient' },
            ]} />
          </Field>
          <Field id="cfg-horizon" label="Planning horizon">
            <Select id="cfg-horizon" value={form.planningHorizon} onChange={(v) => setForm({ ...form, planningHorizon: v })} options={[
              { value: 'conservative', label: 'conservative' }, { value: 'next-step', label: 'next-step' },
              { value: 'quarterly', label: 'quarterly' }, { value: 'aaa-north-star', label: 'aaa-north-star' },
            ]} />
          </Field>
          <Field id="cfg-min" label="Reference pass score">
            <input id="cfg-min" class="input num" type="number" step="0.1" min="1" max="10" value={form.minimumPassScore} onInput={(e) => setForm({ ...form, minimumPassScore: Number((e.target as HTMLInputElement).value) })} />
          </Field>
          <Field id="cfg-lines" label="Max file lines">
            <input id="cfg-lines" class="input num" type="number" step="10" min="50" max="2000" value={form.maxFileLines} onInput={(e) => setForm({ ...form, maxFileLines: Number((e.target as HTMLInputElement).value) })} />
          </Field>
        </div>
        <div class="grid-2" style={{ marginBottom: '12px' }}>
          <Field id="cfg-excludes" label="Exclude paths (one glob per line)">
            <textarea id="cfg-excludes" class="textarea" value={form.excludePathsText} onInput={(e) => setForm({ ...form, excludePathsText: (e.target as HTMLTextAreaElement).value })} />
          </Field>
          <Field id="cfg-disabled" label="Disabled disciplines (one ID per line)">
            <textarea id="cfg-disabled" class="textarea" value={form.disabledDisciplinesText} onInput={(e) => setForm({ ...form, disabledDisciplinesText: (e.target as HTMLTextAreaElement).value })} />
          </Field>
        </div>
        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginBottom: '12px' }}>
          <button type="button" class="btn" disabled={busy} onClick={() => previewUpdates(form)}>Preview diff</button>
          <button type="button" class="btn primary" disabled={busy} onClick={onSave}>Save changes</button>
          {saved && (
            <button type="button" class="btn" onClick={() => apiClient.startScan({ repo, profile: form.profile, mode: 'static', asyncRun: true }).then(() => { pushToast('Started rescan.'); loc.route('/scans'); })}>
              Scan now
            </button>
          )}
        </div>
        {diffText && <DiffView diff={diffText} />}
      </div>

      <Dialog open={importOpen} title={`Import config JSON — ${repo}`} onClose={() => setImportOpen(false)}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <input type="file" accept=".json,application/json" onChange={onFilePick} />
          <textarea class="textarea mono" style={{ minHeight: '160px' }} placeholder='{"profile": "comprehensive", "minimumPassScore": 6.5, ...}' value={importJson} onInput={(e) => setImportJson((e.target as HTMLTextAreaElement).value)} />
          <div style={{ display: 'flex', gap: '8px' }}>
            <button type="button" class="btn primary" disabled={!importJson.trim()} onClick={() => applyImportedJson(importJson)}>Load &amp; preview diff</button>
            <button type="button" class="btn ghost" onClick={() => setImportOpen(false)}>Cancel</button>
          </div>
        </div>
      </Dialog>
    </div>
  );
}
