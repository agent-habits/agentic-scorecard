/** Canonical verdict & threshold-relative score-band helpers (mirrors Python `verdicts.py`). */

export type VerdictKey = 'pass' | 'pass_advisory' | 'hold' | 'block' | 'not_scanned' | 'stale';
export type ScoreBand = 'pass' | 'hold' | 'block' | 'not_scanned';
export type VerdictTone = 'pass' | 'advisory' | 'hold' | 'block' | 'neutral';

export interface NormalizedVerdict {
  verdict: VerdictKey;
  label: string;
  band: ScoreBand;
  tone: VerdictTone;
  score: number | null;
  threshold: number;
  reasons: string[];
  isStale: boolean;
}

export const VERDICT_LABELS: Record<VerdictKey, string> = {
  pass: 'Pass',
  pass_advisory: 'Pass · advisory',
  hold: 'Hold',
  block: 'Block',
  not_scanned: 'Not scanned',
  stale: 'Stale',
};

export const VERDICT_TONES: Record<VerdictKey, VerdictTone> = {
  pass: 'pass',
  pass_advisory: 'advisory',
  hold: 'hold',
  block: 'block',
  not_scanned: 'neutral',
  stale: 'neutral',
};

export function scoreBand(score: number | null | undefined, threshold = 6.5): ScoreBand {
  if (score === null || score === undefined || Number.isNaN(score)) return 'not_scanned';
  if (score < threshold) return 'block';
  if (score < threshold + 0.5) return 'hold';
  return 'pass';
}

export interface VerdictSummaryInput {
  finalScore?: number | null;
  gatekeepersPassed?: boolean;
  failedGatekeepers?: unknown[];
  gateAction?: string;
  adversarialAuditPassed?: boolean;
  adversarialChallengesCount?: number;
}

export function normalizeVerdict(
  summary: VerdictSummaryInput | null | undefined,
  opts: { lastScannedAt?: string | null; minScore?: number; staleDays?: number; regressionBlocked?: boolean; nowMs?: number } = {},
): NormalizedVerdict {
  const threshold = Number((opts.minScore ?? 6.5).toFixed(2));
  const staleDays = opts.staleDays ?? 14;
  if (!summary || summary.finalScore === null || summary.finalScore === undefined) {
    return {
      verdict: 'not_scanned',
      label: VERDICT_LABELS.not_scanned,
      band: 'not_scanned',
      tone: VERDICT_TONES.not_scanned,
      score: null,
      threshold,
      reasons: ['No saved evaluation run found for this repository.'],
      isStale: false,
    };
  }
  const score = Number(summary.finalScore.toFixed(2));
  const band = scoreBand(score, threshold);
  const nowMs = opts.nowMs ?? Date.now();
  const scannedMs = opts.lastScannedAt ? Date.parse(opts.lastScannedAt) : Number.NaN;
  const isStale = Number.isFinite(scannedMs) && nowMs - scannedMs > staleDays * 86400 * 1000;

  const failedGks = summary.failedGatekeepers ?? [];
  const gkPassed = summary.gatekeepersPassed ?? failedGks.length === 0;
  const action = String(summary.gateAction ?? '').toUpperCase();
  const reasons: string[] = [];

  let isBlock = false;
  let isHold = false;
  if (!gkPassed || failedGks.length > 0) {
    isBlock = true;
    reasons.push(`Failed ${Math.max(1, failedGks.length)} required check(s).`);
  }
  if (opts.regressionBlocked || action.includes('BLOCK')) {
    isBlock = true;
    reasons.push('Blocking regression or gate policy violation detected.');
  }
  if (score < threshold) {
    isBlock = true;
    reasons.push(`Score ${score.toFixed(2)} is below minimum threshold ${threshold.toFixed(2)}.`);
  } else if (band === 'hold' || action.includes('HOLD')) {
    isHold = true;
    reasons.push(
      band === 'hold'
        ? `Score ${score.toFixed(2)} is within hold margin (${threshold.toFixed(2)}–${(threshold + 0.5).toFixed(2)}).`
        : 'Saved run gate action is HOLD (remediation plan required).',
    );
  }
  const advisory = action.includes('ADVISORY') || summary.adversarialAuditPassed === false;
  if (isStale) reasons.push(`Latest saved run is older than ${staleDays} days.`);

  let verdict: VerdictKey = 'pass';
  if (isBlock) verdict = 'block';
  else if (isStale) verdict = 'stale';
  else if (isHold) verdict = 'hold';
  else if (advisory) {
    verdict = 'pass_advisory';
    reasons.push('Run passed with advisory items to review.');
  } else {
    reasons.push(`Score ${score.toFixed(2)} meets threshold ${threshold.toFixed(2)} with all required checks passing.`);
  }

  return { verdict, label: VERDICT_LABELS[verdict], band, tone: VERDICT_TONES[verdict], score, threshold, reasons, isStale };
}
