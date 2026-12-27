import type { JSX } from 'preact';
import { formatDelta, formatScore } from '../lib/format';
import { scoreBand } from '../lib/verdict';

export function ScoreMeter({
  score,
  threshold = 6.5,
  delta,
  size = 'md',
}: {
  score: number | null | undefined;
  threshold?: number;
  delta?: number | null;
  size?: 'sm' | 'md' | 'lg';
}): JSX.Element {
  const band = scoreBand(score, threshold);
  const pct = score === null || score === undefined ? 0 : Math.max(0, Math.min(100, (score / 10) * 100));
  const tickPct = Math.max(0, Math.min(100, (threshold / 10) * 100));
  return (
    <span class={`meter ${size}`} title={`Threshold: ${threshold.toFixed(2)} / 10`}>
      <span class="meter-track" role="meter" aria-valuemin={0} aria-valuemax={10} aria-valuenow={score ?? undefined}>
        {score !== null && score !== undefined && <span class={`meter-fill tone-${band}`} style={{ width: `${pct}%`, display: 'block' }} />}
        <span class="meter-tick" style={{ left: `${tickPct}%` }} aria-hidden="true" />
      </span>
      <span class="num">{formatScore(score)}</span>
      {delta !== null && delta !== undefined && <span class="delta-chip num">{formatDelta(delta)}</span>}
    </span>
  );
}
