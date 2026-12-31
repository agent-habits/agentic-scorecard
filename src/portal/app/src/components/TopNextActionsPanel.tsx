import type { JSX } from 'preact';
import { useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import type { FindingCollector } from '../api/platform-client';
import type { Finding, TopNextAction, TopNextActionsSummary } from '../api/types';
import { formatDelta } from '../lib/format';
import { effortTone, formatEffortTier, formatValueBand, valueTone } from '../lib/findings-helpers';
import { FindingsCollectorsView } from './FindingsCollectorsView';

export function TopNextActionsPanel({
  data,
  fallback,
  topCollectors,
  topActionCollectors,
  onMutated,
}: {
  data?: TopNextActionsSummary;
  fallback?: Finding[];
  topCollectors?: FindingCollector[];
  topActionCollectors?: FindingCollector[];
  onMutated?: () => void;
}): JSX.Element {
  const loc = useLocation();
  const [aggregate, setAggregate] = useState(true);
  const [mode, setMode] = useState<'by_rule' | 'by_action'>('by_rule');

  const items: TopNextAction[] = data?.items ?? (fallback ?? []).slice(0, 10).map((f, i) => ({ ...f, rank: i + 1 }));
  const hiddenCount = data?.hiddenLowOrTrivialCount ?? 0;
  const highTotal = data?.highValueTotal ?? items.length;
  const totalOpen = data?.totalOpen ?? items.length;
  const activeCollectors = mode === 'by_action' ? (topActionCollectors ?? []) : (topCollectors ?? []);
  const showAggregated = aggregate && activeCollectors.length > 0;
  const findingsHref = showAggregated
    ? `/findings?aggregate=1&groupBy=${mode}&sort=roi&hideTrivial=1`
    : '/findings?aggregate=0&sort=roi&hideTrivial=1';

  return (
    <div class="panel">
      <div class="panel-hdr" style={{ alignItems: 'flex-start', gap: '12px', flexWrap: 'wrap' }}>
        <div>
          <h2 class="panel-title">Top 10 things to do next</h2>
          <p class="muted" style={{ margin: '2px 0 0', fontSize: '12px' }}>
            {showAggregated
              ? `Aggregated by ${mode === 'by_action' ? 'specific fix action' : 'same finding/rule'} across repos & components so one fix highlights its full score leverage.`
              : 'Ranked by reward-to-effort ROI and diversified across repos & rules.'}
            {hiddenCount > 0 ? ` ${hiddenCount} low-value / trivial item${hiddenCount === 1 ? '' : 's'} automatically hidden` : ''}
            {data ? ` (${highTotal} high-value of ${totalOpen} open).` : ''}
          </p>
        </div>
        <div style={{ display: 'flex', gap: '8px', alignItems: 'center', flexWrap: 'wrap' }}>
          <label style={{ display: 'inline-flex', alignItems: 'center', gap: '5px', fontSize: '12px', cursor: 'pointer', color: 'var(--ink-2)' }}>
            <input type="checkbox" checked={aggregate} onChange={(e) => setAggregate((e.target as HTMLInputElement).checked)} />
            <span>Aggregate findings</span>
          </label>
          {aggregate && (
            <div style={{ display: 'inline-flex', border: '1px solid var(--border)', borderRadius: '5px', overflow: 'hidden' }}>
              <button
                type="button"
                class={`btn sm ${mode === 'by_rule' ? 'primary' : 'ghost'}`}
                style={{ border: 'none', borderRadius: 0, padding: '2px 8px', fontSize: '11px' }}
                onClick={() => setMode('by_rule')}
              >
                Same finding
              </button>
              <button
                type="button"
                class={`btn sm ${mode === 'by_action' ? 'primary' : 'ghost'}`}
                style={{ border: 'none', borderRadius: 0, padding: '2px 8px', fontSize: '11px' }}
                onClick={() => setMode('by_action')}
              >
                Specific fix action
              </button>
            </div>
          )}
          <a class="u-link" style={{ fontSize: '12.5px', whiteSpace: 'nowrap' }} href={findingsHref}>
            View all →
          </a>
        </div>
      </div>

      {showAggregated ? (
        <FindingsCollectorsView
          collectors={activeCollectors.slice(0, 10)}
          compact
          onInspectMember={(m) => loc.route(`/findings/${encodeURIComponent(m.id)}`)}
          onMutated={onMutated}
        />
      ) : items.length === 0 ? (
        <p class="muted" style={{ margin: 0 }}>No high-value open actions found across tracked repositories.</p>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column' }}>
          {items.map((item, idx) => {
            const headline = item.plainSummary?.headline || item.title;
            const actionHint = item.plainSummary?.whatToDo || item.remediation;
            const extraRepos = (item.affectedRepoCount ?? 1) - 1;
            return (
              <div
                key={item.id}
                style={{
                  display: 'grid',
                  gridTemplateColumns: '32px minmax(0, 1fr) auto',
                  gap: '12px',
                  alignItems: 'center',
                  padding: '10px 4px',
                  borderTop: idx === 0 ? 'none' : '1px solid var(--border)',
                }}
              >
                <span class="num muted" style={{ fontSize: '12px', fontWeight: 600, textAlign: 'center', padding: '3px 0', borderRadius: '4px', background: 'var(--bg-2)' }}>
                  #{item.rank}
                </span>
                <div style={{ minWidth: 0 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                    <a class="u-link" style={{ fontWeight: 600, fontSize: '13.5px', lineHeight: 1.3 }} href={`/findings/${encodeURIComponent(item.id)}`}>
                      {headline}
                    </a>
                    <span class="badge tone-neutral" style={{ fontSize: '11px', padding: '1px 6px' }} title={`Repository: ${item.repo}`}>
                      {item.repo}
                    </span>
                    {extraRepos > 0 && (
                      <span class="badge tone-advisory" style={{ fontSize: '10.5px', padding: '1px 6px' }}>
                        +{extraRepos} repo{extraRepos === 1 ? '' : 's'}
                      </span>
                    )}
                  </div>
                  {actionHint && (
                    <div class="muted" style={{ fontSize: '12px', marginTop: '2px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={actionHint}>
                      {actionHint}
                    </div>
                  )}
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'nowrap', justifyContent: 'flex-end' }}>
                  <span class={`badge tone-${valueTone(item.valueBand)}`} title={item.valueRationale || ''}>
                    {item.valueLabel || formatValueBand(item.valueBand)}
                  </span>
                  {item.roiScore != null && (
                    <span class="num muted" style={{ fontSize: '11.5px', minWidth: '56px', textAlign: 'right', whiteSpace: 'nowrap' }}>
                      ROI {item.roiScore.toFixed(1)}×
                    </span>
                  )}
                  <span class={`badge tone-${effortTone(item.effortTier)}`}>
                    {item.effortLabel || formatEffortTier(item.effortTier, item.effort)}
                  </span>
                  <span class="num" style={{ fontSize: '11.5px', minWidth: '92px', textAlign: 'right', whiteSpace: 'nowrap' }}>
                    {item.scoreDelta ? `Δ +${item.scoreDelta.toFixed(2)}` : '—'}
                    <span class="muted"> · {formatDelta(item.estimatedGain)}</span>
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
