/**
 * Multi-Mode Scoring Routine Runner, Ticket/Task Brief Alignment Verifier &
 * Multi-Dimensional Collateral Impact Analyzer.
 *
 * Supports the 4 canonical scoring routines:
 *   1. `once`: Single point-in-time evaluation snapshot.
 *   2. `periodic`: Scheduled cadence (`daily`, `weekly`, `release`) with rolling trend assessment.
 *   3. `pr-diff`: Proposed change / Pull Request gate comparing candidate against baseline.
 *   4. `ticket-intent`: Evaluates a change against its originating Task/Ticket brief AND
 *      checks the Multi-Dimensional Collateral Impact Matrix across all disciplines.
 */

import fs from 'node:fs';
import path from 'node:path';
import { compareScoreReports } from './trend-analyzer.mjs';

function round2(n) {
  return Math.round(n * 100) / 100;
}

export const VALID_ROUTINES = new Set(['once', 'periodic', 'pr-diff', 'ticket-intent']);
export const VALID_CADENCES = new Set(['daily', 'weekly', 'sprint', 'release']);

/**
 * Analyzes Multi-Dimensional Collateral Impact:
 * Checks if a change intended to improve Primary Target Discipline(s) inadvertently
 * degrades or introduces detractors in Orthogonal Watchdog Disciplines (e.g., Security,
 * Reliability, Engineering Design, Quality, Financial).
 */
export function analyzeMultiDimensionalCollateralImpact(
  baselineReport,
  candidateReport,
  primaryTargetDisciplines = []
) {
  const targetSet = new Set(
    Array.isArray(primaryTargetDisciplines) && primaryTargetDisciplines.length > 0
      ? primaryTargetDisciplines
     : ['product']
  );

  const baselineDiscMap = new Map(
    (baselineReport?.disciplines || []).map((d) => [d.id, d])
  );

  const primaryImpacts = [];
  const orthogonalWatchdogImpacts = [];
  const collateralWarnings = [];

  for (const disc of candidateReport.disciplines || []) {
    const baseDisc = baselineDiscMap.get(disc.id);
    const prevScore = baseDisc ? baseDisc.score: disc.score;
    const delta = round2(disc.score - prevScore);

    const activeDetractors = (candidateReport.topDetractors || []).filter(
      (d) => d.disciplineId === disc.id
    );

    const impactEntry = {
      disciplineId: disc.id,
      title: disc.title,
      role: targetSet.has(disc.id) ? 'primary-target': 'orthogonal-watchdog',
      previousScore: prevScore,
      currentScore: disc.score,
      delta,
      activeDetractorsCount: activeDetractors.length,
      status:
        delta < -0.05
          ? 'REGRESSED'
         : activeDetractors.length > 0 && disc.score < 9.5
          ? 'HAS_DETRACTORS'
         : delta > 0.05
          ? 'IMPROVED'
         : 'STABLE_HEALTHY'
    };

    if (targetSet.has(disc.id)) {
      primaryImpacts.push(impactEntry);
    } else {
      orthogonalWatchdogImpacts.push(impactEntry);
      if (delta < -0.05 || (activeDetractors.length > 0 && disc.score < 9.0)) {
        collateralWarnings.push(
          `[Collateral Impact in ${disc.title} (${disc.id})]: Score ${prevScore.toFixed(2)} -> ${disc.score.toFixed(2)} (delta ${delta >= 0 ? '+': ''}${delta.toFixed(2)}, ${activeDetractors.length} detractor(s)). Feature work must not degrade orthogonal governance pillars.`
        );
      }
    }
  }

  return {
    primaryTargetDisciplines: [...targetSet],
    collateralDamageDetected: collateralWarnings.length > 0,
    collateralWarnings,
    primaryImpacts,
    orthogonalWatchdogImpacts
  };
}

/**
 * Evaluates Ticket / Task Brief Alignment:
 * Verifies whether a change followed the brief ("did what it was meant to do, in the way it was meant to do it").
 *
 * @param {object} ticketBrief - { ticketId, title, intentSummary, targetDisciplines, expectedDeliverables, requiredMethodology }
 * @param {object} candidateReport - The evaluated Score Report for the repository/PR
 * @param {string} targetDir - Repository root path
 * @param {object} baselineReport - Optional baseline report before the change
 */
export function evaluateTicketIntentAlignment(
  ticketBrief,
  candidateReport,
  targetDir = '.',
  baselineReport = null
) {
  const root = path.resolve(targetDir);
  const brief = ticketBrief || {
    ticketId: 'UNSPECIFIED',
    title: 'General Repository Improvement',
    targetDisciplines: ['engineering-design', 'quality'],
    expectedDeliverables: [],
    requiredMethodology: { requireTests: true, requireAdr: true, maxFileLines: 350 }
  };

  const deliverables = Array.isArray(brief.expectedDeliverables) ? brief.expectedDeliverables: [];
  const verifiedDeliverables = [];
  const missingDeliverables = [];

  for (const relFile of deliverables) {
    const full = path.join(root, relFile);
    if (fs.existsSync(full)) {
      verifiedDeliverables.push(relFile);
    } else {
      missingDeliverables.push(relFile);
    }
  }

  const deliverableRatio =
    deliverables.length === 0 ? 1.0: verifiedDeliverables.length / deliverables.length;
  const intentFulfillmentScore = round2(Math.max(1.0, 1.0 + deliverableRatio * 9.0));

  // Methodology compliance ("in the way it was meant to be done")
  const methodViolations = [];
  const reqMethod = brief.requiredMethodology || {};

  if (reqMethod.requireGatekeepersPass !== false && !candidateReport.summary.gatekeepersPassed) {
    methodViolations.push(
      `Failed mandatory Gatekeepers: ${candidateReport.summary.failedGatekeepers.join('; ')}`
    );
  }

  if (reqMethod.requireAdversarialPass !== false && !candidateReport.summary.adversarialAuditPassed) {
    methodViolations.push(
      `Failed Adversarial Justification Audit (${candidateReport.summary.adversarialChallengesCount} unsubstantiated score claim(s)).`
    );
  }

  if (reqMethod.requireBacklogOrAdrTrace && brief.ticketId && brief.ticketId !== 'UNSPECIFIED') {
    const checkPaths = [
      path.join(root, 'docs', 'BACKLOG.md'),
      path.join(root, 'docs', 'PROJECT_MANAGEMENT.md')
    ];
    const inIndexes = checkPaths.some((p) => fs.existsSync(p) && fs.readFileSync(p, 'utf8').includes(brief.ticketId));
    const inShards = ['docs/backlog', 'docs/pm/initiatives', 'docs/adr'].some((sub) => {
      const dir = path.join(root, ...sub.split('/'));
      return fs.existsSync(dir) && fs.readdirSync(dir).some((f) => f.endsWith('.md') && fs.readFileSync(path.join(dir, f), 'utf8').includes(brief.ticketId));
    });
    if (!inIndexes && !inShards) {
      methodViolations.push(
        `Ticket ID '${brief.ticketId}' is not traced in BACKLOG.md, PROJECT_MANAGEMENT.md, or governance docs.`
      );
    }
  }

  const collateral = analyzeMultiDimensionalCollateralImpact(
    baselineReport,
    candidateReport,
    brief.targetDisciplines
  );

  if (collateral.collateralDamageDetected) {
    methodViolations.push(...collateral.collateralWarnings);
  }

  const methodologyComplianceScore = round2(
    Math.max(1.0, 10.0 - methodViolations.length * 2.0)
  );
  const overallAlignmentScore = round2(
    intentFulfillmentScore * 0.5 + methodologyComplianceScore * 0.5
  );

  const passedBrief =
    missingDeliverables.length === 0 &&
    methodViolations.length === 0 &&
    !collateral.collateralDamageDetected;

  return {
    ticketId: brief.ticketId,
    title: brief.title,
    intentSummary: brief.intentSummary || brief.title,
    passedBrief,
    intentFulfillmentScore,
    methodologyComplianceScore,
    overallAlignmentScore,
    verifiedDeliverables,
    missingDeliverables,
    methodViolations,
    collateralImpact: collateral
  };
}

/**
 * Executes the requested Scoring Routine (`once`, `periodic`, `pr-diff`, `ticket-intent`)
 * and enriches the Score Report with routine-specific governance metadata.
 */
export function runScoringRoutine({
  mode = 'once',
  cadence = 'weekly',
  baselineReport = null,
  currentReport,
  historyLedger = [],
  ticketBrief = null,
  targetDir = '.'
}) {
  const normalizedMode = VALID_ROUTINES.has(mode) ? mode: 'once';
  const trend = compareScoreReports(baselineReport, currentReport);
  const collateral = analyzeMultiDimensionalCollateralImpact(
    baselineReport,
    currentReport,
    ticketBrief?.targetDisciplines || ['engineering-design', 'product']
  );

  let routineVerdict = 'PASS';
  let routineSummaryText = '';
  let ticketAlignment = null;

  if (normalizedMode === 'once') {
    routineVerdict = currentReport.summary.gatekeepersPassed ? 'PASS': 'GATE_FAILED';
    routineSummaryText = `Point-in-time analysis completed: ${currentReport.summary.finalScore.toFixed(2)}/10.00 (${currentReport.summary.tierLabel}).`;
  } else if (normalizedMode === 'periodic') {
    const effCadence = VALID_CADENCES.has(cadence) ? cadence: 'weekly';
    const windowSize = Math.min(historyLedger.length, effCadence === 'daily' ? 7: 4);
    const earliest = windowSize > 0 ? historyLedger[historyLedger.length - windowSize]: null;
    const periodDelta = earliest
      ? round2(currentReport.summary.finalScore - Number(earliest.finalScore))
     : 0;
    routineVerdict = trend.regressionDetected ? 'DEGRADATION_ALERT': 'HEALTHY_TREND';
    routineSummaryText = `Periodic (${effCadence}) trend assessment across ${windowSize + 1} snapshot(s): Period delta ${periodDelta >= 0 ? '+': ''}${periodDelta.toFixed(2)} pts.`;
  } else if (normalizedMode === 'pr-diff') {
    const blocked =
      !currentReport.summary.gatekeepersPassed ||
      trend.regressionDetected ||
      collateral.collateralDamageDetected;
    routineVerdict = blocked ? 'PR_BLOCKED': 'PR_APPROVED';
    routineSummaryText = blocked
      ? `PR Gate Blocked: Regression or collateral damage detected (Delta: ${trend.overallDelta.toFixed(2)}).`
     : `PR Gate Approved: All disciplines stable or improved (Delta: ${trend.overallDelta >= 0 ? '+': ''}${trend.overallDelta.toFixed(2)}) with zero collateral damage.`;
  } else if (normalizedMode === 'ticket-intent') {
    ticketAlignment = evaluateTicketIntentAlignment(
      ticketBrief,
      currentReport,
      targetDir,
      baselineReport
    );
    routineVerdict = ticketAlignment.passedBrief ? 'TICKET_FULFILLED': 'TICKET_MISALIGNED';
    routineSummaryText = `Ticket '${ticketAlignment.ticketId}' alignment: ${ticketAlignment.overallAlignmentScore.toFixed(2)}/10 (Intent: ${ticketAlignment.intentFulfillmentScore.toFixed(2)}/10, Methodology: ${ticketAlignment.methodologyComplianceScore.toFixed(2)}/10).`;
  }

  return {
    mode: normalizedMode,
    cadence: normalizedMode === 'periodic' ? cadence: null,
    verdict: routineVerdict,
    summaryText: routineSummaryText,
    trend,
    collateralImpact: collateral,
    ticketAlignment
  };
}
