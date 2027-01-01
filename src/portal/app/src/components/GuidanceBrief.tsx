import type { JSX } from 'preact';
import type { FindingGuidance } from '../api/types';

function signalBadge(status: 'met' | 'missing' | 'check'): { sym: string; label: string; cls: string } {
  if (status === 'met') return { sym: '✓', label: 'Met', cls: 'tone-pass' };
  if (status === 'missing') return { sym: '✗', label: 'Missing', cls: 'tone-block' };
  return { sym: '•', label: 'Check', cls: 'tone-neutral' };
}

export function GuidanceBrief({
  guidance,
  compact = false,
}: {
  guidance?: FindingGuidance | null;
  compact?: boolean;
}): JSX.Element | null {
  if (!guidance) return null;
  const sigs = guidance.checkedSignals ?? [];
  const plan = guidance.improvementPlan ?? [];
  const ms = guidance.rankMilestones;

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        gap: compact ? '8px' : '12px',
        padding: compact ? '10px 12px' : '12px 14px',
        marginBottom: compact ? '10px' : 0,
        background: 'var(--surface-2)',
        border: '1px solid var(--rule)',
        borderLeft: '3px solid var(--advisory)',
        borderRadius: 'var(--r-sm)',
      }}
    >
      <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '8px' }}>
        <strong style={{ fontSize: '11.5px', textTransform: 'uppercase', letterSpacing: '0.06em', color: 'var(--ink-2)' }}>
          {compact ? 'Why it matters, how it is ranked & fix plan' : 'How this is scored, what is checked & improvement plan'}
        </strong>
        {guidance.rubricUrl && (
          <a class="u-link" style={{ fontSize: '12px', whiteSpace: 'nowrap' }} href={guidance.rubricUrl}>
            View full 1–10 rubric guide →
          </a>
        )}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: compact ? 'repeat(auto-fit, minmax(240px, 1fr))' : '1fr', gap: compact ? '8px 16px' : '6px', fontSize: '12.5px', lineHeight: 1.45 }}>
        <div>
          <strong style={{ color: 'var(--ink)' }}>Why it matters: </strong>
          <span class="sec-ink">{guidance.whyItMatters}</span>
        </div>
        <div>
          <strong style={{ color: 'var(--ink)' }}>How it is scored &amp; ranked: </strong>
          <span class="sec-ink">{guidance.howItIsScored}</span>
        </div>
      </div>

      {ms && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', alignItems: 'center', fontSize: '11.5px' }}>
          <span class="badge tone-neutral">Current: Rank {ms.currentRank} ({ms.currentStage})</span>
          <span class="muted">→</span>
          <span class="badge tone-advisory">Next step: Rank {ms.nextRank} ({ms.nextStage})</span>
          {ms.targetRank !== ms.nextRank && (
            <>
              <span class="muted">→</span>
              <span class="badge tone-pass">Target: Rank {ms.targetRank} ({ms.targetStage})</span>
            </>
          )}
        </div>
      )}

      {sigs.length > 0 && (
        <div>
          <div style={{ fontSize: '11.5px', fontWeight: 600, color: 'var(--ink)', marginBottom: '4px' }}>
            What is checked ({sigs.length} signal{sigs.length === 1 ? '' : 's'})
          </div>
          <ul style={{ listStyle: 'none', margin: 0, padding: 0, display: 'grid', gridTemplateColumns: compact ? 'repeat(auto-fit, minmax(260px, 1fr))' : '1fr', gap: '4px 12px' }}>
            {sigs.map((s, i) => {
              const b = signalBadge(s.status);
              return (
                <li key={i} style={{ fontSize: '12px', lineHeight: 1.4, display: 'flex', gap: '6px', alignItems: 'flex-start' }}>
                  <span class={`badge ${b.cls}`} style={{ fontSize: '10px', padding: '1px 5px', flexShrink: 0, marginTop: '1px' }}>
                    {b.sym} {b.label}
                  </span>
                  <div style={{ minWidth: 0 }}>
                    <strong style={{ color: 'var(--ink)' }}>{s.label}</strong>
                    {s.detail && <span class="muted"> — {s.detail}</span>}
                    {!compact && s.status !== 'met' && s.howTo && (
                      <div class="sec-ink" style={{ fontSize: '11.5px', marginTop: '1px' }}>How to fix: {s.howTo}</div>
                    )}
                  </div>
                </li>
              );
            })}
          </ul>
        </div>
      )}

      {plan.length > 0 && (
        <div>
          <div style={{ fontSize: '11.5px', fontWeight: 600, color: 'var(--ink)', marginBottom: '4px' }}>
            Suggested improvement plan
          </div>
          <ol style={{ margin: 0, paddingLeft: '18px', fontSize: '12px', lineHeight: 1.45, display: 'flex', flexDirection: 'column', gap: '2px' }}>
            {plan.map((step, i) => (
              <li key={i} class="sec-ink">{step}</li>
            ))}
          </ol>
        </div>
      )}
    </div>
  );
}
