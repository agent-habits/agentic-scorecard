/**
 * Unit Tests: Single-Source Markdown Rubric Compiler, Plan-Lock & Extension Hooks.
 */

import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  compileRubricsFromSource,
  buildEvaluationPlanLock,
  auditEvaluationPlanLock,
  applyRepoOwnerCustomizations,
  evaluateAndRollup,
  runAllProbes,
  validateRubricPack
} from '../../src/node/index.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '../..');

export function runRubricCompilerAndExtensionsTests() {
  const compiled = compileRubricsFromSource(ROOT_DIR);
  const { comprehensivePack, standardPack, litePack, fullCatalogPack } = compiled;

  assert.equal(comprehensivePack.disciplines.length, 9);
  assert.equal(fullCatalogPack.disciplines.length, 21);

  for (const pack of [comprehensivePack, standardPack, litePack, fullCatalogPack]) {
    const val = validateRubricPack(pack);
    assert.equal(val.valid, true, `Compiled pack '${pack.id}' failed schema validation: ${val.errors.join('; ')}`);
  }

  const countCrits = (p) => p.disciplines.flatMap((d) => d.domains.flatMap((dom) => dom.categories.flatMap((c) => c.criteria)));
  const liteCrits = countCrits(litePack);
  const stdCrits = countCrits(standardPack);
  const compCrits = countCrits(comprehensivePack);
  const fullCrits = countCrits(fullCatalogPack);

  assert.equal(liteCrits.length, 10);
  assert.ok(stdCrits.length >= 28 && stdCrits.length < compCrits.length, `Expected standard (${stdCrits.length}) between 28 and ${compCrits.length}`);
  assert.ok(compCrits.length >= 58, `Expected >= 58 comprehensive criteria, got ${compCrits.length}`);
  assert.ok(fullCrits.length >= 91, `Expected >= 91 full-catalog criteria, got ${fullCrits.length}`);

  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'repo-scoring-lock-'));
  try {
    const lock = buildEvaluationPlanLock(ROOT_DIR, { tier: 'comprehensive', evidenceTrack: 'internal' });
    assert.ok(lock.includedCount >= 54);
    assert.ok(lock.sourceManifest.length >= 20);
    const lockPath = path.join(tmpDir, 'plan.lock.json');
    fs.writeFileSync(lockPath, JSON.stringify(lock, null, 2), 'utf8');
    const okAudit = auditEvaluationPlanLock(ROOT_DIR, lockPath);
    assert.equal(okAudit.passed, true);
    assert.equal(okAudit.status, 'DRIFT_FREE');

    fs.writeFileSync(lockPath, JSON.stringify({ ...lock, rubricFingerprint: '0'.repeat(64) }, null, 2), 'utf8');
    const badAudit = auditEvaluationPlanLock(ROOT_DIR, lockPath);
    assert.equal(badAudit.passed, false);
    assert.equal(badAudit.status, 'DRIFT_DETECTED');
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }

  const extConfig = JSON.parse(fs.readFileSync(path.join(ROOT_DIR, 'examples', 'custom-rubric-extension', 'repo-score.config.json'), 'utf8'));
  const customized = applyRepoOwnerCustomizations(comprehensivePack, extConfig, ROOT_DIR);
  const valCust = validateRubricPack(customized);
  assert.equal(valCust.valid, true, `Customized pack invalid: ${valCust.errors.join('; ')}`);
  assert.ok(customized.disciplines.some((d) => d.id === 'custom-compliance'));
  assert.equal(customized.customComponents[0].id, 'custom-payments-worker');

  const eng = customized.disciplines.find((d) => d.id === 'engineering-design');
  const srpCat = eng.domains.flatMap((d) => d.categories).find((c) => c.id === 'eng.solid.srp-and-ocp');
  assert.ok(srpCat.criteria.some((cr) => cr.id === 'eng.solid.srp.custom-component-boundary'));

  const probes = runAllProbes(ROOT_DIR, {
    'compliance.release.custom-signoff': () => ({
      score: 8.7,
      evidence: ['Verified custom-payments-worker dual-reviewer policy in repo-score.config.json.'],
      detractors: [{ severity: 'minor', issue: 'Awaiting CI PR signoff automation.', impactPoints: 1.3 }],
      nextSteps: [{ action: 'Wire custom PR signoff gate.', expectedDelta: 1.3, targetScore: 10 }]
    })
  });
  const report = evaluateAndRollup(customized, probes, { targetRepo: { name: 'repo-scoring', path: ROOT_DIR }, ownerConfig: extConfig });
  assert.equal(report.summary.adversarialAuditPassed, true);
  assert.equal(report.disciplines.find((d) => d.id === 'custom-compliance').score, 8.7);
}
