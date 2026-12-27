import type { VerdictKey } from './verdict';

export function buildScanCliCommand(opts: {
  profile: string;
  mode: string;
  scanStrategy?: string;
  maxBatches?: string | number;
}): string {
  const parts = ['python scorecard.py --target .', `--profile ${opts.profile || 'comprehensive'}`];
  if (opts.mode === 'live-ollama') {
    parts.push('--llm-live');
    if (opts.maxBatches !== undefined && String(opts.maxBatches).trim() !== '') {
      parts.push(`--max-batches ${opts.maxBatches}`);
    }
  } else {
    parts.push('--feedback-report');
  }
  if (opts.scanStrategy && opts.scanStrategy !== 'dual-cross') {
    parts.push(`--scan-strategy ${opts.scanStrategy}`);
  }
  return parts.join(' ');
}

export function buildGateCliCommand(opts: { baseBranch?: string; minScore?: number }): string {
  const base = (opts.baseBranch || 'main').trim() || 'main';
  const min = Number.isFinite(opts.minScore) ? Number(opts.minScore).toFixed(1) : '6.5';
  return `python scorecard.py --target . --pr-gate --base-branch ${base} --min-score ${min} --check`;
}

export function mapGateVerdictKey(verdict: string | null | undefined): VerdictKey {
  const v = String(verdict ?? '').toUpperCase();
  if (v.includes('BLOCK')) return 'block';
  if (v.includes('HOLD')) return 'hold';
  if (v.includes('ADVISORY')) return 'pass_advisory';
  if (v.includes('PASS')) return 'pass';
  return 'not_scanned';
}
