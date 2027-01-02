import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { assistantClient } from '../api/assistant-client';
import { apiClient, type EffectivePolicyResponse } from '../api/client';
import { platformClient } from '../api/platform-client';
import type { ConfigExplainResponse, ConfigExportYamlResponse } from '../api/policy-types';
import { downloadTextFile } from '../lib/findings-helpers';
import { configToFormState, formStateToConfigUpdates, type ConfigFormState } from '../lib/scorecard-helpers';
import { Field, Select } from './Controls';
import { Dialog, pushToast } from './Overlays';
import { DiffView, ErrorPanel, Skeleton } from './Widgets';

function parseCompactYamlOrJson(raw: string): Record<string, unknown> {
  const trimmed = raw.trim();
  if (trimmed.startsWith('{')) return JSON.parse(trimmed) as Record<string, unknown>;
  const out: Record<string, unknown> = {};
  let section = '';
  for (const rawLine of trimmed.split(/\r?\n/)) {
    const clean = rawLine.replace(/\s+#.*$/, '').replace(/^#.*$/, '');
    if (!clean.trim()) continue;
    const indent = rawLine.length - rawLine.trimStart().length;
    const m = /^([A-Za-z0-9_.-]+):\s*(.*)$/.exec(clean.trim());
    if (m) {
      const [, k, v] = m;
      if (!v) { section = k; continue; }
      const val = /^\d+(\.\d+)?$/.test(v) ? Number(v) : (v === 'true' ? true : v === 'false' ? false : v.replace(/^["']|["']$/g, ''));
      if (indent >= 2 && section === 'sizing') {
        if (k === 'idealLines') out.maxFileLines = Number(val);
        if (k === 'hardCeiling') out.hardCeilingLines = Number(val);
      } else {
        section = '';
        if (k === 'depth') out.profile = val;
        else if (k === 'referenceScore') out.minimumPassScore = val;
        else if (k === 'strictness') out.scoringStrictness = val;
        else out[k] = val;
      }
    } else if (section === 'exclude' || section === 'ignore') {
      const item = clean.trim().replace(/^-\s*/, '').trim();
      if (item) out.excludePaths = [...((out.excludePaths as string[]) || []), item];
    }
  }
  return out;
}

export function RepoConfigPanel({ repo }: { repo: string }): JSX.Element {
  const loc = useLocation();
  const [form, setForm] = useState<ConfigFormState | null>(null);
  const [effective, setEffective] = useState<EffectivePolicyResponse | null>(null);
  const [explain, setExplain] = useState<ConfigExplainResponse | null>(null);
  const [yamlExport, setYamlExport] = useState<ConfigExportYamlResponse | null>(null);
  const [diffText, setDiffText] = useState<string | null>(null);
  const [importOpen, setImportOpen] = useState(false);
  const [importText, setImportText] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);
  const [busy, setBusy] = useState(false);

  const loadMeta = () => {
    apiClient.governanceEffective(repo).then(setEffective).catch(() => undefined);
    platformClient.repoConfigExplain(repo).then(setExplain).catch(() => undefined);
  };

  useEffect(() => {
    setError(null);
    apiClient.repoConfig(repo)
      .then((res) => setForm(configToFormState(res)))
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
    loadMeta();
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
      .then(() => { setSaved(true); pushToast('Saved repository config.'); loadMeta(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const onExportYaml = () => {
    platformClient.repoConfigExportYaml(repo)
      .then((res) => setYamlExport(res))
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const onExportJson = () => {
    const payload = { schemaVersion: 1, repoName: repo, ...formStateToConfigUpdates(form), exportedFrom: 'agentic-scorecard-console' };
    downloadTextFile(`${repo}.agentic-scorecard.config.json`, JSON.stringify(payload, null, 2) + '\n', 'application/json;charset=utf-8');
    pushToast(`Exported ${repo}.agentic-scorecard.config.json`);
  };

  const applyImport = () => {
    try {
      const parsed = parseCompactYamlOrJson(importText);
      const next = configToFormState({ ...formStateToConfigUpdates(form), ...parsed });
      setForm(next); setImportOpen(false); setImportText('');
      pushToast('Imported config — review diff before saving.');
      previewUpdates(next);
    } catch (err: unknown) {
      pushToast(`Invalid YAML/JSON: ${err instanceof Error ? err.message : String(err)}`);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      {effective && (
        <div class="panel">
          <div class="panel-hdr">
            <div>
              <h2 class="panel-title">Cascading Org &amp; Group policies</h2>
              <div class="muted" style={{ fontSize: '12px', marginTop: '2px' }}>
                Effective runtime policy for <code class="mono">{repo}</code> (Defaults → Preset → Org → Group → Repo file → App override).
              </div>
            </div>
            <div style={{ display: 'flex', gap: '8px' }}>
              <a class="btn sm ghost" href="/policy">Org cockpit</a>
              <a class="btn sm" href={`/repos/${encodeURIComponent(repo)}/policy`}>Repo overrides</a>
            </div>
          </div>
          <div class="sec-ink" style={{ fontSize: '13px', display: 'flex', flexWrap: 'wrap', gap: '12px' }}>
            <span>Org: <strong>{effective.orgName}</strong></span>
            <span>Groups: <strong>{effective.groups.length > 0 ? effective.groups.join(', ') : 'none'}</strong></span>
            <span>Base branch: <code class="mono">{effective.defaultBaseBranch || 'main'}</code></span>
            <span>Ref score: <strong class="num">{effective.minimumPassScore.toFixed(2)}</strong></span>
            <span>Strictness: <code class="mono">{effective.strictness}</code></span>
          </div>
        </div>
      )}

      <div class="panel">
        <div class="panel-hdr" style={{ flexWrap: 'wrap', gap: '8px' }}>
          <div>
            <h2 class="panel-title">Configuration workbench</h2>
            <div class="muted" style={{ fontSize: '12px' }}>Prefer compact commented <code>scorecard.yaml</code> for new repos; JSON remains supported indefinitely.</div>
          </div>
          <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
            <button type="button" class="btn sm" onClick={() => { assistantClient.createSession({ title: `Tune config: ${repo}`, activeRepo: repo, scopes: { agentHabits: true, appDocs: true, portfolio: true, activeRepo: true, topFindings: false, governance: true } }).then(() => loc.route(`/repos/${encodeURIComponent(repo)}/copilot`)).catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err))); }}>Tune with AI Copilot</button>
            <button type="button" class="btn sm primary" onClick={onExportYaml}>Export scorecard.yaml</button>
            <button type="button" class="btn sm" onClick={onExportJson}>Export JSON</button>
            <button type="button" class="btn sm ghost" onClick={() => setImportOpen(true)}>Import YAML / JSON</button>
          </div>
        </div>

        <div class="form-grid" style={{ marginBottom: '12px' }}>
          <Field id="cfg-profile" label="Evaluation depth">
            <Select id="cfg-profile" value={form.profile} onChange={(v) => setForm({ ...form, profile: v })} options={[
              { value: 'lite', label: 'lite (fast static)' }, { value: 'standard', label: 'standard (balanced)' },
              { value: 'comprehensive', label: 'comprehensive (deep)' }, { value: 'full-catalog', label: 'full-catalog (all 21)' },
            ]} />
            <div class="muted" style={{ fontSize: '11px' }}>Controls how deeply domains are checked.</div>
          </Field>
          <Field id="cfg-strict" label="Scoring calibration">
            <Select id="cfg-strict" value={form.scoringStrictness} onChange={(v) => setForm({ ...form, scoringStrictness: v })} options={[
              { value: 'enterprise-strict', label: 'enterprise-strict' }, { value: 'balanced', label: 'balanced' }, { value: 'lenient', label: 'lenient' },
            ]} />
            <div class="muted" style={{ fontSize: '11px' }}>Maps raw evidence into strict or lenient 1–10 scores.</div>
          </Field>
          <Field id="cfg-horizon" label="Planning horizon">
            <Select id="cfg-horizon" value={form.planningHorizon} onChange={(v) => setForm({ ...form, planningHorizon: v })} options={[
              { value: 'conservative', label: 'conservative' }, { value: 'next-step', label: 'next-step' },
              { value: 'quarterly', label: 'quarterly' }, { value: 'aaa-north-star', label: 'aaa-north-star' },
            ]} />
            <div class="muted" style={{ fontSize: '11px' }}>Sets target ambition for next-step guidance.</div>
          </Field>
          <Field id="cfg-min" label="Target reference score">
            <input id="cfg-min" class="input num" type="number" step="0.1" min="1" max="10" value={form.minimumPassScore} onInput={(e) => setForm({ ...form, minimumPassScore: Number((e.target as HTMLInputElement).value) })} />
            <div class="muted" style={{ fontSize: '11px' }}>Baseline posture mark (1.0–10.0).</div>
          </Field>
          <Field id="cfg-lines" label="Ideal max file lines">
            <input id="cfg-lines" class="input num" type="number" step="10" min="50" max="2000" value={form.maxFileLines} onInput={(e) => setForm({ ...form, maxFileLines: Number((e.target as HTMLInputElement).value) })} />
            <div class="muted" style={{ fontSize: '11px' }}>Soft cohesion guideline per hand-authored file.</div>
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
          {saved && <button type="button" class="btn" onClick={() => apiClient.startScan({ repo, profile: form.profile, mode: 'static', asyncRun: true }).then(() => { pushToast('Started rescan.'); loc.route('/scans'); })}>Scan now</button>}
        </div>
        {diffText && <DiffView diff={diffText} />}
      </div>

      {yamlExport && (
        <div class="panel">
          <div class="panel-hdr">
            <h2 class="panel-title">Commented <code>scorecard.yaml</code> ({yamlExport.lineCount} lines)</h2>
            <div style={{ display: 'flex', gap: '8px' }}>
              <button type="button" class="btn sm primary" onClick={() => { downloadTextFile('scorecard.yaml', yamlExport.yamlContent, 'text/yaml;charset=utf-8'); pushToast('Downloaded scorecard.yaml'); }}>Download YAML</button>
              <button type="button" class="btn sm ghost" onClick={() => setYamlExport(null)}>Close</button>
            </div>
          </div>
          <pre class="diff-view" style={{ marginBottom: '10px' }}>{yamlExport.yamlContent}</pre>
          {yamlExport.diffLines.length > 0 && <DiffView diff={yamlExport.diffLines.join('\n')} />}
        </div>
      )}

      {explain && (
        <details class="panel" style={{ padding: '12px 14px' }}>
          <summary style={{ cursor: 'pointer', fontWeight: 600, fontSize: '13.5px' }}>Config provenance explainer ({explain.knobs.length} settings · {explain.configPath || 'no repo file'})</summary>
          <div class="table-wrap" style={{ marginTop: '10px' }}>
            <table class="data-table">
              <thead><tr><th>Setting</th><th>Value</th><th>Source layer</th><th>Why it exists</th></tr></thead>
              <tbody>
                {explain.knobs.map((k) => (
                  <tr key={k.key}>
                    <td><strong>{k.label}</strong></td>
                    <td class="mono" style={{ fontSize: '12px' }}>{JSON.stringify(k.value)}</td>
                    <td><span class={`badge tone-${k.overridden ? 'advisory' : 'neutral'}`}>{k.source}</span></td>
                    <td class="muted" style={{ fontSize: '12px' }}>{k.rationale}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      )}

      <Dialog open={importOpen} title={`Import scorecard.yaml / JSON — ${repo}`} onClose={() => setImportOpen(false)}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <input type="file" accept=".yaml,.yml,.json,application/json,text/yaml" onChange={(e) => { const f = (e.target as HTMLInputElement).files?.[0]; if (f) f.text().then(setImportText).catch(() => pushToast('Could not read file.')); }} />
          <textarea class="textarea mono" style={{ minHeight: '150px' }} placeholder={'preset: team-production\ndepth: standard\nenforcement: observe-only'} value={importText} onInput={(e) => setImportText((e.target as HTMLTextAreaElement).value)} />
          <div style={{ display: 'flex', gap: '8px' }}>
            <button type="button" class="btn primary" disabled={!importText.trim()} onClick={applyImport}>Load &amp; preview diff</button>
            <button type="button" class="btn ghost" onClick={() => setImportOpen(false)}>Cancel</button>
          </div>
        </div>
      </Dialog>
    </div>
  );
}
