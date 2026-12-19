/**
 * Unit Tests: Schema Validator (src/node/core/schema-validator.mjs)
 */

import assert from 'node:assert/strict';
import { validateRubricPack, validateScoreReport } from '../../src/node/core/schema-validator.mjs';
import { generatePresetPacks } from '../../src/node/presets/generate-presets.mjs';

export function runSchemaValidatorTests() {
  const { comprehensivePack, standardPack, litePack } = generatePresetPacks();

  // 1. All 3 presets must pass schema validation
  for (const pack of [comprehensivePack, standardPack, litePack]) {
    const res = validateRubricPack(pack);
    assert.equal(res.valid, true, `Preset '${pack.id}' failed schema validation: ${res.errors.join('; ')}`);
  }

  // 2. Reject invalid profile or missing fields
  const brokenPack = { ...litePack, profile: 'invalid-profile', disciplines: [] };
  const brokenRes = validateRubricPack(brokenPack);
  assert.equal(brokenRes.valid, false, 'Expected broken rubric pack to fail validation.');
  assert.ok(brokenRes.errors.length >= 2, 'Expected multiple validation errors.');

  // 3. Reject criterion without all 10 rubric slots
  const incompleteCriterionPack = JSON.parse(JSON.stringify(litePack));
  incompleteCriterionPack.disciplines[0].domains[0].categories[0].criteria[0].rubricSlots.pop();
  const incRes = validateRubricPack(incompleteCriterionPack);
  assert.equal(incRes.valid, false, 'Expected criterion with 9 slots to fail validation.');

  // 4. Validate Score Report schema validator
  const badReportRes = validateScoreReport({ summary: { finalScore: 12 } });
  assert.equal(badReportRes.valid, false, 'Expected out-of-range score report to fail.');
}
