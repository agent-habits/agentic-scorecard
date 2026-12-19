/**
 * SDLC Stage, Maturity & Risk-Weighted Next-Step Prioritization Engine.
 *
 * Ranks Next-Step engineering directives across:
 *   1. Raw Score Enhancement Delta (`expectedDelta`)
 *   2. Discipline Weight (`disciplineWeight`)
 *   3. Gatekeeper Urgency (`isGatekeeper` & `gatekeeperPassed`)
 *   4. Risk Category Multipliers (Security/Safety > Reliability > Core Architecture/Testing > UX/Product > Polish)
 *   5. SDLC Stage Alignment (`inception`, `development`, `hardening`, `production`, `evolution`)
 *   6. Sub-MSP Maturity Deficit Boost (lifting `< 5.0` criteria to baseline maturity first)
 */

function round2(n) {
  return Math.round(n * 100) / 100;
}

export const RISK_CATEGORY_WEIGHTS = {
  security: 2.0,
  reliability: 1.6,
  architecture: 1.4,
  testing: 1.4,
  product: 1.2,
  ux: 1.2,
  efficiency: 1.1,
  polish: 1.0
};

export const SDLC_STAGE_MULTIPLIERS = {
  inception: { architecture: 1.5, product: 1.4, security: 1.3, testing: 1.2, reliability: 1.1, ux: 1.1, efficiency: 0.9, polish: 0.8 },
  development: { architecture: 1.4, testing: 1.4, product: 1.3, ux: 1.25, security: 1.3, reliability: 1.2, efficiency: 1.0, polish: 1.0 },
  hardening: { security: 1.8, reliability: 1.6, testing: 1.5, efficiency: 1.3, ux: 1.2, architecture: 1.2, product: 1.1, polish: 1.1 },
  production: { security: 2.0, reliability: 1.8, efficiency: 1.5, testing: 1.4, ux: 1.3, product: 1.2, architecture: 1.2, polish: 1.1 },
  evolution: { architecture: 1.4, efficiency: 1.4, product: 1.3, security: 1.5, reliability: 1.4, testing: 1.3, ux: 1.3, polish: 1.2 }
};

export function inferRiskCategory(criterionId = '', disciplineId = '') {
  const key = `${disciplineId}.${criterionId}`.toLowerCase();
  if (key.includes('sec') || key.includes('boundary') || key.includes('safety')) return 'security';
  if (key.includes('rel') || key.includes('obs') || key.includes('trend') || key.includes('drift')) return 'reliability';
  if (key.includes('qual') || key.includes('test') || key.includes('math')) return 'testing';
  if (key.includes('eng') || key.includes('solid') || key.includes('schema')) return 'architecture';
  if (key.includes('fin') || key.includes('econ') || key.includes('footprint')) return 'efficiency';
  if (key.includes('ux') || key.includes('vis') || key.includes('dx')) return 'ux';
  if (key.includes('prod') || key.includes('habit') || key.includes('cs')) return 'product';
  return 'polish';
}

export function assessRepositoryMaturity(summary, allCriteria = []) {
  const score = summary.finalScore;
  const minCritScore = allCriteria.reduce((min, c) => Math.min(min, c.score), 10.0);

  if (!summary.gatekeepersPassed || score < 5.0 || minCritScore < 4.0) {
    return {
      level: 1,
      label: 'Level 1: Ad-Hoc / Prototype',
      recommendedSdlcStage: 'inception',
      focus: 'Resolve failing Gatekeepers and bring all criteria to >= 5.0 MSP baseline.'
    };
  }
  if (score < 7.0 || minCritScore < 5.5) {
    return {
      level: 2,
      label: 'Level 2: Managed MSP Baseline',
      recommendedSdlcStage: 'development',
      focus: 'Strengthen automated test coverage, modularity, and core domain structure.'
    };
  }
  if (score < 8.5) {
    return {
      level: 3,
      label: 'Level 3: Defined & Verified System',
      recommendedSdlcStage: 'hardening',
      focus: 'Harden security boundaries, longitudinal trend tracking, and multi-device UX.'
    };
  }
  if (score < 9.5) {
    return {
      level: 4,
      label: 'Level 4: Quantitatively Governed Production',
      recommendedSdlcStage: 'production',
      focus: 'Optimize FinOps efficiency, adversarial justification rigor, and community onboarding.'
    };
  }
  return {
    level: 5,
    label: 'Level 5: Optimizing & Self-Governing Exemplar',
    recommendedSdlcStage: 'evolution',
    focus: 'Maintain zero-detractor S-Tier discipline and expand cross-domain rubric packs.'
  };
}

/**
 * Prioritizes all Next-Step directives using the multi-factor SDLC & Risk formula.
 */
export function prioritizeNextSteps(nextSteps = [], criteriaMap = new Map(), options = {}) {
  const sdlcStage = options.sdlcStage || 'development';
  const stageMultipliers = SDLC_STAGE_MULTIPLIERS[sdlcStage] || SDLC_STAGE_MULTIPLIERS.development;

  const enriched = nextSteps.map((step) => {
    const crit = criteriaMap.get(step.criterionId) || {
      score: 6.0,
      weight: 1.0,
      disciplineWeight: 1.0,
      isGatekeeper: false,
      gatekeeperPassed: true
    };

    const baseDelta = Math.max(0.1, Number(step.expectedDelta) || 0.5);
    const discWeight = Number(crit.disciplineWeight) || 1.0;
    const riskCategory = step.riskCategory || inferRiskCategory(step.criterionId, step.disciplineId);
    const riskMultiplier = RISK_CATEGORY_WEIGHTS[riskCategory] || 1.0;
    const sdlcMultiplier = stageMultipliers[riskCategory] || 1.0;

    let gatekeeperMultiplier = 1.0;
    if (crit.isGatekeeper && !crit.gatekeeperPassed) {
      gatekeeperMultiplier = 2.5;
    } else if (crit.isGatekeeper && crit.score < 9.5) {
      gatekeeperMultiplier = 1.35;
    }

    let maturityDeficitMultiplier = 1.0;
    if (crit.score < 5.0) {
      maturityDeficitMultiplier = 1.75; // Sub-MSP bottleneck
    } else if (crit.score < 7.0) {
      maturityDeficitMultiplier = 1.3;
    }

    const priorityIndex = round2(
      baseDelta *
        discWeight *
        gatekeeperMultiplier *
        riskMultiplier *
        sdlcMultiplier *
        maturityDeficitMultiplier
    );

    let horizon = 'Horizon 2: Current SDLC Sprint';
    if ((crit.isGatekeeper && !crit.gatekeeperPassed) || riskCategory === 'security' && crit.score < 8.0 || crit.score < 5.0) {
      horizon = 'Horizon 1: Immediate Blocker / Safety & MSP Foundation';
    } else if (crit.score >= 8.0) {
      horizon = 'Horizon 3: Maturity & AAA Polish';
    }

    return {
      ...step,
      currentScore: crit.score,
      isGatekeeper: Boolean(crit.isGatekeeper),
      riskCategory,
      sdlcStage,
      horizon,
      priorityIndex
    };
  });

  return enriched.sort((a, b) => b.priorityIndex - a.priorityIndex);
}
