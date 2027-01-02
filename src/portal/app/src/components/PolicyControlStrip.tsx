import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { assistantClient } from '../api/assistant-client';
import { apiClient, type EffectivePolicyResponse, type GovernanceSnapshot } from '../api/client';
import { platformClient } from '../api/platform-client';
import type { GovernancePresetItem, PolicySimulateResponse } from '../api/policy-types';
import { Field, Select } from './Controls';
import { pushToast } from './Overlays';

const CASCADE_LAYERS = [
  { key: 'default', label: 'Defaults' },
  { key: 'preset', label: 'Preset' },
  { key: 'org', label: 'Org' },
  { key: 'group', label: 'Group' },
  { key: 'repo-file', label: 'Repo file' },
  { key: 'app-override', label: 'App override' },
] as const;

export function PolicyControlStrip({
  gov,
  scopeKind,
  scopeTarget,
  effective,
  onMutated,
}: {
  gov: GovernanceSnapshot;
  scopeKind: 'org' | 'group' | 'repo';
  scopeTarget: string;
  effective: EffectivePolicyResponse | null;
  onMutated: () => void;
}): JSX.Element {
  const loc = useLocation();
  const [presets, setPresets] = useState<GovernancePresetItem[]>([]);
  const [copilotOnline, setCopilotOnline] = useState(false);
  const [preset, setPreset] = useState<string>('');
  const [enforcement, setEnforcement] = useState<'observe-only' | 'advisory' | 'enforced'>('observe-only');
  const [depth, setDepth] = useState<string>('comprehensive');
  const [refScore, setRefScore] = useState<number>(6.5);
  const [strictness, setStrictness] = useState<string>('enterprise-strict');
  const [sim, setSim] = useState<PolicySimulateResponse | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    platformClient.policyPresets().then((res) => setPresets(res.presets ?? [])).catch(() => undefined);
    assistantClient.status().then((st) => setCopilotOnline(Boolean(st.available))).catch(() => setCopilotOnline(false));
  }, []);

  useEffect(() => {
    setSim(null);
    if (scopeKind === 'repo' && scopeTarget) {
      const ov = gov.repos?.[scopeTarget];
      setPreset(ov?.preset || gov.org.preset || '');
      setRefScore(Number(ov?.minimumPassScore ?? effective?.minimumPassScore ?? gov.org.minimumPassScore ?? 6.5));
      setStrictness(String(ov?.strictness || effective?.strictness || gov.org.strictness || 'enterprise-strict'));
      const dp = (effective?.decisionPolicy || gov.org.decisionPolicy || {}) as Record<string, unknown>;
      const m = String(dp.mode || 'observe-only');
      setEnforcement(m === 'enforced' || m === 'advisory' ? m : 'observe-only');
    } else {
      setPreset(gov.org.preset || '');
      setRefScore(Number(gov.org.minimumPassScore ?? 6.5));
      setStrictness(String(gov.org.strictness || 'enterprise-strict'));
      const dp = (gov.org.decisionPolicy || {}) as Record<string, unknown>;
      const m = String(dp.mode || 'observe-only');
      setEnforcement(m === 'enforced' || m === 'advisory' ? m : 'observe-only');
    }
  }, [gov, scopeKind, scopeTarget, effective]);

  const onSelectPreset = (nextId: string) => {
    setPreset(nextId);
    const p = presets.find((x) => x.id === nextId);
    if (p) {
      setEnforcement(p.enforcement);
      setDepth(p.profile);
      setRefScore(p.minimumPassScore);
      setStrictness(p.scoringStrictness);
    }
  };

  const repoOv = scopeKind === 'repo' ? gov.repos?.[scopeTarget] : undefined;
  const hasOverride = scopeKind === 'repo'
    ? Boolean(repoOv && (repoOv.minimumPassScore != null || repoOv.strictness || repoOv.preset))
    : Boolean(gov.org.preset || gov.org.minimumPassScore !== 6.5 || gov.org.strictness !== 'enterprise-strict');

  const activeLayerKey = scopeKind === 'repo' ? (hasOverride ? 'app-override' : 'org') : scopeKind === 'group' ? 'group' : (preset ? 'preset' : 'org');
  const activePresetMeta = presets.find((x) => x.id === preset);

  const onPreviewImpact = () => {
    setBusy(true);
    platformClient.simulatePolicy({
      scope: scopeKind,
      scopeTarget: scopeKind === 'org' ? '' : scopeTarget,
      preset: preset || undefined,
      minimumPassScore: Number(refScore),
      strictness,
      enforcement,
    })
      .then((res) => setSim(res))
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const onSave = () => {
    setBusy(true);
    const done = (msg: string) => { pushToast(msg); setSim(null); onMutated(); };
    const fail = (err: unknown) => pushToast(err instanceof Error ? err.message : String(err));
    if (scopeKind === 'repo' && scopeTarget) {
      apiClient.updateRepoPolicy(scopeTarget, { preset: preset || null, minimumPassScore: Number(refScore), strictness })
        .then(() => done(`Saved control overrides for ${scopeTarget}.`)).catch(fail).finally(() => setBusy(false));
      return;
    }
    apiClient.updateOrgPolicy({
      preset: preset || null,
      minimumPassScore: Number(refScore),
      strictness,
      decisionPolicy: { enabled: enforcement !== 'observe-only', mode: enforcement, blockBelowScore: Number(refScore) },
    }).then(() => done('Saved organization governance controls.')).catch(fail).finally(() => setBusy(false));
  };

  const onResetInherited = () => {
    setBusy(true);
    const fail = (err: unknown) => pushToast(err instanceof Error ? err.message : String(err));
    if (scopeKind === 'repo' && scopeTarget) {
      apiClient.updateRepoPolicy(scopeTarget, { preset: null, minimumPassScore: null, strictness: null })
        .then(() => { pushToast(`Reset ${scopeTarget} controls to inherited defaults.`); setSim(null); onMutated(); })
        .catch(fail).finally(() => setBusy(false));
      return;
    }
    apiClient.updateOrgPolicy({ preset: null, minimumPassScore: 6.5, strictness: 'enterprise-strict', decisionPolicy: { enabled: false, mode: 'observe-only', blockBelowScore: 6.5 } })
      .then(() => { pushToast('Reset organization controls to framework defaults.'); setSim(null); onMutated(); })
      .catch(fail).finally(() => setBusy(false));
  };

  return (
    <section class="panel" aria-label="Governance control strip" style={{ marginBottom: '14px', display: 'flex', flexDirection: 'column', gap: '12px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px' }}>
        <div>
          <h2 class="panel-title">Governance Cockpit</h2>
          <div class="muted" style={{ fontSize: '12px' }}>Tune posture safely in plain English, preview impact across tracked repos, and reset any override in one click.</div>
        </div>
        <nav aria-label="Policy precedence cascade" style={{ display: 'flex', alignItems: 'center', flexWrap: 'wrap', gap: '4px', fontSize: '11.5px' }}>
          {CASCADE_LAYERS.map((layer, idx) => (
            <span key={layer.key} style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
              <span class={`badge tone-${layer.key === activeLayerKey ? 'advisory' : 'neutral'}`}>{layer.label}</span>
              {idx < CASCADE_LAYERS.length - 1 && <span class="muted" aria-hidden="true">→</span>}
            </span>
          ))}
        </nav>
      </div>

      <div class="form-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(195px, 1fr))', alignItems: 'start' }}>
        <Field id="ctrl-preset" label="Posture preset">
          <Select id="ctrl-preset" value={preset} onChange={onSelectPreset} options={[
            { value: '', label: 'Custom / Inherited' },
            ...presets.map((p) => ({ value: p.id, label: p.label })),
          ]} />
          <div class="muted" style={{ fontSize: '11.5px', marginTop: '3px' }}>
            {activePresetMeta ? activePresetMeta.summary : 'Pick a safe starting baseline for depth, sizing, and enforcement.'}
          </div>
        </Field>
        <Field id="ctrl-enf" label="Enforcement mode">
          <Select id="ctrl-enf" value={enforcement} onChange={(v) => setEnforcement(v as 'observe-only' | 'advisory' | 'enforced')} options={[
            { value: 'observe-only', label: 'Observe Only' },
            { value: 'advisory', label: 'Advisory (warn)' },
            { value: 'enforced', label: 'Enforced (block gates)' },
          ]} />
          <div class="muted" style={{ fontSize: '11.5px', marginTop: '3px' }}>
            {enforcement === 'observe-only' ? 'Reports posture without verdicts or CI blocks.' : enforcement === 'advisory' ? 'Adds advisory notes without blocking merges.' : 'Fails PR gates below reference score.'}
          </div>
        </Field>
        <Field id="ctrl-depth" label="Evaluation depth">
          <Select id="ctrl-depth" value={depth} onChange={setDepth} options={[
            { value: 'lite', label: 'Lite (fast checks)' },
            { value: 'standard', label: 'Standard (balanced)' },
            { value: 'comprehensive', label: 'Comprehensive (deep)' },
          ]} />
          <div class="muted" style={{ fontSize: '11.5px', marginTop: '3px' }}>All depths score across ranks 1–10; deeper tiers check more criteria.</div>
        </Field>
        <Field id="ctrl-ref" label={`Target reference score: ${refScore.toFixed(1)} / 10`}>
          <input id="ctrl-ref" type="range" min="4.0" max="9.5" step="0.1" value={refScore} onInput={(e) => setRefScore(Number((e.target as HTMLInputElement).value))} style={{ width: '100%', accentColor: 'var(--accent)' }} />
          <div class="muted" style={{ fontSize: '11.5px', marginTop: '3px' }}>Used for gap badges and optional policy thresholds (default 6.5).</div>
        </Field>
      </div>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
        <button type="button" class="btn sm" disabled={busy || scopeKind === 'group'} onClick={onPreviewImpact}>Preview impact</button>
        <button type="button" class="btn sm primary" disabled={busy || scopeKind === 'group'} onClick={onSave}>Save controls</button>
        <button type="button" class="btn sm ghost" disabled={busy || !hasOverride || scopeKind === 'group'} onClick={onResetInherited}>Reset to inherited</button>
        <button
          type="button"
          class="btn sm"
          disabled={!copilotOnline}
          title={copilotOnline ? 'Open AI Copilot pre-seeded with active governance context to propose a reviewable policy diff' : 'AI Copilot offline — configure an LLM provider in Settings'}
          onClick={() => {
            const targetRepo = scopeKind === 'repo' ? scopeTarget : undefined;
            assistantClient.createSession({ title: targetRepo ? `Tune policy: ${targetRepo}` : 'Tune org policy', activeRepo: targetRepo, scopes: { agentHabits: true, appDocs: true, portfolio: true, activeRepo: Boolean(targetRepo), topFindings: false, governance: true } })
              .then(() => loc.route(targetRepo ? `/repos/${encodeURIComponent(targetRepo)}/copilot` : '/copilot'))
              .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
          }}
        >
          Tune with AI Copilot
        </button>
      </div>

      {sim && (
        <div role="status" style={{ border: '1px solid var(--border)', borderRadius: 'var(--r-sm)', padding: '10px 12px', background: 'var(--bg-2)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px', marginBottom: '6px' }}>
            <strong style={{ fontSize: '12.5px' }}>Live Impact Preview (unsaved — zero changes persisted)</strong>
            <button type="button" class="btn sm ghost" onClick={() => setSim(null)}>Dismiss</button>
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px', fontSize: '12.5px' }}>
            <span>Repos checked: <strong class="num">{sim.summary.reposEvaluated}</strong></span>
            <span>Avg score: <strong class="num">{sim.summary.avgScoreBefore ?? '—'} → {sim.summary.avgScoreAfter ?? '—'}</strong></span>
            <span>Findings Δ: <strong class="num">{sim.summary.totalFindingsDelta >= 0 ? `+${sim.summary.totalFindingsDelta}` : sim.summary.totalFindingsDelta}</strong></span>
            <span>Newly passing: <strong class="num">{sim.summary.newlyPassingRepos}</strong></span>
            <span>Newly below ref: <strong class="num">{sim.summary.newlyBelowThresholdRepos}</strong></span>
          </div>
        </div>
      )}
    </section>
  );
}
