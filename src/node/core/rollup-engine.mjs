/**
 * 4-Level Hierarchical Rollup Engine.
 *
 * Deterministically rolls up scores from:
 *   Level 4: Criterion (1.00 - 10.00) + Adversarial Meta-Scoring Justification Audit
 *   -> Level 3: Category (weighted average of Criteria)
 *   -> Level 2: Domain (weighted average of Categories)
 *   -> Level 1: Discipline (weighted average of Domains)
 *   -> Level 0: Repository Master Score + SDLC Maturity & Risk-Weighted Next Steps
 */

import { FRAMEWORK_VERSION } from './version.mjs';
import { auditCriterionEvaluation } from './adversarial-auditor.mjs';
import { assessRepositoryMaturity, prioritizeNextSteps } from './prioritization-engine.mjs';
import { computeVersionProvenance } from './version-migration-engine.mjs';

function round2(num) {
  return Math.round(num * 100) / 100;
}

function round1(num) {
  return Math.round(num * 10) / 10;
}

function clampScore(score) {
  return Math.max(1.0, Math.min(10.0, score));
}

function computeWeightedAverage(items) {
  let weightedSum = 0;
  let totalWeight = 0;
  for (const item of items) {
    const w = typeof item.weight === 'number' && item.weight > 0 ? item.weight: 1.0;
    weightedSum += item.score * w;
    totalWeight += w;
  }
  if (totalWeight === 0) return 1.0;
  return round2(weightedSum / totalWeight);
}

export function classifyTier(score, tierThresholds = []) {
  for (const t of tierThresholds) {
    if (score >= t.minScore && score <= t.maxScore + 0.001) {
      return {
        tier: t.tier,
        tierLabel: t.label,
        gateAction: t.gateAction
      };
    }
  }
  if (score >= 9.0) {
    return { tier: 'S', tierLabel: 'S-Tier (Exemplar)', gateAction: 'PASS (Auto-Merge Eligible)' };
  }
  if (score >= 8.0) {
    return { tier: 'A', tierLabel: 'A-Tier (Production Grade)', gateAction: 'PASS (Auto-Merge Eligible)' };
  }
  if (score >= 7.0) {
    return { tier: 'B', tierLabel: 'B-Tier (Release Candidate)', gateAction: 'PASS WITH ADVISORY' };
  }
  if (score >= 5.5) {
    return { tier: 'C', tierLabel: 'C-Tier (MSP / Technical Debt)', gateAction: 'HOLD (Requires Remediation Plan)' };
  }
  return { tier: 'D', tierLabel: 'D-Tier (Deficient / Broken)', gateAction: 'BLOCKED (Escalated to Human)' };
}

/**
 * Evaluates and rolls up an entire 4-level Rubric Pack given a map of criterion evaluations.
 *
 * @param {object} rubricPack - The validated 4-level rubric pack.
 * @param {Record<string, object>} criterionResults - Map of criterionId -> { score, maxCeiling?, evidence, detractors, nextSteps }
 * @param {object} options - { targetRepo, penalties, timestamp, enforceAdversarialCaps, sdlcStage }
 */
export function evaluateAndRollup(rubricPack, criterionResults = {}, options = {}) {
  const failedGatekeepers = [];
  const allDetractors = [];
  const allNextSteps = [];
  const allCriteriaList = [];
  const criteriaMetaMap = new Map();
  const adversarialChallenges = [];

  let totalDisciplines = 0;
  let totalDomains = 0;
  let totalCategories = 0;
  let totalCriteria = 0;

  const evaluatedDisciplines = [];

  for (const disc of rubricPack.disciplines) {
    totalDisciplines++;
    const evaluatedDomains = [];

    for (const dom of disc.domains) {
      totalDomains++;
      const evaluatedCategories = [];

      for (const cat of dom.categories) {
        totalCategories++;
        const evaluatedCriteria = [];

        for (const crit of cat.criteria) {
          totalCriteria++;
          const rawEval = criterionResults[crit.id] || {
            score: 5.0,
            evidence: [`Default 5.0/10 MSP baseline for '${crit.id}' defined in ${crit.sourceDoc || 'rubric'} (probe '${crit.probeId || 'unhooked'}').`],
            detractors: [{ severity: 'minor', issue: `Custom or unhooked criterion '${crit.id}' lacks a registered automated probe hook; baseline MSP 5.0 assigned.`, impactPoints: 5.0 }],
            nextSteps: [{ action: `Register custom probe hook '${crit.probeId}' for '${crit.id}'.`, expectedDelta: 2.0, targetScore: 7.0 }]
          };

          const advAudit = auditCriterionEvaluation(crit, rawEval);
          if (!advAudit.passedAudit) {
            adversarialChallenges.push({
              criterionId: crit.id,
              criterionTitle: crit.title,
              claimedScore: advAudit.claimedScore,
              recommendedScore: advAudit.recommendedScore,
              evidenceStrength: advAudit.evidenceStrength,
              challenges: advAudit.challenges
            });
          }

          const rawScore = clampScore(Number(rawEval.score) || 1.0);
          const ceiling = typeof rawEval.maxCeiling === 'number' ? clampScore(rawEval.maxCeiling): 10.0;
          const postAdvScore = options.enforceAdversarialCaps ? Math.min(rawScore, advAudit.recommendedScore): rawScore;
          const effectiveScore = round2(Math.min(postAdvScore, ceiling));

          const minReq = crit.minRequiredScore || (crit.isGatekeeper ? 8.0: 5.0);
          const gatekeeperPassed = !crit.isGatekeeper || effectiveScore >= minReq;
          if (!gatekeeperPassed) {
            failedGatekeepers.push(
              `${crit.id} (${crit.title}): scored ${effectiveScore}/10 (requires >= ${minReq}/10)`
            );
          }

          const matchedSlot =
            crit.rubricSlots.find((s) => s.score === Math.round(effectiveScore)) ||
            crit.rubricSlots[0];

          const detractors = (rawEval.detractors || []).map((d) => ({
            criterionId: crit.id,
            criterionTitle: crit.title,
            disciplineId: disc.id,
            severity: d.severity || 'minor',
            issue: d.issue,
            impactPoints: typeof d.impactPoints === 'number' ? d.impactPoints: round2(10 - effectiveScore),
            location: d.location || null
          }));

          const nextSteps = (rawEval.nextSteps || []).map((n) => ({
            criterionId: crit.id,
            criterionTitle: crit.title,
            disciplineId: disc.id,
            action: n.action,
            expectedDelta: typeof n.expectedDelta === 'number' ? n.expectedDelta: round2(Math.min(10, effectiveScore + 1) - effectiveScore),
            targetScore: typeof n.targetScore === 'number' ? n.targetScore: Math.min(10, Math.round(effectiveScore + 1))
          }));

          allDetractors.push(...detractors);
          allNextSteps.push(...nextSteps);

          const critNode = {
            id: crit.id,
            title: crit.title,
            weight: crit.weight,
            disciplineId: disc.id,
            disciplineWeight: disc.weight,
            evidenceSource: crit.evidenceSource || 'internal-repo',
            isGatekeeper: crit.isGatekeeper,
            minRequiredScore: minReq,
            gatekeeperPassed,
            probeId: crit.probeId,
            personaRole: crit.persona.role,
            rawScore: round2(rawScore),
            maxCeiling: round2(ceiling),
            score: effectiveScore,
            normalizedPercentage: round1((effectiveScore / 10) * 100),
            matchedSlot: {
              score: matchedSlot.score,
              label: matchedSlot.label,
              expectation: matchedSlot.expectation
            },
            adversarialAudit: advAudit,
            evidence: rawEval.evidence || [],
            detractors,
            nextSteps
          };

          evaluatedCriteria.push(critNode);
          allCriteriaList.push(critNode);
          criteriaMetaMap.set(crit.id, critNode);
        }

        const catScore = computeWeightedAverage(evaluatedCriteria);
        evaluatedCategories.push({
          id: cat.id,
          title: cat.title,
          weight: cat.weight,
          personaRole: cat.persona.role,
          score: catScore,
          normalizedPercentage: round1((catScore / 10) * 100),
          criteria: evaluatedCriteria
        });
      }

      const domScore = computeWeightedAverage(evaluatedCategories);
      evaluatedDomains.push({
        id: dom.id,
        title: dom.title,
        weight: dom.weight,
        personaRole: dom.persona.role,
        score: domScore,
        normalizedPercentage: round1((domScore / 10) * 100),
        categories: evaluatedCategories
      });
    }

    const discScore = computeWeightedAverage(evaluatedDomains);
    const discTier = classifyTier(discScore, rubricPack.tierThresholds);
    evaluatedDisciplines.push({
      id: disc.id,
      title: disc.title,
      weight: disc.weight,
      personaRole: disc.persona.role,
      score: discScore,
      normalizedPercentage: round1((discScore / 10) * 100),
      tier: discTier.tier,
      tierLabel: discTier.tierLabel,
      domains: evaluatedDomains
    });
  }

  const rawRepoScore = computeWeightedAverage(evaluatedDisciplines);
  const penalties = Array.isArray(options.penalties) ? options.penalties: [];
  const totalPenaltyPoints = round2(penalties.reduce((acc, p) => acc + (Number(p.points) || 0), 0));
  const finalRepoScore = round2(clampScore(rawRepoScore - totalPenaltyPoints));
  const normalizedPercentage = round1((finalRepoScore / 10) * 100);

  const tierInfo = classifyTier(finalRepoScore, rubricPack.tierThresholds);
  const gatekeepersPassed = failedGatekeepers.length === 0;
  const effectiveGateAction = gatekeepersPassed
    ? tierInfo.gateAction
   : 'BLOCKED (Gatekeeper Criterion Failed)';

  const severityOrder = { critical: 0, major: 1, minor: 2 };
  const sortedDetractors = [...allDetractors].sort((a, b) => {
    const sDiff = (severityOrder[a.severity] ?? 3) - (severityOrder[b.severity] ?? 3);
    if (sDiff !== 0) return sDiff;
    return b.impactPoints - a.impactPoints;
  });

  const avgEvidenceStrength =
    allCriteriaList.length > 0
      ? round2(
        allCriteriaList.reduce((acc, c) => acc + c.adversarialAudit.evidenceStrength, 0) /
        allCriteriaList.length
      )
     : 1.0;

  const baseSummary = {
    rawScore: rawRepoScore,
    penaltyPoints: totalPenaltyPoints,
    finalScore: finalRepoScore,
    maxScore: 10,
    normalizedPercentage,
    tier: tierInfo.tier,
    tierLabel: tierInfo.tierLabel,
    gateAction: effectiveGateAction,
    gatekeepersPassed,
    failedGatekeepers,
    totalDisciplines,
    totalDomains,
    totalCategories,
    totalCriteria
  };

  const maturity = assessRepositoryMaturity(baseSummary, allCriteriaList);
  const effectiveSdlcStage = options.sdlcStage || maturity.recommendedSdlcStage;
  const sortedNextSteps = prioritizeNextSteps(allNextSteps, criteriaMetaMap, {
    sdlcStage: effectiveSdlcStage
  });

  const versionMetadata = computeVersionProvenance(
    rubricPack,
    options.targetRepo?.path || '.',
    options.ownerConfig || {}
  );

  return {
    reportVersion: FRAMEWORK_VERSION,
    versionMetadata,
    generatedAt: options.timestamp || new Date().toISOString(),
    targetRepo: options.targetRepo || { name: 'unknown-repo', path: '.' },
    rubricId: rubricPack.id,
    rubricName: rubricPack.name,
    rubricVersion: rubricPack.version,
    profile: rubricPack.profile,
    summary: {
      ...baseSummary,
      maturityLevel: maturity.level,
      maturityLabel: maturity.label,
      sdlcStage: effectiveSdlcStage,
      adversarialAuditPassed: adversarialChallenges.length === 0,
      averageEvidenceStrength: avgEvidenceStrength,
      adversarialChallengesCount: adversarialChallenges.length
    },
    maturity,
    adversarialAudit: {
      passed: adversarialChallenges.length === 0,
      averageEvidenceStrength: avgEvidenceStrength,
      challenges: adversarialChallenges
    },
    penalties,
    disciplines: evaluatedDisciplines,
    topDetractors: sortedDetractors,
    prioritizedNextSteps: sortedNextSteps
  };
}
