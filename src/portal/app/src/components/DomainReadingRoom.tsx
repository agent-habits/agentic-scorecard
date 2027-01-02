import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { platformClient } from '../api/platform-client';
import type { DomainKnowledgeResponse } from '../api/policy-types';
import { cleanDisplayTitle } from '../lib/format';
import { PageHeader } from './AppShell';
import { RubricKnowledgeCard } from './RubricKnowledgeCard';
import { ErrorPanel, Skeleton } from './Widgets';

export function DomainReadingRoom({ domainId, repoScope }: { domainId: string; repoScope?: string }): JSX.Element {
  const [data, setData] = useState<DomainKnowledgeResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    setError(null);
    platformClient.policyDomain(domainId)
      .then(setData)
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => { load(); }, [domainId]);

  const backPolicy = repoScope ? `/repos/${encodeURIComponent(repoScope)}/policy` : '/policy';
  if (error) return (<><PageHeader title={domainId} question="Domain Reading Room" actions={<a class="btn ghost" href={backPolicy}>← Back to policy</a>} /><ErrorPanel message={error} onRetry={load} /></>);
  if (!data) return (<><PageHeader title={domainId} question="Domain Reading Room" actions={<a class="btn ghost" href={backPolicy}>← Back to policy</a>} /><div class="panel"><Skeleton rows={5} /></div></>);

  const discHref = repoScope
    ? `/repos/${encodeURIComponent(repoScope)}/policy/disciplines/${encodeURIComponent(data.disciplineId)}`
    : `/policy/disciplines/${encodeURIComponent(data.disciplineId)}`;
  const critHref = (id: string) => repoScope
    ? `/repos/${encodeURIComponent(repoScope)}/policy/criteria/${encodeURIComponent(id)}`
    : `/policy/criteria/${encodeURIComponent(id)}`;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
      <PageHeader
        title={cleanDisplayTitle(data.title) || data.domainId}
        question={`Domain Reading Room · ${data.disciplineTitle}`}
        actions={<a class="btn ghost" href={discHref}>← {cleanDisplayTitle(data.disciplineTitle)}</a>}
      />

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', alignItems: 'center' }}>
        <a class="badge tone-neutral u-link" href={discHref}>{cleanDisplayTitle(data.disciplineTitle)}</a>
        <span class="badge tone-neutral num">Weight {data.weight.toFixed(2)}</span>
        <span class="badge tone-neutral num">{data.criteriaCount} criteria</span>
        {data.tiers.map((t) => <span key={t} class="badge tone-neutral mono">{t}</span>)}
      </div>

      <RubricKnowledgeCard
        heading="About this domain"
        summary={data.summary}
        whatItMeans={data.whatItMeans}
        whyItMatters={data.whyItMatters}
        justification={data.justification}
        perspectives={data.perspectives}
        references={data.references}
      />

      {data.categories.map((cat) => (
        <div key={cat.id} class="panel" style={{ marginBottom: 0 }}>
          <h2 class="panel-title" style={{ marginBottom: '10px' }}>{cleanDisplayTitle(cat.title) || cat.id} ({cat.criteria.length})</h2>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th>Criterion</th><th>Summary</th><th>Evidence</th><th>Min score</th><th>Role</th></tr></thead>
              <tbody>
                {cat.criteria.map((cr) => (
                  <tr key={cr.id}>
                    <td style={{ whiteSpace: 'nowrap' }}>
                      <a class="u-link" style={{ fontWeight: 600 }} href={critHref(cr.id)}>{cleanDisplayTitle(cr.title) || cr.id}</a>
                      <div class="mono muted" style={{ fontSize: '11px' }}>{cr.id}</div>
                    </td>
                    <td class="sec-ink" style={{ fontSize: '12.5px', maxWidth: '400px' }}>{cr.summary || 'Open criterion workbench to inspect 1–10 ranks and configuration.'}</td>
                    <td><span class="badge tone-neutral">{cr.evidenceSource}</span></td>
                    <td class="num">{cr.minRequiredScore.toFixed(1)}</td>
                    <td><span class={`badge tone-${cr.isGatekeeper ? 'advisory' : 'neutral'}`}>{cr.isGatekeeper ? 'Required' : 'Advisory'}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ))}

      {(data.bestPractices.length > 0 || data.considerations.length > 0) && (
        <div class="grid-2">
          {data.bestPractices.length > 0 && (
            <div class="panel" style={{ marginBottom: 0 }}>
              <h2 class="panel-title" style={{ marginBottom: '8px' }}>Best practices</h2>
              <ul style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>
                {data.bestPractices.map((b, i) => <li key={i} class="sec-ink" style={{ marginBottom: '3px' }}>{b}</li>)}
              </ul>
            </div>
          )}
          {data.considerations.length > 0 && (
            <div class="panel" style={{ marginBottom: 0 }}>
              <h2 class="panel-title" style={{ marginBottom: '8px' }}>Considerations</h2>
              <ul style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>
                {data.considerations.map((c, i) => <li key={i} class="sec-ink" style={{ marginBottom: '3px' }}>{c}</li>)}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
