/**
 * Unit Tests: Adversarial Meta-Scoring & Evidence Cross-Examination Engine
 */

import assert from 'node:assert/strict';
import {
  auditCriterionEvaluation,
  buildAdversarialChallengePrompt
} from '../../src/node/core/adversarial-auditor.mjs';
import { resolveCriterionContext } from '../../src/node/core/persona-resolver.mjs';
import { generatePresetPacks } from '../../src/node/presets/generate-presets.mjs';

export function runAdversarialAuditorTests() {
  const { comprehensivePack } = generatePresetPacks();
  const ctx = resolveCriterionContext(comprehensivePack, 'eng.solid.srp.file-cohesion');

  // 1. Well-evidenced evaluation passes adversarial audit
  const strongEval = {
    score: 10.0,
    evidence: [
      'Scanned 18 executable source files in src/ and bin/; max lines is 295 (<= 350 target).',
      '0 files exceed 600-line SRP ceiling.'
    ],
    detractors: [],
    nextSteps: []
  };
  const strongAudit = auditCriterionEvaluation({ id: ctx.criterionId }, strongEval);
  assert.equal(strongAudit.passedAudit, true, 'Expected strong evidence evaluation to pass adversarial audit.');
  assert.ok(strongAudit.evidenceStrength >= 0.85, 'Expected high evidence strength.');
  assert.equal(strongAudit.adjustmentApplied, 0);

  // 2. Unsubstantiated high score (no verifiable file/metric citations) is challenged and downgraded
  const vagueEval = {
    score: 9.5,
    evidence: ['Everything looks super clean and great to me!'],
    detractors: [],
    nextSteps: []
  };
  const vagueAudit = auditCriterionEvaluation({ id: ctx.criterionId }, vagueEval);
  assert.equal(vagueAudit.passedAudit, false, 'Expected vague justification to be challenged.');
  assert.ok(vagueAudit.recommendedScore < 9.5, 'Expected recommended score downgrade on vague evidence.');
  assert.ok(vagueAudit.challenges.some((c) => c.includes('[Vague Justification]')));

  // 3. Score < 9.5 with omitted detractors and next steps is challenged
  const silentGapEval = {
    score: 7.0,
    evidence: ['Scanned 10 files in src/; 2 files are 480 lines.'],
    detractors: [],
    nextSteps: []
  };
  const gapAudit = auditCriterionEvaluation({ id: ctx.criterionId }, silentGapEval);
  assert.equal(gapAudit.passedAudit, false, 'Expected missing detractors/nextSteps on 7.0 score to be flagged.');
  assert.ok(gapAudit.challenges.some((c) => c.includes('[Omitted Detractors]')));
  assert.ok(gapAudit.challenges.some((c) => c.includes('[Missing Next Steps]')));

  // 4. Adversarial prosecutor prompt generation
  const advPrompt = buildAdversarialChallengePrompt(ctx, vagueEval);
  assert.ok(advPrompt.includes('# Adversarial Meta-Scoring Cross-Examination:'));
  assert.ok(advPrompt.includes('How did you get to 9.5/10?'));
}
