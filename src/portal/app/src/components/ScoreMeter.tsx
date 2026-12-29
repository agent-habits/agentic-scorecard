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
  const hasScore = score !== null && score !== undefined && !Number.isNaN(score);
  const band = scoreBand(score, threshold);
  const pct = !hasScore ? 0 : Math.max(0, Math.min(100, (score / 10) * 100));
  const tickPct = Math.max(0, Math.min(100, (threshold / 10) * 100));
  const meterLabel = hasScore ? `Score ${score.toFixed(2)} out of 10, threshold ${threshold.toFixed(2)}` : `Not scanned, threshold ${threshold.toFixed(2)}`;
  return (
    <span class={`meter ${size}`} title={`Threshold: ${threshold.toFixed(2)} / 10`}>
      <span
        class="meter-track"
        role={hasScore ? 'meter' : undefined}
        aria-label={hasScore ? meterLabel : undefined}
        aria-hidden={hasScore ? undefined : true}
        aria-valuemin={hasScore ? 0 : undefined}
        aria-valuemax={hasScore ? 10 : undefined}
        aria-valuenow={hasScore ? score : undefined}
      >
        {hasScore && <span class={`meter-fill tone-${band}`} style={{ width: `${pct}%`, display: 'block' }} />}
        <span class="meter-tick" style={{ left: `${tickPct}%` }} aria-hidden="true" />
      </span>
      <span class="num">{formatScore(score)}</span>
      {delta !== null && delta !== undefined && <span class="delta-chip num">{formatDelta(delta)}</span>}
    </span>
  );
}
