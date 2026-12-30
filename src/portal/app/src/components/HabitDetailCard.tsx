import type { JSX } from 'preact';
import type { HabitDetailEntry } from '../api/types';
import { SeverityBadge } from './Badges';
import { ScoreMeter } from './ScoreMeter';
import { formatDelta, formatScore } from '../lib/format';
import { habitDisplayState } from '../lib/policy-helpers';

export function HabitDetailCard({
  habit,
  repoScope,
  repoNames,
  expanded,
  onToggleExpand,
}: {
  habit: HabitDetailEntry;
  repoScope?: string;
  repoNames: string[];
  expanded: boolean;
  onToggleExpand: () => void;
}): JSX.Element {
  const st = habitDisplayState(habit);
  const score = repoScope ? (habit.repos?.[repoScope] ?? null) : (habit.avgScore ?? null);
  const criteria = habit.criteria ?? [];
  const findings = habit.findings ?? [];
  const findingsCount = habit.findingsCount ?? findings.length;
  const findingsHref = repoScope
    ? `/repos/${encodeURIComponent(repoScope)}/findings?discipline=agent-habits&domain=${encodeURIComponent(habit.habitId)}`
    : `/findings?discipline=agent-habits&domain=${encodeURIComponent(habit.habitId)}`;

  return (
    <div class="panel" style={{ marginBottom: 0 }}>
      <div class="panel-hdr" style={{ alignItems: 'flex-start', gap: '12px', flexWrap: 'wrap' }}>
        <div style={{ flex: 1, minWidth: '240px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
            <a class="u-link" style={{ fontSize: '16px', fontWeight: 600 }} href={repoScope ? `/repos/${encodeURIComponent(repoScope)}/scorecard?discipline=agent-habits` : `/habits/${encodeURIComponent(habit.habitId)}`}>
              {habit.title}
            </a>
            {habit.hasOperationalTrack && (
              <span class="badge tone-advisory" style={{ fontSize: '10.5px' }} title={habit.operationalNote || 'Combines repo readiness checks with optional live operational telemetry'}>
                Repo readiness · Ops optional
              </span>
            )}
            {habit.url && (
              <a class="muted" style={{ fontSize: '11.5px', textDecoration: 'none' }} href={habit.url} target="_blank" rel="noreferrer" title="Open habit definition on agent-habits.github.io">
                Guide ↗
              </a>
            )}
          </div>
          {habit.description && <p class="sec-ink" style={{ margin: '4px 0 0', fontSize: '13px' }}>{habit.description}</p>}
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
          <ScoreMeter score={score} threshold={7.0} size="sm" />
          <span class={`badge tone-${st.tone}`}>{st.label}</span>
          <button type="button" class="btn sm ghost" aria-expanded={expanded} onClick={onToggleExpand}>
            {expanded ? 'Hide details ▴' : 'Details & evidence ▾'}
          </button>
        </div>
      </div>

      {/* Why Practiced / What Needs Work summary */}
      {habit.whySummary && (
        <div
          style={{
            fontSize: '12.5px',
            padding: '8px 10px',
            marginBottom: '10px',
            borderRadius: '4px',
            background: 'var(--bg-2)',
            borderLeft: `3px solid ${st.tone === 'pass' ? 'var(--pass)' : st.tone === 'hold' ? 'var(--block)' : 'var(--ink-3)'}`,
          }}
        >
          {habit.whySummary}
        </div>
      )}

      {/* Always-visible quick criterion strip */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginBottom: repoScope || repoNames.length === 0 ? (expanded ? '12px' : 0) : '10px' }}>
        {criteria.map((cr) => {
          const cs = repoScope ? (cr.repoScores?.[repoScope] ?? null) : cr.avgScore;
          const isOps = cr.evidenceSource === 'external-operational';
          const tone = isOps && cs == null ? 'neutral' : (cs != null && cs >= 7.0 ? 'pass' : (cs != null ? 'hold' : 'neutral'));
          return (
            <span key={cr.id} class={`badge tone-${tone}`} style={{ fontSize: '11px' }} title={cr.id}>
              {cr.title.replace(/^Habit \d+\s+/i, '').slice(0, 34)}: {cs != null ? cs.toFixed(2) : (isOps ? 'Ops optional' : '—')}
            </span>
          );
        })}
        {findingsCount > 0 && (
          <a class="badge tone-hold" style={{ fontSize: '11px', textDecoration: 'none' }} href={findingsHref}>
            {findingsCount} open finding{findingsCount === 1 ? '' : 's'}
          </a>
        )}
      </div>

      {/* Org view: per-repo score pills */}
      {!repoScope && repoNames.length > 0 && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginBottom: expanded ? '12px' : 0 }}>
          {repoNames.map((rn) => {
            const rs = habit.repos?.[rn] ?? null;
            const rt = rs == null ? 'neutral' : (rs >= 7.0 ? 'pass' : 'hold');
            return (
              <a key={rn} href={`/repos/${encodeURIComponent(rn)}/habits`} class={`badge tone-${rt}`} style={{ fontSize: '11px', textDecoration: 'none' }}>
                <span>{rn}:</span> <span class="num">{formatScore(rs)}</span>
              </a>
            );
          })}
        </div>
      )}

      {/* Expandable full breakdown: Criteria, Evidence, Detractors, Next Steps & Findings */}
      {expanded && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', paddingTop: '12px', borderTop: '1px solid var(--border)' }}>
          <div>
            <h3 class="panel-title" style={{ fontSize: '13px', marginBottom: '8px' }}>Criteria &amp; scoring breakdown ({criteria.length})</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              {criteria.map((cr) => {
                const cs = repoScope ? (cr.repoScores?.[repoScope] ?? null) : cr.avgScore;
                const isOps = cr.evidenceSource === 'external-operational';
                const critHref = repoScope
                  ? `/repos/${encodeURIComponent(repoScope)}/scorecard/${encodeURIComponent(cr.id)}`
                  : `/policy/criteria/${encodeURIComponent(cr.id)}`;
                return (
                  <div key={cr.id} style={{ padding: '10px 12px', borderRadius: '6px', border: '1px solid var(--border)', background: 'var(--bg-1)' }}>
                    <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '8px', marginBottom: '6px' }}>
                      <a class="u-link" style={{ fontWeight: 600, fontSize: '13px' }} href={critHref}>{cr.title}</a>
                      <span class={`badge tone-${isOps ? 'advisory' : 'neutral'}`} style={{ fontSize: '10px' }}>
                        {isOps ? 'Operational track' : 'Repo check'}
                      </span>
                      <span style={{ marginLeft: 'auto', display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
                        <ScoreMeter score={cs} threshold={7.0} size="sm" />
                        {cs == null && isOps && <span class="muted" style={{ fontSize: '11.5px' }}>Awaiting live feed</span>}
                      </span>
                    </div>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '10px', fontSize: '12px' }}>
                      <div>
                        <div style={{ fontWeight: 600, marginBottom: '3px', color: 'var(--pass)' }}>Why it scored this way</div>
                        {cr.evidence.length > 0 ? (
                          <ul style={{ margin: 0, paddingLeft: '16px' }}>
                            {cr.evidence.map((e, i) => <li key={i} class="sec-ink" style={{ marginBottom: '2px' }}>{e}</li>)}
                          </ul>
                        ) : (
                          <span class="muted">{cr.operationalNote || 'No internal evidence recorded for this criterion yet.'}</span>
                        )}
                      </div>
                      <div>
                        <div style={{ fontWeight: 600, marginBottom: '3px', color: 'var(--block)' }}>What needs work</div>
                        {cr.detractors.length > 0 ? (
                          <ul style={{ margin: 0, paddingLeft: '16px' }}>
                            {cr.detractors.map((d, i) => <li key={i} class="sec-ink" style={{ marginBottom: '2px' }}>{d}</li>)}
                          </ul>
                        ) : (
                          <span class="muted">No detractors flagged.</span>
                        )}
                      </div>
                      <div>
                        <div style={{ fontWeight: 600, marginBottom: '3px' }}>Next steps</div>
                        {cr.nextSteps.length > 0 ? (
                          <ul style={{ margin: 0, paddingLeft: '16px' }}>
                            {cr.nextSteps.map((n, i) => <li key={i} class="sec-ink" style={{ marginBottom: '2px' }}>{n}</li>)}
                          </ul>
                        ) : (
                          <span class="muted">Maintain current practice.</span>
                        )}
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
              <h3 class="panel-title" style={{ fontSize: '13px', margin: 0 }}>Open findings ({findingsCount})</h3>
              <a class="u-link" style={{ fontSize: '12px' }} href={findingsHref}>Open in Findings →</a>
            </div>
            {findings.length === 0 ? (
              <p class="muted" style={{ margin: 0, fontSize: '12px' }}>No open findings mapped to this habit.</p>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                {findings.slice(0, 6).map((f) => (
                  <div key={f.id} style={{ display: 'flex', alignItems: 'flex-start', gap: '8px', padding: '6px 8px', borderRadius: '4px', background: 'var(--bg-2)', fontSize: '12px' }}>
                    <SeverityBadge severity={f.severity} />
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                        <a class="u-link" style={{ fontWeight: 600 }} href={`/findings/${encodeURIComponent(f.id)}`}>{f.title}</a>
                        {!repoScope && <span class="badge tone-neutral" style={{ fontSize: '10px', padding: '0 5px' }}>{f.repo}</span>}
                        {f.effortLabel && <span class="muted" style={{ fontSize: '11px' }}>{f.effortLabel}</span>}
                      </div>
                      {f.whatToDo && <div class="muted" style={{ fontSize: '11.5px', marginTop: '2px' }}>{f.whatToDo}</div>}
                    </div>
                    {f.estimatedGain != null && <span class="num muted" style={{ whiteSpace: 'nowrap' }}>{formatDelta(f.estimatedGain)}</span>}
                  </div>
                ))}
              </div>
            )}
          </div>

          {habit.hasOperationalTrack && habit.operationalNote && (
            <div class="muted" style={{ fontSize: '12px', padding: '8px 10px', borderRadius: '4px', background: 'var(--bg-2)' }}>
              <strong>Operational track:</strong> {habit.operationalNote}{' '}
              <a class="u-link" href="/settings/integrations">Settings → Integrations</a>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
