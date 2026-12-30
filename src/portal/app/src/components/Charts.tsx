import type { JSX } from 'preact';
import { cleanDisplayTitle, formatScore } from '../lib/format';
import { scoreBand } from '../lib/verdict';

export function Sparkline({
  scores,
  threshold = 6.5,
  width = 88,
  height = 24,
}: {
  scores: number[];
  threshold?: number;
  width?: number;
  height?: number;
}): JSX.Element {
  if (!scores || scores.length === 0) {
    return <span class="muted mono" style={{ fontSize: '12px' }}>—</span>;
  }
  const pad = 3;
  const minVal = Math.min(4, threshold - 1, ...scores);
  const maxVal = Math.max(9.5, threshold + 1.5, ...scores);
  const span = Math.max(1, maxVal - minVal);
  const xFor = (i: number) => (scores.length === 1 ? width / 2 : pad + (i / (scores.length - 1)) * (width - pad * 2));
  const yFor = (v: number) => height - pad - ((v - minVal) / span) * (height - pad * 2);
  const points = scores.map((v, i) => `${xFor(i).toFixed(1)},${yFor(v).toFixed(1)}`).join(' ');
  const thrY = yFor(threshold);
  const last = scores[scores.length - 1];
  const band = scoreBand(last, threshold);
  const strokeColor = band === 'pass' ? 'var(--pass)' : band === 'hold' ? 'var(--hold)' : 'var(--block)';

  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} class="sparkline" role="img" aria-label={`Trend from ${scores[0].toFixed(2)} to ${last.toFixed(2)}`}>
      <title>{`Score trend (${scores.length} run${scores.length === 1 ? '' : 's'}): ${scores.map((s) => s.toFixed(2)).join(' → ')}`}</title>
      <line x1={pad} x2={width - pad} y1={thrY} y2={thrY} stroke="var(--rule-strong)" stroke-dasharray="2,2" stroke-width="1" />
      {scores.length > 1 && <polyline points={points} fill="none" stroke={strokeColor} stroke-width="1.6" stroke-linejoin="round" />}
      <circle cx={xFor(scores.length - 1)} cy={yFor(last)} r="2.6" fill={strokeColor} />
    </svg>
  );
}

export interface HeatmapRow {
  repoName: string;
  disciplines: Record<string, number>;
}

export function formatDisciplineShort(id: string): string {
  return cleanDisplayTitle(id).replace(/-/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
}

export function Heatmap({
  rows,
  thresholds = {},
  defaultThreshold = 6.5,
}: {
  rows: HeatmapRow[];
  thresholds?: Record<string, number>;
  defaultThreshold?: number;
}): JSX.Element {
  const discIds = Array.from(new Set(rows.flatMap((r) => Object.keys(r.disciplines || {})))).sort();
  if (rows.length === 0 || discIds.length === 0) {
    return <p class="muted" style={{ margin: 0 }}>No discipline heatmap data available yet.</p>;
  }

  return (
    <div>
      <div class="table-wrap">
        <table class="heatmap-table">
          <thead>
            <tr>
              <th>Discipline</th>
              {rows.map((r) => <th key={r.repoName} style={{ textAlign: 'center' }}>{r.repoName}</th>)}
            </tr>
          </thead>
          <tbody>
            {discIds.map((did) => (
              <tr key={did}>
                <td>{formatDisciplineShort(did)}</td>
                {rows.map((r) => {
                  const sc = r.disciplines?.[did];
                  const thr = thresholds[r.repoName] ?? defaultThreshold;
                  const band = scoreBand(sc, thr);
                  const href = `/repos/${encodeURIComponent(r.repoName)}/scorecard?discipline=${encodeURIComponent(did)}`;
                  return (
                    <td key={r.repoName} class="heatmap-cell-td">
                      <a href={href} class={`heatmap-cell tone-${band}`} title={`${r.repoName} · ${did}: ${formatScore(sc)} / 10`}>
                        {formatScore(sc)}
                      </a>
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div class="heatmap-legend">
        <span class="badge tone-pass">Pass (&ge; threshold + 0.5)</span>
        <span class="badge tone-hold">Hold (near threshold)</span>
        <span class="badge tone-block">Block (&lt; threshold)</span>
        <span class="badge tone-neutral">Not scored</span>
      </div>
    </div>
  );
}

export interface AnchorLevel {
  level: number;
  label: string;
}

export function buildAnchorLevels(anchors: Record<string, unknown> | null | undefined): AnchorLevel[] {
  const map: Array<[number, string, string]> = [
    [2, 'low', 'Low baseline'],
    [4, 'msp', 'Minimum viable'],
    [6, 'benchmark', 'Solid benchmark'],
    [8, 'high', 'High maturity'],
    [10, 'aaa', 'Best in class'],
  ];
  return map.map(([level, key, fallback]) => ({
    level,
    label: String(anchors?.[key] ?? fallback),
  }));
}

export function AnchorLadder({
  score,
  anchors,
}: {
  score: number | null | undefined;
  anchors?: Record<string, unknown> | null;
}): JSX.Element {
  const levels = buildAnchorLevels(anchors);
  const curr = score ?? 0;
  const nextTarget = levels.find((l) => l.level > curr)?.level ?? 10;

  return (
    <ol class="anchor-ladder" aria-label="Rubric anchor ladder">
      {levels.map((item) => {
        const reached = score !== null && score !== undefined && curr >= item.level;
        const isNext = item.level === nextTarget && (!reached || curr < 10);
        return (
          <li key={item.level} class={`anchor-row${reached ? ' reached' : ''}${isNext ? ' is-next' : ''}`}>
            <span class="anchor-num num">{item.level}</span>
            <span class="anchor-text">{item.label}</span>
            {isNext && <span class="badge tone-advisory">Next target</span>}
            {reached && !isNext && <span class="badge tone-pass">Reached</span>}
          </li>
        );
      })}
    </ol>
  );
}
