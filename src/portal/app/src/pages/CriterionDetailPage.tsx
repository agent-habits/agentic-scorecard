import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { apiClient } from '../api/client';
import { PageHeader } from '../components/AppShell';
import { CriterionParametersPanel } from '../components/CriterionParametersPanel';
import { RankProgressionTable } from '../components/RankProgressionTable';
import { ScoreMeter } from '../components/ScoreMeter';
import { ErrorPanel, Skeleton } from '../components/Widgets';

export function CriterionDetailPage({ repo, criterionId }: { repo: string; criterionId: string }): JSX.Element {
  const [data, setData] = useState<{
    criterionId: string;
    disciplineId: string;
    result: Record<string, unknown> | null;
    definition: Record<string, unknown> | null;
  } | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiClient.repoCriterion(repo, criterionId)
      .then((res) => setData({ criterionId: res.criterionId, disciplineId: res.disciplineId, result: res.result, definition: res.definition }))
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  }, [repo, criterionId]);

  if (error) return (<><PageHeader title={criterionId} question="Why this score?" /><ErrorPanel message={error} /></>);
  if (!data) return (<><PageHeader title={criterionId} question="Why this score?" /><div class="panel"><Skeleton rows={6} /></div></>);

  const res = data.result ?? {};
  const def = data.definition ?? {};
  const title = String(def.title ?? res.title ?? data.criterionId);
  const score = typeof res.score === 'number' ? res.score : null;
  const evidence = Array.isArray(res.evidenceItems)
    ? res.evidenceItems.map(String)
    : Array.isArray(res.evidence)
      ? res.evidence.map(String)
      : (typeof res.evidence === 'string' && res.evidence.trim() ? [res.evidence.trim()] : []);
  const detractors = Array.isArray(res.detractors)
    ? res.detractors
    : (typeof res.issue === 'string' && res.issue.trim() ? [{ issue: res.issue.trim() }] : []);
  const playbook = Array.isArray(def.improvementPlaybook) ? def.improvementPlaybook.map(String) : [];
  const standards = Array.isArray(def.industryStandards) ? def.industryStandards.map(String) : [];

  return (
    <>
      <PageHeader
        title={title}
        question={`${data.disciplineId} · ${data.criterionId}`}
        actions={(
          <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
            <a class="btn sm" href={`/repos/${encodeURIComponent(repo)}/policy/criteria/${encodeURIComponent(criterionId)}`}>Configure policy rule →</a>
            <a class="btn ghost" href={`/repos/${encodeURIComponent(repo)}/scorecard`}>← Back to scorecard</a>
          </div>
        )}
      />
      <div class="panel" style={{ display: 'flex', alignItems: 'center', gap: '16px', padding: '12px 16px' }}>
        <ScoreMeter score={score} threshold={6.5} size="lg" />
        <span class="badge tone-neutral">{String(def.evidenceSource ?? 'internal-repo')}</span>
      </div>
      <RankProgressionTable score={score} definition={def} />
      <CriterionParametersPanel
        mode="overview"
        parameters={Array.isArray(def.parameters) ? (def.parameters as Array<{ key: string; label: string; default: number; unit: string; min?: number; max?: number; step?: number; rationale: string }>) : []}
        scoringRationale={def.scoringRationale as { minRequiredScore: string; weight: string } | undefined}
      />
      <div class="grid-2">
        <div class="panel" style={{ marginBottom: 0 }}>
          <h2 class="panel-title" style={{ marginBottom: '8px' }}>Evidence found</h2>
          {evidence.length === 0 ? <p class="muted" style={{ margin: 0 }}>No evidence recorded.</p> : (
            <ul style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>{evidence.map((e, i) => <li key={i} class="sec-ink">{e}</li>)}</ul>
          )}
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {detractors.length > 0 && (
            <div class="panel" style={{ marginBottom: 0 }}>
              <h2 class="panel-title" style={{ marginBottom: '8px' }}>Detractors</h2>
              <ul style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>
                {detractors.map((d, i) => <li key={i} class="sec-ink">{typeof d === 'object' && d ? String((d as Record<string, unknown>).issue ?? JSON.stringify(d)) : String(d)}</li>)}
              </ul>
            </div>
          )}
          {playbook.length > 0 && (
            <div class="panel" style={{ marginBottom: 0 }}>
              <h2 class="panel-title" style={{ marginBottom: '8px' }}>Improvement playbook</h2>
              <ol style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>{playbook.map((s, i) => <li key={i} class="sec-ink">{s}</li>)}</ol>
            </div>
          )}
          {standards.length > 0 && (
            <div class="panel" style={{ marginBottom: 0 }}>
              <h2 class="panel-title" style={{ marginBottom: '8px' }}>Standards references</h2>
              <ul style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>{standards.map((s, i) => <li key={i} class="muted">{s}</li>)}</ul>
            </div>
          )}
        </div>
      </div>
    </>
  );
}
