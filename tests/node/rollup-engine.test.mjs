/**
 * Unit Tests: 4-Level Hierarchical Rollup Engine (src/node/core/rollup-engine.mjs)
 */

import assert from 'node:assert/strict';
import { evaluateAndRollup, classifyTier } from '../../src/node/core/rollup-engine.mjs';
import { generatePresetPacks } from '../../src/node/presets/generate-presets.mjs';

export function runRollupEngineTests() {
  const { litePack } = generatePresetPacks();

  // 1. Perfect 10/10 rollup across all 7 disciplines in lite depth
  const perfectInputs = Object.fromEntries(
    litePack.disciplines
      .flatMap((d) => d.domains.flatMap((dom) => dom.categories.flatMap((c) => c.criteria)))
      .map((crit) => [crit.id, { score: 10, evidence: [`Verified ${crit.id} in src/ with 0 errors.`] }])
  );
  const perfectReport = evaluateAndRollup(litePack, perfectInputs, {
    targetRepo: { name: 'test-repo', path: '.' }
  });
  assert.equal(perfectReport.summary.finalScore, 10.0);
  assert.equal(perfectReport.summary.normalizedPercentage, 100.0);
  assert.equal(perfectReport.summary.tier, 'S');
  assert.equal(perfectReport.summary.gatekeepersPassed, true);

  // 2. Hard ceiling and gatekeeper failure test
  const cappedInputs = {
    ...perfectInputs,
    'eng.solid.srp.file-cohesion': {
      score: 9.0,
      maxCeiling: 6.0, // Capped below 8.0 gatekeeper minimum
      evidence: ['Monolith file detected in src/'],
      detractors: [{ severity: 'critical', issue: '1900 line file', impactPoints: 4.0 }],
      nextSteps: [{ action: 'Split monolith file', expectedDelta: 3.0, targetScore: 9.0 }]
    }
  };
  const cappedReport = evaluateAndRollup(litePack, cappedInputs);
  assert.equal(cappedReport.summary.gatekeepersPassed, false, 'Expected gatekeeper failure when capped at 6.0.');
  assert.equal(cappedReport.summary.gateAction, 'BLOCKED (Gatekeeper Criterion Failed)');
  assert.equal(cappedReport.topDetractors.length, 1);
  assert.equal(cappedReport.prioritizedNextSteps.length, 1);

  // 3. Tier classification boundaries
  assert.equal(classifyTier(9.5).tier, 'S');
  assert.equal(classifyTier(8.4).tier, 'A');
  assert.equal(classifyTier(7.2).tier, 'B');
  assert.equal(classifyTier(6.0).tier, 'C');
  assert.equal(classifyTier(4.2).tier, 'D');
}
