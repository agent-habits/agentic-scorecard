import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import {
  apiClient,
  type EffectivePolicyResponse,
  type GovernanceSnapshot,
  type PolicyCatalogResponse,
} from '../api/client';
import { PageHeader } from '../components/AppShell';
import { formatDisciplineShort } from '../components/Charts';
import { Select, Toggle } from '../components/Controls';
import { CustomPolicyDetail } from '../components/CustomPolicyDetail';
import { pushToast } from '../components/Overlays';
import { PolicyCriterionDetail } from '../components/PolicyCriterionDetail';
import { PolicyManager, type PolicyScopeSelection } from '../components/PolicyManager';
import { ErrorPanel, Skeleton } from '../components/Widgets';
import { cleanDisplayTitle } from '../lib/format';
import { filterPolicyDisciplines, type PolicyDisciplineItem } from '../lib/policy-helpers';

function toggleInList(list: string[], id: string, shouldDisable: boolean): string[] {
  const s = new Set(list || []);
  if (shouldDisable) s.add(id); else s.delete(id);
  return Array.from(s);
}

export function PolicyPage({ criterionId, customPolicyId, repoScope }: { criterionId?: string; customPolicyId?: string; repoScope?: string }): JSX.Element {
  const [tier, setTier] = useState('full-catalog');
  const [query, setQuery] = useState('');
  const [catalog, setCatalog] = useState<PolicyCatalogResponse | null>(null);
  const [gov, setGov] = useState<GovernanceSnapshot | null>(null);
  const [effective, setEffective] = useState<EffectivePolicyResponse | null>(null);
  const [repoNames, setRepoNames] = useState<string[]>([]);
  const [scope, setScope] = useState<PolicyScopeSelection>(repoScope ? { kind: 'repo', target: repoScope } : { kind: 'org', target: '' });
  const [expandedDiscs, setExpandedDiscs] = useState<Record<string, boolean>>({});
  const [error, setError] = useState<string | null>(null);

  const activeRepoSlug = repoScope || (scope.kind === 'repo' ? scope.target : '');

  const loadGov = () => {
    apiClient.governance().then(setGov).catch(() => undefined);
    if (activeRepoSlug) {
      apiClient.governanceEffective(activeRepoSlug).then(setEffective).catch(() => undefined);
    } else {
      setEffective(null);
    }
  };

  useEffect(() => {
    if (criterionId || customPolicyId) return;
    setError(null);
    apiClient.policyCatalog(tier).then(setCatalog).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
    apiClient.portfolio().then((pf) => setRepoNames(((pf.repos ?? []) as Array<{ repoName?: string }>).map((r) => String(r.repoName || '')).filter(Boolean))).catch(() => undefined);
  }, [tier, criterionId, customPolicyId]);

  useEffect(() => { if (!criterionId && !customPolicyId) loadGov(); }, [activeRepoSlug, scope.kind, scope.target, criterionId, customPolicyId]);

  if (customPolicyId) return <CustomPolicyDetail policyId={customPolicyId} />;
  if (criterionId) return <PolicyCriterionDetail criterionId={criterionId} repoScope={repoScope} />;

  const allDiscs = (catalog?.registryDisciplines ?? []) as unknown as PolicyDisciplineItem[];
  const filtered = filterPolicyDisciplines(allDiscs, { tier, query });
  const disciplineIds = allDiscs.map((d) => d.id);

  const getRuleState = (kind: 'discipline' | 'criterion', id: string): { enabled: boolean; source: string } => {
    if (!gov) return { enabled: true, source: 'baseline' };
    if (activeRepoSlug && effective) {
      const src = kind === 'discipline' ? effective.disciplineSources[id] : effective.criterionSources[id];
      if (src) return { enabled: false, source: `Disabled (${src})` };
      const reOn = kind === 'discipline' ? effective.repoEnabledDisciplines : effective.repoEnabledCriteria;
      if (reOn.includes(id)) return { enabled: true, source: 'Re-enabled (repo)' };
      return { enabled: true, source: 'Inherited' };
    }
    if (scope.kind === 'group') {
      const grp = gov.groups?.[scope.target];
      const dis = kind === 'discipline' ? (grp?.disabledDisciplines || []) : (grp?.disabledCriteria || []);
      return dis.includes(id) ? { enabled: false, source: `Disabled (group:${scope.target})` } : { enabled: true, source: 'Group default' };
    }
    const dis = kind === 'discipline' ? (gov.org.disabledDisciplines || []) : (gov.org.disabledCriteria || []);
    return dis.includes(id) ? { enabled: false, source: 'Disabled (org)' } : { enabled: true, source: 'Org default' };
  };

  const toggleRule = (kind: 'discipline' | 'criterion', id: string, nextOn: boolean) => {
    if (!gov) return;
    const isDisc = kind === 'discipline';
    if (activeRepoSlug) {
      const cur = gov.repos?.[activeRepoSlug] || { disabledDisciplines: [], enabledDisciplines: [], disabledCriteria: [], enabledCriteria: [] };
      const disList = isDisc ? cur.disabledDisciplines : cur.disabledCriteria;
      const enList = isDisc ? cur.enabledDisciplines : cur.enabledCriteria;
      const body = isDisc
        ? { disabledDisciplines: toggleInList(disList, id, !nextOn), enabledDisciplines: toggleInList(enList, id, nextOn) }
        : { disabledCriteria: toggleInList(disList, id, !nextOn), enabledCriteria: toggleInList(enList, id, nextOn) };
      apiClient.updateRepoPolicy(activeRepoSlug, body)
        .then(() => { pushToast(`${nextOn ? 'Enabled' : 'Disabled'} ${id} for ${activeRepoSlug}.`); loadGov(); })
        .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
      return;
    }
    if (scope.kind === 'group' && gov.groups?.[scope.target]) {
      const grp = gov.groups[scope.target];
      const body = isDisc
        ? { id: grp.id, name: grp.name, disabledDisciplines: toggleInList(grp.disabledDisciplines, id, !nextOn) }
        : { id: grp.id, name: grp.name, disabledCriteria: toggleInList(grp.disabledCriteria, id, !nextOn) };
      apiClient.upsertGroup(body)
        .then(() => { pushToast(`${nextOn ? 'Enabled' : 'Disabled'} ${id} for group ${grp.name}.`); loadGov(); })
        .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
      return;
    }
    const body = isDisc
      ? { disabledDisciplines: toggleInList(gov.org.disabledDisciplines, id, !nextOn) }
      : { disabledCriteria: toggleInList(gov.org.disabledCriteria, id, !nextOn) };
    apiClient.updateOrgPolicy(body)
      .then(() => { pushToast(`${nextOn ? 'Enabled' : 'Disabled'} ${id} for organization.`); loadGov(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const body = (
    <>
      {error && <ErrorPanel message={error} />}
      {gov && (
        <PolicyManager
          repoScope={repoScope}
          scope={scope}
          onScopeChange={setScope}
          gov={gov}
          effective={effective}
          repoNames={repoNames}
          disciplineIds={disciplineIds}
          onMutated={loadGov}
        />
      )}
      <div class="panel" style={{ display: 'flex', flexWrap: 'wrap', gap: '10px', alignItems: 'center', padding: '12px 14px' }}>
        <Select id="policy-tier" ariaLabel="Select evaluation tier" value={tier} onChange={setTier} options={[
          { value: 'full-catalog', label: 'Tier: full-catalog' }, { value: 'comprehensive', label: 'Tier: comprehensive' },
          { value: 'standard', label: 'Tier: standard' }, { value: 'lite', label: 'Tier: lite' },
        ]} />
        <input class="input" style={{ minWidth: '240px', flex: 1 }} type="search" value={query} aria-label="Search policy criteria" placeholder="Search discipline or criterion ID / title..." onInput={(e) => setQuery((e.target as HTMLInputElement).value)} />
        {catalog && <span class="badge tone-neutral num">{catalog.disciplineCount} disciplines · {catalog.totalCriteria} criteria</span>}
      </div>
      {!catalog && !error ? <div class="panel"><Skeleton rows={6} /></div> : (
        filtered.map((d) => {
          const dst = getRuleState('discipline', d.id);
          const isOpen = Boolean(query.trim()) || Boolean(expandedDiscs[d.id]);
          return (
            <div key={d.id} class="tree-group">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '10px', padding: '10px 14px', flexWrap: 'wrap' }}>
                <button
                  type="button"
                  aria-expanded={isOpen}
                  onClick={() => setExpandedDiscs((prev) => ({ ...prev, [d.id]: !isOpen }))}
                  style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap', background: 'transparent', border: 'none', padding: 0, cursor: 'pointer', color: 'var(--ink)', fontWeight: 600, fontSize: '14px', textAlign: 'left' }}
                >
                  <span aria-hidden="true" style={{ fontSize: '11px', color: 'var(--ink-3)', width: '12px' }}>{isOpen ? '▾' : '▸'}</span>
                  <span>{cleanDisplayTitle(d.title) || formatDisciplineShort(d.id)}</span>
                  <span class={`badge tone-${dst.enabled ? 'neutral' : 'hold'}`}>{dst.source}</span>
                </button>
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: '10px', flexShrink: 0 }}>
                  <span class="badge tone-neutral num">{(d.criteria ?? []).length}</span>
                  <Toggle id={`tog-d-${d.id}`} label={dst.enabled ? 'On' : 'Off'} checked={dst.enabled} onChange={(v) => toggleRule('discipline', d.id, v)} />
                </span>
              </div>
              {isOpen && (
              <div class="tree-body">
                {(d.criteria ?? []).map((cr) => {
                  const cst = getRuleState('criterion', cr.id);
                  return (
                    <div key={cr.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '8px', padding: '6px 0', borderBottom: '1px solid var(--rule)' }}>
                      <div>
                        <a class="u-link" style={{ fontSize: '13px' }} href={repoScope ? `/repos/${encodeURIComponent(repoScope)}/policy/criteria/${encodeURIComponent(cr.id)}` : `/policy/criteria/${encodeURIComponent(cr.id)}`}>{cleanDisplayTitle(cr.title) || cr.id}</a>
                        <div class="mono muted" style={{ fontSize: '11px' }}>{cr.id}</div>
                      </div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexShrink: 0 }}>
                        {!cst.enabled && <span class="badge tone-hold">{cst.source}</span>}
                        <span class="badge tone-neutral">{cr.evidenceSource || 'internal-repo'}</span>
                        <Toggle id={`tog-c-${cr.id}`} label={cst.enabled ? 'On' : 'Off'} checked={cst.enabled} onChange={(v) => toggleRule('criterion', cr.id, v)} />
                      </div>
                    </div>
                  );
                })}
              </div>
              )}
            </div>
          );
        })
      )}
    </>
  );

  if (repoScope) return body;
  return (
    <>
      <PageHeader title="Policy" question="What rules apply across org, groups, and repositories?" actions={catalog ? <span class="badge tone-neutral num">{catalog.disciplineCount} disciplines · {catalog.totalCriteria} criteria</span> : undefined} />
      {body}
    </>
  );
}
