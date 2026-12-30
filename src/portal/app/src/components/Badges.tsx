import type { JSX } from 'preact';
import type { VerdictKey, VerdictTone } from '../lib/verdict';
import { VERDICT_LABELS, VERDICT_TONES } from '../lib/verdict';

function StatusIcon({ tone, size = 13 }: { tone: VerdictTone; size?: number }): JSX.Element {
  const common = { width: size, height: size, viewBox: '0 0 16 16', fill: 'none', stroke: 'currentColor', 'stroke-width': 1.7, 'aria-hidden': true };
  if (tone === 'pass') return <svg {...common}><path d="M3 8.5l3 3 7-7" stroke-linecap="round" stroke-linejoin="round" /></svg>;
  if (tone === 'advisory') return <svg {...common}><circle cx="8" cy="8" r="6" /><path d="M8 7.5v3.5M8 5h.01" stroke-linecap="round" /></svg>;
  if (tone === 'hold') return <svg {...common}><circle cx="8" cy="8" r="6" /><path d="M6.5 5.8v4.4M9.5 5.8v4.4" stroke-linecap="round" /></svg>;
  if (tone === 'block') return <svg {...common}><polygon points="5.2,2 10.8,2 14,5.2 14,10.8 10.8,14 5.2,14 2,10.8 2,5.2" /><path d="M8 5.2v3.4M8 11h.01" stroke-linecap="round" /></svg>;
  return <svg {...common}><circle cx="8" cy="8" r="6" /><path d="M5.5 8h5" stroke-linecap="round" /></svg>;
}

export function VerdictBadge({ verdict, label }: { verdict: VerdictKey; label?: string }): JSX.Element {
  const tone = VERDICT_TONES[verdict] ?? 'neutral';
  return (
    <span class={`badge tone-${tone}`} data-verdict={verdict}>
      <StatusIcon tone={tone} />
      <span>{label ?? VERDICT_LABELS[verdict] ?? verdict}</span>
    </span>
  );
}

const SEV_TONE: Record<string, VerdictTone> = {
  critical: 'block',
  high: 'block',
  medium: 'hold',
  low: 'advisory',
  info: 'neutral',
};

export function SeverityBadge({ severity }: { severity: string }): JSX.Element {
  const tone = SEV_TONE[severity] ?? 'neutral';
  const text = severity.charAt(0).toUpperCase() + severity.slice(1);
  return (
    <span class={`badge tone-${tone}`} data-severity={severity}>
      <StatusIcon tone={tone} size={12} />
      <span>{text}</span>
    </span>
  );
}

export function StatusBadge({ status }: { status: string }): JSX.Element {
  const labels: Record<string, string> = { not_applicable: 'N/A', in_progress: 'In progress', accepted_risk: 'Accepted risk' };
  const label = labels[status] ?? status.replace(/_/g, ' ').replace(/^\w/, (c) => c.toUpperCase());
  const tone: VerdictTone = status === 'open' ? 'hold' : status === 'in_progress' ? 'advisory' : (status === 'fixed' || status === 'resolved') ? 'pass' : 'neutral';
  return <span class={`badge tone-${tone}`} data-status={status}>{label}</span>;
}

export function PostureBadge({ status, label, tone }: { status: string; label: string; tone: string }): JSX.Element {
  const safeTone: VerdictTone = tone === 'pass' || tone === 'advisory' || tone === 'hold' || tone === 'block' ? tone : 'neutral';
  return (
    <span class={`badge tone-${safeTone}`} data-posture={status}>
      <StatusIcon tone={safeTone} size={12} />
      <span>{label}</span>
    </span>
  );
}
