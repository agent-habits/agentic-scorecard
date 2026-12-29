import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { apiClient, type PolicyCatalogResponse } from '../api/client';
import { PageHeader } from '../components/AppShell';
import { AnchorLadder, formatDisciplineShort } from '../components/Charts';
import { Select } from '../components/Controls';
import { ErrorPanel, Skeleton } from '../components/Widgets';
import { filterPolicyDisciplines, type PolicyDisciplineItem } from '../lib/policy-helpers';

export function PolicyPage({ criterionId }: { criterionId?: string }): JSX.Element {
  const [tier, setTier] = useState('full-catalog');
  const [query, setQuery] = useState('');
  const [catalog, setCatalog] = useState<PolicyCatalogResponse | null>(null);
  const [detail, setDetail] = useState<{ criterionId: string; disciplineId: string; definition: Record<string, unknown> | null } | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (criterionId) {
      setError(null);
      apiClient.policyCriterion(criterionId)
        .then((res) => setDetail({ criterionId: res.criterionId, disciplineId: res.disciplineId, definition: res.definition }))
        .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
      return;
    }
    setError(null);
    apiClient.policyCatalog(tier)
      .then(setCatalog)
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  }, [tier, criterionId]);

  if (criterionId) {
    const def = detail?.definition ?? {};
    const title = String(def.title ?? criterionId);
    const anchors = (def.slotAnchors ?? {}) as Record<string, unknown>;
    const playbook = Array.isArray(def.improvementPlaybook) ? def.improvementPlaybook.map(String) : [];
    const standards = Array.isArray(def.industryStandards) ? def.industryStandards.map(String) : [];
    return (
      <>
        <PageHeader
          title={title}
          question={`${detail?.disciplineId ?? ''} · ${criterionId}`}
          actions={<a class="btn ghost" href="/policy">← Back to policy catalog</a>}
        />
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
              {playbook.length > 0 && (
                <div class="panel" style={{ marginBottom: 0 }}>
                  <h2 class="panel-title" style={{ marginBottom: '8px' }}>Playbook steps</h2>
                  <ol style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>{playbook.map((s, i) => <li key={i} class="sec-ink">{s}</li>)}</ol>
                </div>
              )}
              {standards.length > 0 && (
                <div class="panel" style={{ marginBottom: 0 }}>
                  <h2 class="panel-title" style={{ marginBottom: '8px' }}>Standards</h2>
                  <ul style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>{standards.map((s, i) => <li key={i} class="muted">{s}</li>)}</ul>
                </div>
              )}
            </div>
          </div>
        )}
      </>
    );
  }

  const allDiscs = (catalog?.registryDisciplines ?? []) as unknown as PolicyDisciplineItem[];
  const filtered = filterPolicyDisciplines(allDiscs, { tier, query });

  return (
    <>
      <PageHeader
        title="Policy"
        question="What rules apply, and how are they tuned?"
        actions={catalog ? <span class="badge tone-neutral num">{catalog.disciplineCount} disciplines · {catalog.totalCriteria} criteria</span> : undefined}
      />
      {error && <ErrorPanel message={error} />}
      <div class="panel" style={{ display: 'flex', flexWrap: 'wrap', gap: '10px', alignItems: 'center', padding: '12px 14px' }}>
        <Select id="policy-tier" ariaLabel="Select evaluation tier" value={tier} onChange={setTier} options={[
          { value: 'full-catalog', label: 'Tier: full-catalog' },
          { value: 'comprehensive', label: 'Tier: comprehensive' },
          { value: 'standard', label: 'Tier: standard' },
          { value: 'lite', label: 'Tier: lite' },
        ]} />
        <input class="input" style={{ minWidth: '240px', flex: 1 }} type="search" value={query} aria-label="Search policy criteria" placeholder="Search discipline or criterion ID / title..." onInput={(e) => setQuery((e.target as HTMLInputElement).value)} />
      </div>
      {!catalog && !error ? <div class="panel"><Skeleton rows={6} /></div> : (
        filtered.map((d) => (
          <details key={d.id} class="tree-group" open={Boolean(query.trim())}>
            <summary>
              <span>{d.title || formatDisciplineShort(d.id)}</span>
              <span class="badge tone-neutral num">{(d.criteria ?? []).length}</span>
            </summary>
            <div class="tree-body">
              {(d.criteria ?? []).map((cr) => (
                <div key={cr.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '8px', padding: '6px 0', borderBottom: '1px solid var(--rule)' }}>
                  <div>
                    <a class="u-link" style={{ fontSize: '13px' }} href={`/policy/criteria/${encodeURIComponent(cr.id)}`}>{cr.title || cr.id}</a>
                    <div class="mono muted" style={{ fontSize: '11px' }}>{cr.id}</div>
                  </div>
                  <span class="badge tone-neutral">{cr.evidenceSource || 'internal-repo'}</span>
                </div>
              ))}
            </div>
          </details>
        ))
      )}
    </>
  );
}
