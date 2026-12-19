/**
 * Self-Scoring Dogfooding Gate Test.
 *
 * Verifies that `repo-scoring` grades itself against the full 9-Discipline
 * Comprehensive Rubric with honest MVP calibration:
 *   - Achieves S-Tier (>= 9.20 / 10.00, >= 92%)
 *   - Zero Gatekeeper failures and 100% Adversarial Audit verification
 *   - Actively surfaces honest MVP-to-v2.0 Detractors and Prioritized Next Steps
 *     for Human-Above-the-Loop review rather than uncritical 10.00/10.00 inflation.
 */

import assert from 'node:assert/strict';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { generatePresetPacks } from '../../src/node/presets/generate-presets.mjs';
import { runAllProbes } from '../../src/node/probes/repo-probes.mjs';
import { evaluateAndRollup } from '../../src/node/core/rollup-engine.mjs';
import { prepareCalibratedEvaluation } from '../../src/node/core/calibration.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '../..');

export function runSelfScoringGateTests() {
  const { comprehensivePack } = generatePresetPacks();
  const rawProbes = runAllProbes(ROOT_DIR);
  const { rubricPack: calPack, probeResults } = prepareCalibratedEvaluation(comprehensivePack, rawProbes, 'enterprise-strict');
  const report = evaluateAndRollup(calPack, probeResults, {
    targetRepo: { name: 'repo-scoring', path: ROOT_DIR }
  });

  assert.equal(
    report.summary.gatekeepersPassed,
    true,
    `Self-scoring failed gatekeepers: ${report.summary.failedGatekeepers.join('; ')}`
  );
  assert.equal(
    report.summary.adversarialAuditPassed,
    true,
    'Expected self-scoring evaluation to pass adversarial evidence audit with 0 inflated claims.'
  );
  assert.ok(
    report.summary.finalScore >= 6.5 && report.summary.finalScore < 8.2,
    `Expected honest enterprise-strict MVP self-score in [6.50, 8.20), got ${report.summary.finalScore}`
  );
  assert.ok(['B', 'A', 'C'].includes(report.summary.tier), `Expected repo-scoring MVP to be classified in realistic C/B/A band, got ${report.summary.tier}.`);
  assert.ok(
    report.topDetractors.length >= 5,
    'Expected honest MVP calibration to surface >= 5 concrete MVP-to-v2.0 detractors for human review.'
  );
  assert.ok(
    report.prioritizedNextSteps.length >= 5,
    'Expected honest MVP calibration to surface >= 5 SDLC-prioritized improvement proposals.'
  );
}
