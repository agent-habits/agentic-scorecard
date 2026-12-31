import type { JSX } from 'preact';
import { useState } from 'preact/hooks';
import { apiClient, type CustomPolicyItem, type EffectivePolicyResponse, type GovernanceSnapshot } from '../api/client';
import type { DecisionPolicyConfig } from '../api/types';
import { Field, Select, Toggle } from './Controls';
import { DecisionPolicyCard } from './DecisionPolicyCard';
import { Dialog, pushToast } from './Overlays';

export interface PolicyScopeSelection {
  kind: 'org' | 'group' | 'repo';
  target: string;
}

export function PolicyManager({
  repoScope,
  scope,
  onScopeChange,
  gov,
  effective,
  repoNames,
  disciplineIds,
  onMutated,
}: {
  repoScope?: string;
  scope: PolicyScopeSelection;
  onScopeChange: (next: PolicyScopeSelection) => void;
  gov: GovernanceSnapshot;
  effective: EffectivePolicyResponse | null;
  repoNames: string[];
  disciplineIds: string[];
  onMutated: () => void;
}): JSX.Element {
  const [orgName, setOrgName] = useState(gov.org.name);
  const [orgMin, setOrgMin] = useState(gov.org.minimumPassScore);
  const [orgStrict, setOrgStrict] = useState(gov.org.strictness);

  const [groupOpen, setGroupOpen] = useState(false);
  const [grpName, setGrpName] = useState('');
  const [grpDesc, setGrpDesc] = useState('');
  const [grpRepos, setGrpRepos] = useState<Record<string, boolean>>({});

  const [polOpen, setPolOpen] = useState(false);
  const [polScope, setPolScope] = useState<'org' | 'group' | 'repo'>(repoScope ? 'repo' : scope.kind);
  const [polTarget, setPolTarget] = useState(repoScope || scope.target || '');
  const [polTitle, setPolTitle] = useState('');
  const [polDesc, setPolDesc] = useState('');
  const [polDisc, setPolDisc] = useState(disciplineIds[0] || 'engineering-design');
  const [polSev, setPolSev] = useState<'critical' | 'high' | 'medium' | 'low'>('medium');
  const [polRule, setPolRule] = useState('');

  const groupList = Object.values(gov.groups || {});
  const activeGroup = scope.kind === 'group' ? gov.groups?.[scope.target] : undefined;
  const activeRepoSlug = repoScope || (scope.kind === 'repo' ? scope.target : '');

  const visibleCustomPolicies: Array<CustomPolicyItem & { sourceLabel: string }> =
    activeRepoSlug && effective
      ? effective.customPolicies.map((p) => ({ ...p, sourceLabel: p.inheritedFrom || p.scope }))
      : scope.kind === 'group' && activeGroup
        ? [
            ...gov.org.customPolicies.map((p) => ({ ...p, sourceLabel: 'org' })),
            ...activeGroup.customPolicies.map((p) => ({ ...p, sourceLabel: `group:${activeGroup.id}` })),
          ]
        : gov.org.customPolicies.map((p) => ({ ...p, sourceLabel: 'org' }));

  const saveOrg = () => {
    apiClient.updateOrgPolicy({ name: orgName.trim() || 'Local Workspace Org', minimumPassScore: Number(orgMin), strictness: orgStrict })
      .then(() => { pushToast('Saved organization governance defaults.'); onMutated(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const createGroup = (e: Event) => {
    e.preventDefault();
    if (!grpName.trim()) { pushToast('Enter a group name.'); return; }
    const repos = Object.entries(grpRepos).filter(([, on]) => on).map(([r]) => r);
    apiClient.upsertGroup({ name: grpName.trim(), description: grpDesc.trim(), repos })
      .then((res) => {
        pushToast(`Saved group "${res.group.name}".`);
        setGroupOpen(false); setGrpName(''); setGrpDesc(''); setGrpRepos({});
        onScopeChange({ kind: 'group', target: res.group.id });
        onMutated();
      })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const toggleGroupRepo = (gid: string, slug: string, checked: boolean) => {
    const grp = gov.groups[gid];
    if (!grp) return;
    const nextRepos = checked ? Array.from(new Set([...grp.repos, slug])) : grp.repos.filter((r) => r !== slug);
    apiClient.upsertGroup({ id: gid, name: grp.name, repos: nextRepos })
      .then(() => { pushToast(`Updated ${grp.name} membership.`); onMutated(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const createPolicy = (e: Event) => {
    e.preventDefault();
    if (!polTitle.trim()) { pushToast('Enter a policy title.'); return; }
    const target = polScope === 'org' ? '' : (polTarget || (polScope === 'group' ? groupList[0]?.id : (repoScope || repoNames[0] || '')));
    apiClient.addCustomPolicy({ title: polTitle.trim(), description: polDesc.trim(), scope: polScope, scopeTarget: target, disciplineId: polDisc, severity: polSev, rulePattern: polRule.trim(), enabled: true })
      .then(() => {
        pushToast(`Added custom policy "${polTitle.trim()}".`);
        setPolOpen(false); setPolTitle(''); setPolDesc(''); setPolRule('');
        onMutated();
      })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const toggleCustomPolicy = (pol: CustomPolicyItem & { sourceLabel: string }, nextOn: boolean) => {
    if (activeRepoSlug && pol.scope !== 'repo') {
      const cur = new Set(gov.repos?.[activeRepoSlug]?.disabledCustomPolicies || []);
      if (nextOn) cur.delete(pol.id); else cur.add(pol.id);
      apiClient.updateRepoPolicy(activeRepoSlug, { disabledCustomPolicies: Array.from(cur) })
        .then(() => { pushToast(`${nextOn ? 'Enabled' : 'Disabled'} "${pol.title}" for ${activeRepoSlug}.`); onMutated(); })
        .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
      return;
    }
    apiClient.updateCustomPolicy(pol.id, { enabled: nextOn })
      .then(() => { pushToast(`${nextOn ? 'Enabled' : 'Disabled'} "${pol.title}".`); onMutated(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const removeCustomPolicy = (id: string) => {
    apiClient.deleteCustomPolicy(id)
      .then(() => { pushToast('Deleted custom policy.'); onMutated(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', marginBottom: '16px' }}>
      {!repoScope && scope.kind === 'org' && (
        <DecisionPolicyCard initial={gov.org.decisionPolicy as Partial<DecisionPolicyConfig> | undefined} onSaved={onMutated} />
      )}
      <div class="panel" style={{ marginBottom: 0 }}>
        <div class="panel-hdr" style={{ flexWrap: 'wrap', gap: '8px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
            <h2 class="panel-title">Governance scope</h2>
            <span class="badge tone-advisory" title={gov.statePath || 'In-memory session'}>
              {gov.persisted ? 'Persisted in app runtime' : 'In-memory'}
            </span>
          </div>
          <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
            {!repoScope && <button type="button" class="btn sm" onClick={() => setGroupOpen(true)}>+ New group</button>}
            <button type="button" class="btn sm primary" onClick={() => { setPolScope(repoScope ? 'repo' : scope.kind); setPolTarget(repoScope || scope.target || ''); setPolOpen(true); }}>
              + Add custom policy
            </button>
          </div>
        </div>

        {!repoScope && (
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center', marginBottom: '12px' }}>
            <Select id="gov-scope-kind" ariaLabel="Policy scope level" value={scope.kind} onChange={(k) => onScopeChange({ kind: k as 'org' | 'group' | 'repo', target: k === 'group' ? (groupList[0]?.id || '') : k === 'repo' ? (repoNames[0] || '') : '' })} options={[
              { value: 'org', label: `Org: ${gov.org.name}` },
              { value: 'group', label: `Group (${groupList.length})` },
              { value: 'repo', label: `Repository (${repoNames.length})` },
            ]} />
            {scope.kind === 'group' && groupList.length > 0 && (
              <Select id="gov-scope-grp" ariaLabel="Select group" value={scope.target} onChange={(v) => onScopeChange({ kind: 'group', target: v })} options={groupList.map((g) => ({ value: g.id, label: `${g.name} (${g.repos.length})` }))} />
            )}
            {scope.kind === 'repo' && (
              <Select id="gov-scope-repo" ariaLabel="Select repository" value={scope.target} onChange={(v) => onScopeChange({ kind: 'repo', target: v })} options={repoNames.map((n) => ({ value: n, label: n }))} />
            )}
          </div>
        )}

        {!repoScope && scope.kind === 'org' && (
          <div class="form-grid" style={{ alignItems: 'flex-end' }}>
            <Field id="org-name" label="Organization name">
              <input id="org-name" class="input" value={orgName} onInput={(e) => setOrgName((e.target as HTMLInputElement).value)} />
            </Field>
            <Field id="org-min" label="Default minimum score">
              <input id="org-min" class="input num" type="number" step="0.1" min="1" max="10" value={orgMin} onInput={(e) => setOrgMin(Number((e.target as HTMLInputElement).value))} />
            </Field>
            <Field id="org-strict" label="Default strictness">
              <Select id="org-strict" value={orgStrict} onChange={setOrgStrict} options={[
                { value: 'enterprise-strict', label: 'enterprise-strict' },
                { value: 'balanced', label: 'balanced' },
                { value: 'lenient', label: 'lenient' },
              ]} />
            </Field>
            <button type="button" class="btn primary" onClick={saveOrg}>Save org defaults</button>
          </div>
        )}

        {!repoScope && scope.kind === 'group' && activeGroup && (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
              <span class="sec-ink" style={{ fontSize: '13px' }}>{activeGroup.description || 'Assign repositories to inherit this group’s policy overrides.'}</span>
              <button type="button" class="btn sm ghost" onClick={() => apiClient.deleteGroup(activeGroup.id).then(() => { pushToast('Deleted group.'); onScopeChange({ kind: 'org', target: '' }); onMutated(); })}>Delete group</button>
            </div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px' }}>
              {repoNames.map((rn) => (
                <label key={rn} style={{ display: 'inline-flex', alignItems: 'center', gap: '5px', fontSize: '12px' }}>
                  <input type="checkbox" checked={activeGroup.repos.includes(rn)} onChange={(e) => toggleGroupRepo(activeGroup.id, rn, (e.target as HTMLInputElement).checked)} />
                  <span class="mono">{rn}</span>
                </label>
              ))}
            </div>
          </div>
        )}

        {activeRepoSlug && effective && (
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '12px', alignItems: 'center', fontSize: '13px' }}>
            <span class="badge tone-neutral">Org: {effective.orgName}</span>
            <span class="badge tone-neutral num">Effective threshold: {effective.minimumPassScore.toFixed(2)}</span>
            <span class="badge tone-neutral">Strictness: {effective.strictness}</span>
            <span class="badge tone-neutral">Groups: {effective.groups.length > 0 ? effective.groups.join(', ') : 'none'}</span>
            <span class="muted" style={{ fontSize: '12px' }}>Overrides persist in app runtime without editing repo git files.</span>
          </div>
        )}
      </div>

      <div class="panel" style={{ marginBottom: 0 }}>
        <div class="panel-hdr">
          <h2 class="panel-title">Custom policies ({visibleCustomPolicies.length})</h2>
        </div>
        {visibleCustomPolicies.length === 0 ? (
          <p class="muted" style={{ margin: 0, fontSize: '13px' }}>No custom policies configured for this scope yet. Click <strong>+ Add custom policy</strong> to create one.</p>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {visibleCustomPolicies.map((pol) => {
              const isOn = activeRepoSlug ? Boolean(pol.effectiveEnabled ?? pol.enabled) : Boolean(pol.enabled);
              return (
                <div key={pol.id} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '10px', padding: '8px 10px', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)' }}>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                      <a class="u-link" style={{ fontSize: '13px', fontWeight: 600 }} href={`/policy/custom/${encodeURIComponent(pol.id)}`}>{pol.title}</a>
                      <span class="badge tone-neutral">{pol.sourceLabel}</span>
                      <span class={`badge tone-${pol.severity === 'critical' || pol.severity === 'high' ? 'block' : pol.severity === 'medium' ? 'hold' : 'neutral'}`}>{pol.severity}</span>
                      <span class="mono muted" style={{ fontSize: '11px' }}>{pol.disciplineId}</span>
                      {pol.disabledByRepo && <span class="badge tone-hold">Disabled for repo</span>}
                    </div>
                    {pol.description && <div class="muted" style={{ fontSize: '12px', marginTop: '2px' }}>{pol.description}</div>}
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <Toggle id={`pol-${pol.id}`} label={isOn ? 'On' : 'Off'} checked={isOn} onChange={(v) => toggleCustomPolicy(pol, v)} />
                    {(!activeRepoSlug || pol.scope === 'repo') && (
                      <button type="button" class="btn sm ghost" onClick={() => removeCustomPolicy(pol.id)}>Delete</button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      <Dialog open={groupOpen} title="Create repository group" onClose={() => setGroupOpen(false)}>
        <form onSubmit={createGroup} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <Field id="grp-name" label="Group name">
            <input id="grp-name" class="input" placeholder="e.g. Web Apps or Game Studio" value={grpName} onInput={(e) => setGrpName((e.target as HTMLInputElement).value)} />
          </Field>
          <Field id="grp-desc" label="Description (optional)">
            <input id="grp-desc" class="input" value={grpDesc} onInput={(e) => setGrpDesc((e.target as HTMLInputElement).value)} />
          </Field>
          <div style={{ maxHeight: '180px', overflowY: 'auto', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', padding: '8px' }}>
            {repoNames.map((rn) => (
              <label key={rn} style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '3px 0', fontSize: '13px' }}>
                <input type="checkbox" checked={Boolean(grpRepos[rn])} onChange={(e) => setGrpRepos((prev) => ({ ...prev, [rn]: (e.target as HTMLInputElement).checked }))} />
                <span class="mono">{rn}</span>
              </label>
            ))}
          </div>
          <div style={{ display: 'flex', gap: '8px' }}>
            <button type="submit" class="btn primary">Save group</button>
            <button type="button" class="btn ghost" onClick={() => setGroupOpen(false)}>Cancel</button>
          </div>
        </form>
      </Dialog>

      <Dialog open={polOpen} title="Add custom governance policy" onClose={() => setPolOpen(false)}>
        <form onSubmit={createPolicy} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <div class="form-grid">
            <Field id="cp-scope" label="Scope">
              <Select id="cp-scope" value={polScope} onChange={(v) => setPolScope(v as 'org' | 'group' | 'repo')} options={[
                { value: 'org', label: 'Org (all repos)' },
                ...(groupList.length > 0 ? [{ value: 'group', label: 'Group' }] : []),
                { value: 'repo', label: 'Single repository' },
              ]} />
            </Field>
            {polScope !== 'org' && (
              <Field id="cp-target" label={polScope === 'group' ? 'Group' : 'Repository'}>
                <Select id="cp-target" value={polTarget || (polScope === 'group' ? groupList[0]?.id || '' : repoScope || repoNames[0] || '')} onChange={setPolTarget} options={(polScope === 'group' ? groupList.map((g) => ({ value: g.id, label: g.name })) : repoNames.map((n) => ({ value: n, label: n })))} />
              </Field>
            )}
          </div>
          <Field id="cp-title" label="Policy title">
            <input id="cp-title" class="input" placeholder="e.g. Require PR template & CODEOWNERS" value={polTitle} onInput={(e) => setPolTitle((e.target as HTMLInputElement).value)} />
          </Field>
          <Field id="cp-desc" label="Description">
            <input id="cp-desc" class="input" placeholder="Why this policy matters..." value={polDesc} onInput={(e) => setPolDesc((e.target as HTMLInputElement).value)} />
          </Field>
          <div class="form-grid">
            <Field id="cp-disc" label="Discipline">
              <Select id="cp-disc" value={polDisc} onChange={setPolDisc} options={disciplineIds.map((id) => ({ value: id, label: id }))} />
            </Field>
            <Field id="cp-sev" label="Severity">
              <Select id="cp-sev" value={polSev} onChange={(v) => setPolSev(v as 'critical' | 'high' | 'medium' | 'low')} options={[
                { value: 'critical', label: 'critical' }, { value: 'high', label: 'high' }, { value: 'medium', label: 'medium' }, { value: 'low', label: 'low' },
              ]} />
            </Field>
          </div>
          <Field id="cp-rule" label="Optional file/rule pattern">
            <input id="cp-rule" class="input mono" placeholder="e.g. .github/CODEOWNERS" value={polRule} onInput={(e) => setPolRule((e.target as HTMLInputElement).value)} />
          </Field>
          <div style={{ display: 'flex', gap: '8px' }}>
            <button type="submit" class="btn primary">Add policy</button>
            <button type="button" class="btn ghost" onClick={() => setPolOpen(false)}>Cancel</button>
          </div>
        </form>
      </Dialog>
    </div>
  );
}
