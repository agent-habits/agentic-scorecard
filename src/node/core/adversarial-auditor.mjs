/**
 * Adversarial Meta-Scoring & Evidence Cross-Examination Engine.
 *
 * Supports dual-layer adversarial thinking:
 *   1. On the repository artifacts (via unsparing 1-10 calibrated domain chairs)
 *   2. On the scoring and reasoning itself: cross-examines how a Discipline/Criterion
 *      agent arrived at its score, demands verifiable evidence citations, checks for
 *      omitted detractors or unsubstantiated perfect scores, and applies confidence
 *      adjustments when evidence is weak.
 */

function round2(n) {
  return Math.round(n * 100) / 100;
}

const VERIFIABLE_EVIDENCE_REGEX =
  /(\d+|\.py|\.mjs|\.js|\.ts|\.json|\.md|\.html|\.yml|\.toml|package\.json|pyproject\.toml|python\/|src\/|docs\/|tests\/|rubrics\/|reports\/|bin\/|>=|<=|===)/i;

/**
 * Cross-examines a single Criterion evaluation and its justification.
 *
 * @param {object} criterionSpec - The Level 4 Criterion definition from the Rubric Pack.
 * @param {object} rawEval - The proposed evaluation { score, evidence, detractors, nextSteps, counterEvidenceChecked? }
 * @returns {object} Adversarial audit result { passedAudit, evidenceStrength, challenges, recommendedScore, adjustmentApplied }
 */
export function auditCriterionEvaluation(criterionSpec, rawEval = {}) {
  const claimedScore = Number(rawEval.score) || 1.0;
  const evidenceList = Array.isArray(rawEval.evidence) ? rawEval.evidence.filter(Boolean): [];
  const detractors = Array.isArray(rawEval.detractors) ? rawEval.detractors: [];
  const nextSteps = Array.isArray(rawEval.nextSteps) ? rawEval.nextSteps: [];

  const challenges = [];
  let verifiableCount = 0;

  for (const item of evidenceList) {
    if (typeof item === 'string' && item.trim().length >= 15 && VERIFIABLE_EVIDENCE_REGEX.test(item)) {
      verifiableCount++;
    }
  }

  let evidenceStrength = 0.0;
  if (evidenceList.length === 0) {
    evidenceStrength = 0.0;
    challenges.push(
      `[Missing Evidence] How did you arrive at ${claimedScore}/10 for '${criterionSpec.id}' with zero evidence citations?`
    );
  } else {
    const ratio = verifiableCount / evidenceList.length;
    const depthBonus = Math.min(0.2, (evidenceList.length - 1) * 0.1);
    evidenceStrength = round2(Math.min(1.0, ratio * 0.85 + (verifiableCount > 0 ? 0.15 + depthBonus: 0.2)));
    if (verifiableCount === 0) {
      challenges.push(
        `[Vague Justification] Score ${claimedScore}/10 for '${criterionSpec.id}' relies on subjective prose without verifiable file paths, metrics, or artifact references.`
      );
    }
  }

  // Adversarial check 1: Claiming < 9.5 without explaining what is bringing the score down
  if (claimedScore < 9.5 && detractors.length === 0) {
    challenges.push(
      `[Omitted Detractors] Score is ${claimedScore}/10 (< 9.5), yet zero detractors were reported. What specific gap prevented a 10/10?`
    );
  }

  // Adversarial check 2: Claiming < 9.5 without providing actionable next steps
  if (claimedScore < 9.5 && nextSteps.length === 0) {
    challenges.push(
      `[Missing Next Steps] Score is ${claimedScore}/10, yet no actionable Next-Step directive was provided to raise the score.`
    );
  }

  // Adversarial check 3: Claiming >= 8.0 (Polished / Masterwork / AAA) without strong verifiable proof
  let recommendedScore = claimedScore;
  if (claimedScore > 5.0 && evidenceList.length === 0) {
    recommendedScore = 5.0; // Cap unverified claims at MSP baseline (5.0)
  } else if (claimedScore >= 8.0 && verifiableCount === 0) {
    recommendedScore = 6.5; // Downgrade unsubstantiated high score
  }

  const adjustmentApplied = round2(recommendedScore - claimedScore);

  return {
    criterionId: criterionSpec.id,
    claimedScore: round2(claimedScore),
    recommendedScore: round2(recommendedScore),
    adjustmentApplied,
    evidenceStrength,
    verifiableCitationsCount: verifiableCount,
    passedAudit: challenges.length === 0,
    challenges
  };
}

/**
 * Generates an Adversarial Cross-Examination Prompt to challenge a Discipline/Criterion Chair agent.
 */
export function buildAdversarialChallengePrompt(criterionContext, proposedEval = {}) {
  const audit = auditCriterionEvaluation({ id: criterionContext.criterionId }, proposedEval);
  const slot10 = criterionContext.rubricSlots.find((s) => s.score === 10);
  const slot5 = criterionContext.rubricSlots.find((s) => s.score === 5);

  return [
    `# Adversarial Meta-Scoring Cross-Examination: ${criterionContext.title} (${criterionContext.criterionId})`,
    `## Prosecutor Persona`,
    `- **Role**: Adversarial Meta-Scoring Prosecutor & Anti-Inflation Auditor`,
    `- **Mandate**: Challenge the evaluating Chair's score (${proposedEval.score ?? 'N/A'}/10), demand line-level proof, and test for false positives.`,
    `## Cross-Examination Questions for the Evaluating Agent`,
    `1. **Justification Proof**: How did you get to ${proposedEval.score ?? 'this'}/10? Cite exact file paths, line numbers, test outputs, or measured metrics.`,
    `2. **Benchmark Calibration Check**: Slot 5 (MSP) requires: "${slot5?.expectation}". Slot 10 (AAA) requires: "${slot10?.expectation}". Prove why this artifact exceeds Slot 5 rather than merely having placeholder data presence.`,
    `3. **Falsification & Counter-Evidence**: What specific edge cases, large files, missing tests, or failure modes did you search for to try to *disprove* this score?`,
    `4. **Audit Findings on Current Justification**:`,
    `   - Evidence Strength: ${(audit.evidenceStrength * 100).toFixed(0)}% (${audit.verifiableCitationsCount} verifiable citation(s))`,
    ...(audit.challenges.length > 0
      ? audit.challenges.map((c) => `   - ⚠️ ${c}`)
     : ['   - ✅ Current justification contains verifiable citations and consistent detractor/next-step accounting.'])
  ].join('\n');
}
