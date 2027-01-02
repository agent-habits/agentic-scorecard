import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { apiClient, type GovernanceSnapshot } from '../api/client';
import { platformClient } from '../api/platform-client';
import type { CriterionOverrideConfig, PolicyCriterionDetailResponse } from '../api/policy-types';
import { PageHeader } from './AppShell';
import { CriterionParametersPanel, buildParameterPatch } from './CriterionParametersPanel';
import { PolicyCriterionUsageTab, PolicyCriterionViolationsTab } from './PolicyCriterionUsageAndViolations';
import { RankProgressionTable } from './RankProgressionTable';
import { RubricKnowledgeCard } from './RubricKnowledgeCard';
import { Field, Select, Toggle } from './Controls';
import { pushToast } from './Overlays';
import { ErrorPanel, Skeleton } from './Widgets';
import { cleanDisplayTitle } from '../lib/format';
import type { RubricPerspective, RubricReference } from '../api/policy-types';

type TabKey = 'overview' | 'config' | 'usage' | 'violations';

function toggleId(list: string[], id: string, disable: boolean): string[] {
  const s = new Set(list || []);
  if (disable) s.add(id); else s.delete(id);
  return Array.from(s);
}

export function PolicyCriterionDetail({ criterionId, repoScope }: { criterionId: string; repoScope?: string }): JSX.Element {
  const [tab, setTab] = useState<TabKey>('overview');
  const [data, setData] = useState<PolicyCriterionDetailResponse | null>(null);
  const [gov, setGov] = useState<GovernanceSnapshot | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const [cfgScope, setCfgScope] = useState<'org' | 'group' | 'repo'>(repoScope ? 'repo' : 'org');
  const [cfgTarget, setCfgTarget] = useState(repoScope || '');
  const [wDraft, setWDraft] = useState('');
  const [minDraft, setMinDraft] = useState('');
  const [gkDraft, setGkDraft] = useState<'default' | 'true' | 'false'>('default');
  const [sevDraft, setSevDraft] = useState('');
  const [notesDraft, setNotesDraft] = useState('');
  const [paramDrafts, setParamDrafts] = useState<Record<string, string>>({});

  const load = () => {
    setError(null);
    Promise.all([platformClient.policyCriterionDetail(criterionId, repoScope), apiClient.governance().catch(() => null)])
      .then(([det, g]) => { setData(det); if (g) setGov(g); })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => { load(); }, [criterionId, repoScope]);

  useEffect(() => {
    if (!data) return;
    const grp = cfgScope === 'group' ? data.policyConfig.groups.find((g) => g.id === cfgTarget) || data.policyConfig.groups[0] : undefined;
    const effTarget = cfgScope === 'repo' ? (repoScope || cfgTarget || data.usageByRepo[0]?.repo || '') : (grp?.id || '');
    if (effTarget !== cfgTarget && cfgScope !== 'org') setCfgTarget(effTarget);
    const ov: CriterionOverrideConfig = cfgScope === 'org'
      ? data.policyConfig.org.override
      : cfgScope === 'group' ? (grp?.override || {}) : (data.policyConfig.repos[effTarget]?.override || {});
    setWDraft(ov.weight != null ? String(ov.weight) : '');
    setMinDraft(ov.minRequiredScore != null ? String(ov.minRequiredScore) : '');
    setGkDraft(ov.isGatekeeper === true ? 'true' : ov.isGatekeeper === false ? 'false' : 'default');
    setSevDraft(ov.severity || '');
    setNotesDraft(ov.notes || '');
    const pd: Record<string, string> = {};
    for (const [k, v] of Object.entries(ov.parameters || {})) pd[k] = String(v);
    setParamDrafts(pd);
  }, [data, cfgScope, cfgTarget, repoScope]);

  const backHref = repoScope ? `/repos/${encodeURIComponent(repoScope)}/policy` : '/policy';
  if (error) return (<><PageHeader title={criterionId} question="Policy criterion configuration" actions={<a class="btn ghost" href={backHref}>← Back to policy catalog</a>} /><ErrorPanel message={error} onRetry={load} /></>);
  if (!data) return (<><PageHeader title={criterionId} question="Policy criterion configuration" actions={<a class="btn ghost" href={backHref}>← Back to policy catalog</a>} /><div class="panel"><Skeleton rows={6} /></div></>);

  const def = data.definition ?? {};
  const title = cleanDisplayTitle(String(def.title ?? data.criterionId));
  const playbook = Array.isArray(def.improvementPlaybook) ? def.improvementPlaybook.map(String) : [];
  const standards = Array.isArray(def.industryStandards) ? def.industryStandards.map(String) : [];
  const agentInst = typeof def.agentInstructions === 'string' ? def.agentInstructions.trim() : '';
  const sum = data.scoringSummary;
  const discHref = repoScope ? `/repos/${encodeURIComponent(repoScope)}/policy/disciplines/${encodeURIComponent(data.disciplineId)}` : `/policy/disciplines/${encodeURIComponent(data.disciplineId)}`;
  const domHref = repoScope ? `/repos/${encodeURIComponent(repoScope)}/policy/domains/${encodeURIComponent(data.domainId)}` : `/policy/domains/${encodeURIComponent(data.domainId)}`;

  const scopeEnabled = (() => {
    if (cfgScope === 'org') return data.policyConfig.org.enabled;
    if (cfgScope === 'group') return data.policyConfig.groups.find((g) => g.id === cfgTarget)?.enabled ?? true;
    return data.policyConfig.repos[repoScope || cfgTarget]?.enabled ?? true;
  })();

  const saveToggle = (scopeKind: 'org' | 'group' | 'repo', target: string, nextOn: boolean) => {
    if (!gov) { pushToast('Governance store not ready.'); return; }
    setBusy(true);
    const done = (msg: string) => { pushToast(msg); load(); };
    const fail = (err: unknown) => pushToast(err instanceof Error ? err.message : String(err));
    if (scopeKind === 'org') {
      apiClient.updateOrgPolicy({ disabledCriteria: toggleId(gov.org.disabledCriteria, criterionId, !nextOn) })
        .then(() => done(`${nextOn ? 'Enabled' : 'Disabled'} ${criterionId} org-wide.`)).catch(fail).finally(() => setBusy(false));
    } else if (scopeKind === 'group' && gov.groups[target]) {
      const grp = gov.groups[target];
      apiClient.upsertGroup({ id: grp.id, name: grp.name, disabledCriteria: toggleId(grp.disabledCriteria, criterionId, !nextOn) })
        .then(() => done(`${nextOn ? 'Enabled' : 'Disabled'} for group ${grp.name}.`)).catch(fail).finally(() => setBusy(false));
    } else {
      const cur = gov.repos?.[target] || { disabledCriteria: [], enabledCriteria: [] };
      apiClient.updateRepoPolicy(target, {
        disabledCriteria: toggleId(cur.disabledCriteria, criterionId, !nextOn),
        enabledCriteria: toggleId(cur.enabledCriteria, criterionId, nextOn),
      }).then(() => done(`${nextOn ? 'Enabled' : 'Disabled'} for ${target}.`)).catch(fail).finally(() => setBusy(false));
    }
  };

  const applyOverrides = (patch: CriterionOverrideConfig | null) => {
    if (!gov) return;
    setBusy(true);
    const done = (msg: string) => { pushToast(msg); load(); };
    const fail = (err: unknown) => pushToast(err instanceof Error ? err.message : String(err));
    const payload = { criterionOverrides: { [criterionId]: patch } };
    if (cfgScope === 'org') {
      apiClient.updateOrgPolicy(payload).then(() => done(patch ? 'Saved org criterion overrides.' : 'Reset org overrides.')).catch(fail).finally(() => setBusy(false));
    } else if (cfgScope === 'group' && gov.groups[cfgTarget]) {
      const grp = gov.groups[cfgTarget];
      apiClient.upsertGroup({ id: grp.id, name: grp.name, ...payload }).then(() => done(patch ? `Saved overrides for ${grp.name}.` : `Reset overrides for ${grp.name}.`)).catch(fail).finally(() => setBusy(false));
    } else {
      const rSlug = repoScope || cfgTarget;
      apiClient.updateRepoPolicy(rSlug, payload).then(() => done(patch ? `Saved overrides for ${rSlug}.` : `Reset overrides for ${rSlug}.`)).catch(fail).finally(() => setBusy(false));
    }
  };

  const onSaveOverrides = (e: Event) => {
    e.preventDefault();
    const patch: CriterionOverrideConfig = {};
    if (wDraft.trim() !== '') patch.weight = Number(wDraft);
    if (minDraft.trim() !== '') patch.minRequiredScore = Number(minDraft);
    if (gkDraft === 'true') patch.isGatekeeper = true; else if (gkDraft === 'false') patch.isGatekeeper = false;
    if (sevDraft) patch.severity = sevDraft as CriterionOverrideConfig['severity'];
    if (notesDraft.trim()) patch.notes = notesDraft.trim();
    const pPatch = buildParameterPatch(paramDrafts);
    if (Object.keys(pPatch).length > 0) patch.parameters = pPatch;
    applyOverrides(Object.keys(patch).length > 0 ? patch : null);
  };
  const tabs: Array<{ key: TabKey; label: string }> = [
    { key: 'overview', label: 'Overview & Guide' }, { key: 'config', label: 'Configuration & Toggles' },
    { key: 'usage', label: `Usage & Scoring (${sum.reposTotal})` }, { key: 'violations', label: `Violations (${sum.openViolationsTotal})` },
  ];

  return (
    <>
      <PageHeader
        title={title}
        question={data.criterionId}
        actions={<a class="btn ghost" href={backHref}>← Back to policy catalog</a>}
      />

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginBottom: '12px', alignItems: 'center', fontSize: '12.5px' }}>
        <a class="badge tone-neutral u-link" href={discHref}>{data.disciplineTitle}</a>
        <span class="muted">›</span>
        <a class="badge tone-neutral u-link" href={domHref}>{data.domainTitle}</a>
        <span class="badge tone-advisory" title={data.actionSpace.actionSummary}>
          {data.actionSpace.actionGroupTitle} › {data.actionSpace.actionSubTitle}
        </span>
        <span class="badge tone-neutral">{data.policyConfig.defaults.evidenceSource}</span>
        {data.policyConfig.defaults.tiers.map((t) => <span key={t} class="badge tone-neutral mono">{t}</span>)}
      </div>

      <div class="stat-strip" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(145px, 1fr))', gap: '10px', marginBottom: '14px' }}>
        {[
          ['Enabled repos', `${sum.reposEnabled} / ${sum.reposTotal}`],
          ['Evaluated', `${sum.reposEvaluated}`],
          ['Average score', sum.avgScore != null ? `${sum.avgScore.toFixed(2)} / 10` : '—'],
          ['Passing / Below', `${sum.reposPassing} / ${sum.reposFailing}`],
          ['Open violations', `${sum.openViolationsTotal}`],
        ].map(([label, val]) => (
          <div key={label} class="panel" style={{ marginBottom: 0, padding: '10px 12px' }}>
            <div class="muted" style={{ fontSize: '11px' }}>{label}</div>
            <div class="num" style={{ fontSize: '18px', fontWeight: 600 }}>{val}</div>
          </div>
        ))}
      </div>

      <div role="tablist" aria-label="Policy criterion sections" style={{ display: 'flex', flexWrap: 'wrap', gap: '4px', borderBottom: '1px solid var(--border)', marginBottom: '14px' }}>
        {tabs.map((t) => (
          <button key={t.key} type="button" role="tab" aria-selected={tab === t.key} class={`btn sm ${tab === t.key ? 'primary' : 'ghost'}`} style={{ borderBottomLeftRadius: 0, borderBottomRightRadius: 0 }} onClick={() => setTab(t.key)}>{t.label}</button>
        ))}
      </div>

      {tab === 'overview' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
          <RubricKnowledgeCard
            heading="Plain-English Guide"
            summary={typeof def.summary === 'string' ? def.summary : undefined}
            whatItMeans={typeof def.whatItMeans === 'string' ? def.whatItMeans : undefined}
            whyItMatters={typeof def.whyItMatters === 'string' ? def.whyItMatters : undefined}
            justification={typeof def.justification === 'string' ? def.justification : undefined}
            perspectives={Array.isArray(def.perspectives) ? (def.perspectives as RubricPerspective[]) : []}
            references={Array.isArray(def.references) ? (def.references as RubricReference[]) : []}
          />
          <RankProgressionTable score={sum.avgScore} definition={def} />
          <CriterionParametersPanel mode="overview" parameters={data.policyConfig.parameters} scoringRationale={data.policyConfig.scoringRationale} effectiveMap={repoScope ? data.policyConfig.repos[repoScope]?.effectiveParameters : undefined} onCustomize={() => setTab('config')} />
          <div class="grid-2">
            <div class="panel" style={{ marginBottom: 0 }}>
              <h2 class="panel-title" style={{ marginBottom: '8px' }}>Rubric defaults</h2>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '6px', fontSize: '13px' }}>
                <span class="muted">Default weight</span><span class="num">{data.policyConfig.defaults.weight.toFixed(2)}</span>
                <span class="muted">Min required score</span><span class="num">{data.policyConfig.defaults.minRequiredScore.toFixed(2)}</span>
                <span class="muted">Required baseline by default</span><span>{data.policyConfig.defaults.isGatekeeper ? 'Yes (required)' : 'No (advisory)'}</span>
                <span class="muted">Category ID</span><span class="mono">{data.categoryId}</span>
              </div>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
              {agentInst && <div class="panel" style={{ marginBottom: 0 }}><h2 class="panel-title" style={{ marginBottom: '6px' }}>Guidance notes</h2><p class="sec-ink" style={{ margin: 0, fontSize: '13px' }}>{agentInst}</p></div>}
              {playbook.length > 0 && <div class="panel" style={{ marginBottom: 0 }}><h2 class="panel-title" style={{ marginBottom: '8px' }}>Improvement playbook</h2><ol style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>{playbook.map((s, i) => <li key={i} class="sec-ink">{s}</li>)}</ol></div>}
              {standards.length > 0 && <div class="panel" style={{ marginBottom: 0 }}><h2 class="panel-title" style={{ marginBottom: '8px' }}>Standards references</h2><ul style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>{standards.map((s, i) => <li key={i} class="muted">{s}</li>)}</ul></div>}
            </div>
          </div>
        </div>
      )}

      {tab === 'config' && (
        <div class="panel">
          <div class="panel-hdr" style={{ flexWrap: 'wrap', gap: '8px' }}>
            <h2 class="panel-title">Scoped configuration &amp; overrides</h2>
            <div style={{ display: 'flex', gap: '8px', alignItems: 'center', flexWrap: 'wrap' }}>
              {!repoScope && <Select id="pc-scope" ariaLabel="Configuration scope" value={cfgScope} onChange={(v) => setCfgScope(v as 'org' | 'group' | 'repo')} options={[{ value: 'org', label: 'Org default' }, ...(data.policyConfig.groups.length > 0 ? [{ value: 'group', label: `Group (${data.policyConfig.groups.length})` }] : []), { value: 'repo', label: `Repository (${data.usageByRepo.length})` }]} />}
              {cfgScope === 'group' && data.policyConfig.groups.length > 0 && <Select id="pc-group" ariaLabel="Select group" value={cfgTarget} onChange={setCfgTarget} options={data.policyConfig.groups.map((g) => ({ value: g.id, label: `${g.name} (${g.repoCount})` }))} />}
              {!repoScope && cfgScope === 'repo' && <Select id="pc-repo" ariaLabel="Select repository" value={cfgTarget} onChange={setCfgTarget} options={data.usageByRepo.map((r) => ({ value: r.repo, label: r.repo }))} />}
            </div>
          </div>

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 12px', border: '1px solid var(--border)', borderRadius: 'var(--r-sm)', marginBottom: '14px', flexWrap: 'wrap', gap: '8px' }}>
            <div>
              <strong style={{ fontSize: '13px' }}>Rule active for {cfgScope === 'org' ? 'organization' : cfgScope === 'group' ? `group "${cfgTarget}"` : `repository "${repoScope || cfgTarget}"`}</strong>
              <div class="muted" style={{ fontSize: '12px' }}>Overrides persist in app runtime without modifying target repo git files.</div>
            </div>
            <Toggle id="pc-enabled-tog" label={scopeEnabled ? 'Enabled' : 'Disabled'} checked={scopeEnabled} onChange={(v) => saveToggle(cfgScope, cfgScope === 'repo' ? (repoScope || cfgTarget) : cfgTarget, v)} />
          </div>

          <form onSubmit={onSaveOverrides} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <div class="form-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))' }}>
              <Field id="pc-weight" label={`Weight (default ${data.policyConfig.defaults.weight})`}>
                <input id="pc-weight" class="input num" type="number" step="0.1" min="0.1" max="5.0" placeholder="Inherit / default" value={wDraft} onInput={(e) => setWDraft((e.target as HTMLInputElement).value)} />
              </Field>
              <Field id="pc-min" label={`Min score (default ${data.policyConfig.defaults.minRequiredScore})`}>
                <input id="pc-min" class="input num" type="number" step="0.1" min="1.0" max="10.0" placeholder="Inherit / default" value={minDraft} onInput={(e) => setMinDraft((e.target as HTMLInputElement).value)} />
              </Field>
              <Field id="pc-gk" label="Gatekeeper mode">
                <Select id="pc-gk" value={gkDraft} onChange={(v) => setGkDraft(v as 'default' | 'true' | 'false')} options={[
                  { value: 'default', label: `Default (${data.policyConfig.defaults.isGatekeeper ? 'Required' : 'Advisory'})` },
                  { value: 'true', label: 'Require as gatekeeper' },
                  { value: 'false', label: 'Advisory only' },
                ]} />
              </Field>
              <Field id="pc-sev" label="Severity override">
                <Select id="pc-sev" value={sevDraft} onChange={setSevDraft} options={[
                  { value: '', label: 'Default' }, { value: 'critical', label: 'Critical' }, { value: 'high', label: 'High' },
                  { value: 'medium', label: 'Medium' }, { value: 'low', label: 'Low' },
                ]} />
              </Field>
            </div>
            <Field id="pc-notes" label="Policy rationale / notes">
              <input id="pc-notes" class="input" maxlength={300} placeholder="Why this weight, threshold, or gatekeeper setting applies..." value={notesDraft} onInput={(e) => setNotesDraft((e.target as HTMLInputElement).value)} />
            </Field>
            <CriterionParametersPanel mode="edit" parameters={data.policyConfig.parameters} drafts={paramDrafts} onDraftChange={(k, v) => setParamDrafts((prev) => ({ ...prev, [k]: v }))} effectiveMap={cfgScope === 'repo' ? data.policyConfig.repos[repoScope || cfgTarget]?.effectiveParameters : undefined} />
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
              <button type="submit" class="btn primary" disabled={busy}>Save overrides</button>
              <button type="button" class="btn ghost" disabled={busy} onClick={() => applyOverrides(null)}>Reset to defaults</button>
            </div>
          </form>
        </div>
      )}

      {tab === 'usage' && <PolicyCriterionUsageTab criterionId={criterionId} data={data} onToggleRepo={(repo, nextOn) => saveToggle('repo', repo, nextOn)} />}
      {tab === 'violations' && <PolicyCriterionViolationsTab criterionId={criterionId} data={data} repoScope={repoScope} />}
    </>
  );
}
