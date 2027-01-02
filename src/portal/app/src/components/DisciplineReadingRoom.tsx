import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { platformClient } from '../api/platform-client';
import type { DisciplineKnowledgeResponse } from '../api/policy-types';
import { cleanDisplayTitle } from '../lib/format';
import { PageHeader } from './AppShell';
import { RubricKnowledgeCard } from './RubricKnowledgeCard';
import { ScoreMeter } from './ScoreMeter';
import { ErrorPanel, Skeleton } from './Widgets';

export function DisciplineReadingRoom({ disciplineId, repoScope }: { disciplineId: string; repoScope?: string }): JSX.Element {
  const [data, setData] = useState<DisciplineKnowledgeResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    setError(null);
    platformClient.policyDiscipline(disciplineId)
      .then(setData)
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => { load(); }, [disciplineId]);

  const backHref = repoScope ? `/repos/${encodeURIComponent(repoScope)}/policy` : '/policy';
  if (error) return (<><PageHeader title={disciplineId} question="Discipline Reading Room" actions={<a class="btn ghost" href={backHref}>← Back to policy</a>} /><ErrorPanel message={error} onRetry={load} /></>);
  if (!data) return (<><PageHeader title={disciplineId} question="Discipline Reading Room" actions={<a class="btn ghost" href={backHref}>← Back to policy</a>} /><div class="panel"><Skeleton rows={5} /></div></>);

  const domHref = (id: string) => repoScope
    ? `/repos/${encodeURIComponent(repoScope)}/policy/domains/${encodeURIComponent(id)}`
    : `/policy/domains/${encodeURIComponent(id)}`;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
      <PageHeader
        title={cleanDisplayTitle(data.title) || data.disciplineId}
        question={`Discipline Reading Room · ${data.disciplineId}`}
        actions={<a class="btn ghost" href={backHref}>← Back to policy</a>}
      />

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', alignItems: 'center' }}>
        <span class={`badge tone-${data.orgEnabled ? 'pass' : 'hold'}`}>{data.orgEnabled ? 'Active org-wide' : 'Disabled org-wide'}</span>
        <span class="badge tone-neutral">{data.scope}</span>
        {data.maturityStatus === 'stub' && <span class="badge tone-hold">Stub · Opt-in only</span>}
        {data.maturityStatus === 'beta' && <span class="badge tone-neutral">Beta</span>}
        <span class="badge tone-neutral num">Weight {data.weight.toFixed(2)}</span>
        <span class="badge tone-neutral num">{data.domainCount} domains · {data.criteriaCount} criteria</span>
        {data.tiers.map((t) => <span key={t} class="badge tone-neutral mono">{t}</span>)}
        {data.enhancementUrl && (
          <a class="btn ghost" style={{ fontSize: '12px', padding: '3px 8px' }} href={data.enhancementUrl} target="_blank" rel="noopener">Expand this discipline on GitHub ↗</a>
        )}
      </div>

      {data.disclaimer && (
        <div class="panel" role="note" style={{ marginBottom: 0, borderLeft: '3px solid var(--warn, #b45309)' }}>
          <strong style={{ fontSize: '12px', textTransform: 'uppercase', letterSpacing: '0.06em' }}>Domain Disclaimer</strong>
          <p class="sec-ink" style={{ margin: '4px 0 0', fontSize: '13px' }}>{data.disclaimer}</p>
        </div>
      )}

      <RubricKnowledgeCard
        heading="Why this discipline exists"
        summary={data.summary}
        whatItMeans={data.whatItMeans}
        whyItMatters={data.whyItMatters}
        justification={data.justification}
        perspectives={data.perspectives}
        references={data.references}
      />

      <div class="panel" style={{ marginBottom: 0 }}>
        <h2 class="panel-title" style={{ marginBottom: '10px' }}>Domains in this discipline ({data.domains.length})</h2>
        <div class="table-wrap">
          <table class="data-table">
            <thead><tr><th>Domain</th><th>Summary</th><th>Criteria</th><th>Weight</th></tr></thead>
            <tbody>
              {data.domains.map((dom) => (
                <tr key={dom.id}>
                  <td style={{ whiteSpace: 'nowrap' }}>
                    <a class="u-link" style={{ fontWeight: 600 }} href={domHref(dom.id)}>{cleanDisplayTitle(dom.title) || dom.id}</a>
                    <div class="mono muted" style={{ fontSize: '11px' }}>{dom.id}</div>
                  </td>
                  <td class="sec-ink" style={{ fontSize: '12.5px', maxWidth: '460px' }}>{dom.summary || 'Open domain guide for full rationale and criteria.'}</td>
                  <td class="num">{dom.criteriaCount}</td>
                  <td class="num">{dom.weight.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div class="grid-2">
        <div class="panel" style={{ marginBottom: 0 }}>
          <h2 class="panel-title" style={{ marginBottom: '8px' }}>Reviewer lens &amp; playbook</h2>
          {data.persona?.role && <div style={{ fontSize: '13px', marginBottom: '6px' }}><strong>{data.persona.role}:</strong> <span class="sec-ink">{data.persona.personality}</span></div>}
          {data.improvementPlaybook.length > 0 && (
            <ol style={{ margin: '8px 0 0', paddingLeft: '18px', fontSize: '13px' }}>
              {data.improvementPlaybook.map((s, i) => <li key={i} class="sec-ink" style={{ marginBottom: '3px' }}>{s}</li>)}
            </ol>
          )}
        </div>
        <div class="panel" style={{ marginBottom: 0 }}>
          <h2 class="panel-title" style={{ marginBottom: '8px' }}>Observed repository scores</h2>
          {data.repoScores.length === 0 ? <p class="muted" style={{ margin: 0, fontSize: '13px' }}>No scanned repositories in view.</p> : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
              {data.repoScores.slice(0, 12).map((r) => (
                <div key={r.repo} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '12.5px' }}>
                  <a class="u-link mono" href={`/repos/${encodeURIComponent(r.repo)}/scorecard?discipline=${encodeURIComponent(data.disciplineId)}`}>{r.repo}</a>
                  {r.score != null ? <ScoreMeter score={r.score} threshold={6.5} size="sm" /> : <span class="muted">—</span>}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
