import type { JSX } from 'preact';
import type { CopilotApproval } from '../api/assistant-client';

interface DiffRow {
  field: string;
  label: string;
  before: unknown;
  after: unknown;
}

interface ImpactPreview {
  reposEvaluated?: number;
  avgScoreBefore?: number | null;
  avgScoreAfter?: number | null;
  totalFindingsDelta?: number;
  newlyPassingRepos?: number;
  newlyBelowThresholdRepos?: number;
}

function fmtVal(v: unknown): string {
  if (v === null || v === undefined || v === '') return '—';
  if (Array.isArray(v)) return v.length ? v.join(', ') : '(none)';
  if (typeof v === 'object') return JSON.stringify(v);
  return String(v);
}

export function CopilotApprovalsPanel({
  approvals,
  decisionNotes,
  onNoteChange,
  onDecide,
}: {
  approvals: CopilotApproval[];
  decisionNotes: Record<string, string>;
  onNoteChange: (id: string, val: string) => void;
  onDecide: (apr: CopilotApproval, approved: boolean) => void;
}): JSX.Element | null {
  if (approvals.length === 0) return null;

  return (
    <section class="panel" aria-label="Pending approval requests" style={{ borderColor: 'var(--hold)', background: 'var(--hold-wash)', marginBottom: 0 }}>
      <h2 class="panel-title" style={{ marginBottom: '8px', fontSize: '14px' }}>Pending approvals ({approvals.length})</h2>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
        {approvals.map((apr) => {
          const isPolicyDiff = apr.action === 'propose_policy_diff';
          const params = (apr.params || {}) as Record<string, unknown>;
          const diffRows = isPolicyDiff && Array.isArray(params.diffRows) ? (params.diffRows as DiffRow[]) : [];
          const impact = isPolicyDiff && params.impactPreview && typeof params.impactPreview === 'object' ? (params.impactPreview as ImpactPreview) : null;
          const reasoning = isPolicyDiff && typeof params.reasoning === 'string' ? params.reasoning : '';
          const scopeLabel = params.scope === 'repo' && params.scopeTarget ? `Repo: ${String(params.scopeTarget)}` : 'Org';

          return (
            <div key={apr.approvalId} style={{ padding: '10px 12px', background: 'var(--surface)', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', display: 'flex', flexDirection: 'column', gap: '8px' }}>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px', alignItems: 'center', justifyContent: 'space-between' }}>
                <div style={{ minWidth: '220px', flex: 1 }}>
                  <div style={{ display: 'flex', gap: '6px', alignItems: 'center', marginBottom: '3px', flexWrap: 'wrap' }}>
                    <span class={`badge tone-${isPolicyDiff ? 'advisory' : apr.kind === 'access' ? 'advisory' : 'hold'}`}>
                      {isPolicyDiff ? 'Policy diff proposal' : apr.kind === 'access' ? 'Access request' : 'Action request'}
                    </span>
                    {isPolicyDiff && <span class="badge tone-neutral">{scopeLabel}</span>}
                    <strong style={{ fontSize: '13px' }}>{apr.label}</strong>
                  </div>
                  {!isPolicyDiff && <div class="mono muted" style={{ fontSize: '11.5px' }}>{apr.action} {JSON.stringify(apr.params)}</div>}
                  {reasoning && <div class="sec-ink" style={{ fontSize: '12.5px', marginTop: '2px' }}>{reasoning}</div>}
                </div>
                <div style={{ display: 'flex', gap: '6px', alignItems: 'center', flexWrap: 'wrap' }}>
                  <input class="input" aria-label={`Decision note for ${apr.label}`} placeholder="Optional note…" value={decisionNotes[apr.approvalId] || ''} onInput={(e) => onNoteChange(apr.approvalId, (e.target as HTMLInputElement).value)} style={{ width: '140px', fontSize: '12px', padding: '4px 8px' }} />
                  <button type="button" class="btn sm primary" onClick={() => onDecide(apr, true)}>
                    {isPolicyDiff ? 'Approve & apply' : apr.kind === 'access' ? 'Grant access' : 'Approve & run'}
                  </button>
                  <button type="button" class="btn sm ghost" onClick={() => onDecide(apr, false)}>
                    {isPolicyDiff ? 'Dismiss' : 'Deny'}
                  </button>
                </div>
              </div>

              {isPolicyDiff && diffRows.length > 0 && (
                <div class="table-wrap">
                  <table class="data-table" style={{ fontSize: '12px' }}>
                    <thead><tr><th>Setting</th><th>Before</th><th>After</th></tr></thead>
                    <tbody>
                      {diffRows.map((row) => (
                        <tr key={row.field}>
                          <td><strong>{row.label}</strong></td>
                          <td class="mono muted">{fmtVal(row.before)}</td>
                          <td class="mono" style={{ fontWeight: 600 }}>{fmtVal(row.after)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              {isPolicyDiff && impact && (
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px', fontSize: '12px', paddingTop: '4px', borderTop: '1px solid var(--rule)' }}>
                  <span class="muted">Estimated impact:</span>
                  <span>Repos checked: <strong class="num">{impact.reposEvaluated ?? 0}</strong></span>
                  <span>Avg score: <strong class="num">{impact.avgScoreBefore ?? '—'} → {impact.avgScoreAfter ?? '—'}</strong></span>
                  <span>Findings Δ: <strong class="num">{(impact.totalFindingsDelta ?? 0) >= 0 ? `+${impact.totalFindingsDelta ?? 0}` : impact.totalFindingsDelta}</strong></span>
                  <span>Newly passing: <strong class="num">{impact.newlyPassingRepos ?? 0}</strong></span>
                  <span>Newly below ref: <strong class="num">{impact.newlyBelowThresholdRepos ?? 0}</strong></span>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}
