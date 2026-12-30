import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import {
  apiClient,
  type EffectivePolicyResponse,
  type GovernanceSnapshot,
  type PolicyCatalogResponse,
} from '../api/client';
import { PageHeader } from '../components/AppShell';
import { AnchorLadder, formatDisciplineShort } from '../components/Charts';
import { Select, Toggle } from '../components/Controls';
import { pushToast } from '../components/Overlays';
import { PolicyManager, type PolicyScopeSelection } from '../components/PolicyManager';
import { ErrorPanel, Skeleton } from '../components/Widgets';
import { cleanDisplayTitle } from '../lib/format';
import { filterPolicyDisciplines, type PolicyDisciplineItem } from '../lib/policy-helpers';

function toggleInList(list: string[], id: string, shouldDisable: boolean): string[] {
  const s = new Set(list || []);
  if (shouldDisable) s.add(id); else s.delete(id);
  return Array.from(s);
}

export function PolicyPage({ criterionId, repoScope }: { criterionId?: string; repoScope?: string }): JSX.Element {
  const [tier, setTier] = useState('full-catalog');
  const [query, setQuery] = useState('');
  const [catalog, setCatalog] = useState<PolicyCatalogResponse | null>(null);
  const [gov, setGov] = useState<GovernanceSnapshot | null>(null);
  const [effective, setEffective] = useState<EffectivePolicyResponse | null>(null);
  const [repoNames, setRepoNames] = useState<string[]>([]);
  const [scope, setScope] = useState<PolicyScopeSelection>(repoScope ? { kind: 'repo', target: repoScope } : { kind: 'org', target: '' });
  const [detail, setDetail] = useState<{ criterionId: string; disciplineId: string; definition: Record<string, unknown> | null } | null>(null);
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
    if (criterionId) {
      setError(null);
      apiClient.policyCriterion(criterionId)
        .then((res) => setDetail({ criterionId: res.criterionId, disciplineId: res.disciplineId, definition: res.definition }))
        .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
      return;
    }
    setError(null);
    apiClient.policyCatalog(tier).then(setCatalog).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
    apiClient.portfolio().then((pf) => setRepoNames(((pf.repos ?? []) as Array<{ repoName?: string }>).map((r) => String(r.repoName || '')).filter(Boolean))).catch(() => undefined);
  }, [tier, criterionId]);

  useEffect(() => { if (!criterionId) loadGov(); }, [activeRepoSlug, scope.kind, scope.target, criterionId]);

  if (criterionId) {
    const def = detail?.definition ?? {};
    const title = cleanDisplayTitle(String(def.title ?? criterionId));
    const anchors = (def.slotAnchors ?? {}) as Record<string, unknown>;
    const playbook = Array.isArray(def.improvementPlaybook) ? def.improvementPlaybook.map(String) : [];
    const standards = Array.isArray(def.industryStandards) ? def.industryStandards.map(String) : [];
    return (
      <>
        <PageHeader title={title} question={`${detail?.disciplineId ?? ''} · ${criterionId}`} actions={<a class="btn ghost" href={repoScope ? `/repos/${encodeURIComponent(repoScope)}/policy` : '/policy'}>← Back to policy catalog</a>} />
        {error ? <ErrorPanel message={error} /> : !detail ? <div class="panel"><Skeleton rows={5} /></div> : (
          <div class="grid-2">
            <div class="panel">
              <h2 class="panel-title" style={{ marginBottom: '10px' }}>Anchor ladder (1–10)</h2>
              <AnchorLadder score={null} anchors={anchors} />
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              <div class="panel" style={{ marginBottom: 0 }}>
                <h2 class="panel-title" style={{ marginBottom: '8px' }}>Metadata</h2>
                <div class="sec-ink" style={{ fontSize: '13px' }}>
                  Evidence source: <code>{String(def.evidenceSource ?? 'internal-repo')}</code><br />
                  Tiers: <code>{Array.isArray(def.tiers) ? def.tiers.join(', ') : '—'}</code>
                </div>
              </div>
              {playbook.length > 0 && <div class="panel" style={{ marginBottom: 0 }}><h2 class="panel-title" style={{ marginBottom: '8px' }}>Playbook steps</h2><ol style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>{playbook.map((s, i) => <li key={i} class="sec-ink">{s}</li>)}</ol></div>}
              {standards.length > 0 && <div class="panel" style={{ marginBottom: 0 }}><h2 class="panel-title" style={{ marginBottom: '8px' }}>Standards</h2><ul style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>{standards.map((s, i) => <li key={i} class="muted">{s}</li>)}</ul></div>}
            </div>
          </div>
        )}
      </>
    );
  }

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
                        <a class="u-link" style={{ fontSize: '13px' }} href={`/policy/criteria/${encodeURIComponent(cr.id)}`}>{cleanDisplayTitle(cr.title) || cr.id}</a>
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
