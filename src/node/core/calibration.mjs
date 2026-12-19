/**
 * Realistic Strictness Calibration Curves & Achievable Planning Horizons.
 */

export const STRICTNESS_PRESETS = {
  'enterprise-strict': { exponent: 2.0, label: 'Enterprise Strict (Gartner AAA Scale)' },
  balanced: { exponent: 1.35, label: 'Balanced Team Standard' },
  lenient: { exponent: 1.0, label: 'Lenient / Raw Linear' }
};

export const HORIZON_PRESETS = {
  conservative: { label: 'Conservative (Lowest-First, 5 items)', maxStep: 0.5, maxCap: 8.0, maxItems: 5, strategy: 'lowest-first' },
  'next-step': { label: 'Next-Step Sprint (Balanced Leverage + Quick Wins, 8 items)', maxStep: 0.85, maxCap: 8.5, maxItems: 8, strategy: 'balanced-leverage' },
  quarterly: { label: 'Quarterly Roadmap (15 items)', maxStep: 1.35, maxCap: 9.0, maxItems: 15, strategy: 'balanced-leverage' },
  'aaa-north-star': { label: 'AAA Enterprise North Star (Full Vision)', maxStep: 3.5, maxCap: 10.0, maxItems: 40, strategy: 'full-roadmap' }
};

const r2 = (n) => Math.round(Number(n || 0) * 100) / 100;

export function applyStrictnessCalibration(score, strictness = 'enterprise-strict') {
  const s = Math.min(10.0, Math.max(1.0, Number(score || 1.0)));
  const exp = (STRICTNESS_PRESETS[strictness] || STRICTNESS_PRESETS['enterprise-strict']).exponent;
  if (exp === 1.0) return r2(s);
  return r2(1.0 + 9.0 * Math.pow((s - 1.0) / 9.0, exp));
}

export function prepareCalibratedEvaluation(rubricPack, probeResults, strictness = 'enterprise-strict') {
  const pack = structuredClone(rubricPack);
  for (const d of pack.disciplines || []) {
    for (const dom of d.domains || []) {
      for (const cat of dom.categories || []) {
        for (const cr of cat.criteria || []) {
          cr.minRequiredScore = applyStrictnessCalibration(cr.minRequiredScore ?? 5.0, strictness);
        }
      }
    }
  }
  const probes = structuredClone(probeResults || {});
  for (const res of Object.values(probes)) {
    if (!res || typeof res !== 'object' || typeof res.score !== 'number') continue;
    const rawSc = res.score;
    const calSc = applyStrictnessCalibration(rawSc, strictness);
    res.rawScore = r2(rawSc);
    res.score = calSc;
    const rem = r2(Math.max(0, 10 - calSc));
    for (const d of res.detractors || []) d.impactPoints = rem;
    const step = calSc < 8.5 ? r2(Math.min(0.85, Math.max(0.2, 8.5 - calSc))): rem;
    const tgt = r2(Math.min(10, calSc + step));
    for (const ns of res.nextSteps || []) {
      ns.expectedDelta = r2(Math.max(0, tgt - calSc));
      ns.targetScore = tgt;
    }
  }
  return { rubricPack: pack, probeResults: probes };
}

export function computeRealisticCriterionTarget(present, horizon = 'next-step') {
  const pres = r2(Math.min(10, Math.max(1, Number(present || 5))));
  const cfg = HORIZON_PRESETS[horizon] || HORIZON_PRESETS['next-step'];
  if (pres >= cfg.maxCap) return { futureScore: pres, potentialDelta: 0 };
  let step = cfg.maxStep;
  if ((horizon === 'conservative' || horizon === 'next-step') && pres >= 7.8) step = r2(step * 0.5);
  const fut = r2(Math.min(cfg.maxCap, pres + step));
  return { futureScore: fut, potentialDelta: r2(Math.max(0, fut - pres)) };
}

export function selectSprintCriteriaIds(flatCriteria = [], horizon = 'next-step') {
  const cfg = HORIZON_PRESETS[horizon] || HORIZON_PRESETS['next-step'];
  const cands = flatCriteria.filter((c) => Number(c.presentScore ?? c.score ?? 5) < cfg.maxCap);
  const rank = (c) => {
    const pres = Number(c.presentScore ?? c.score ?? 5);
    const wt = Math.max(1, Number(c.weight ?? 1));
    const failB = c.isGatekeeper && c.gatekeeperPassed === false ? 3.5: 0;
    const quickB = pres >= 5.0 && pres <= 7.4 ? 1.2: 0;
    return cfg.strategy === 'lowest-first' ? (c.isGatekeeper && c.gatekeeperPassed === false ? 100 - pres: 50 - pres + wt * 0.01): (failB + (10 - pres) * wt + quickB);
  };
  return new Set([...cands].sort((a, b) => rank(b) - rank(a)).slice(0, cfg.maxItems).map((c) => c.id));
}
