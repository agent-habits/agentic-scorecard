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
import { loadRepoConfigFile, GOVERNANCE_PRESETS } from '../../src/node/core/config-loader.mjs';
import { buildComponentTree, assignFilesToComponents } from '../../src/node/core/component-tree.mjs';
import { parseRubricMarkdown, validateNarrativeFields } from '../../src/node/core/rubric-md.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '../..');

export function runRubricCompilerAndExtensionsTests() {
  const compiled = compileRubricsFromSource(ROOT_DIR);
  const { comprehensivePack, standardPack, litePack, fullCatalogPack } = compiled;

  assert.equal(comprehensivePack.disciplines.length, 9);
  assert.equal(fullCatalogPack.disciplines.length, 30);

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

  const mdSample = [
    '---',
    'id: demo.md.cohesion',
    'weight: 1.0',
    'tiers: [lite, standard, comprehensive]',
    'evidenceSource: internal-repo',
    'assessmentMode: deterministic-no-llm',
    '---',
    '',
    '# Cohesion MD Check',
    '',
    '## Summary',
    '',
    'Short plain-English summary.',
    '',
    '## Perspectives & Trade-Offs',
    '',
    '- **Canonical**: Single reason to change.',
    '- **Pragmatic**: Keep data tables intact.',
    '',
    '## References & Further Reading',
    '',
    '- **[Clean Architecture](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)** — Robert C. Martin (`book`, Ch. 7)',
    '  - *Why read:* Explains actor cohesion.',
    '  - *Agent research hint:* Separate data tables from logic.',
    '',
    '## 1-10 Enablement Guide',
    '',
    '- **1**: Monolithic files. | *Evidence:* Over 1500 lines. | *How-to:* Extract helper.',
    '- **3**: *(intentionally blank)*',
    '- **5**: Under hard ceiling. | *Evidence:* Scan clean. | *How-to:* Trim top files.',
    '- **7**: Under ideal target. | *Evidence:* Scoped checks pass. | *How-to:* Add cycles check.',
    '- **10**: Reference modularity. | *Evidence:* CI clean. | *How-to:* Share templates.',
  ].join('\n');
  const mdParsed = parseRubricMarkdown(mdSample, 'rubrics/disciplines/demo/domains/d/criteria/demo.md.cohesion.md');
  assert.equal(mdParsed.title, 'Cohesion MD Check');
  assert.equal(mdParsed.perspectives.length, 2);
  assert.equal(mdParsed.references[0].kind, 'book');
  assert.equal(mdParsed.references[0].whyRead, 'Explains actor cohesion.');
  assert.equal(mdParsed.rankGuide['3'], '');
  assert.equal(mdParsed.slotAnchors.msp, 'Under hard ceiling.');
  assert.deepEqual(validateNarrativeFields(mdParsed, 'demo.md'), []);

  // Commented scorecard.yaml + preset + JSON fallback parity
  assert.deepEqual(Object.keys(GOVERNANCE_PRESETS).sort(), ['enterprise-governed', 'observe-only', 'prototype-solo', 'team-production']);
  const cfgTmp = fs.mkdtempSync(path.join(os.tmpdir(), 'as-cfg-'));
  try {
    fs.writeFileSync(path.join(cfgTmp, 'scorecard.yaml'), [
      '# Compact config',
      'preset: team-production  # balanced',
      'depth: comprehensive',
      'enforcement: observe-only',
      'referenceScore: 7.2',
      'sizing:',
      '  idealLines: 450',
      '  hardCeiling: 900',
      'ignore:',
      '  - generated/**'
    ].join('\n') + '\n', 'utf8');
    const yCfg = loadRepoConfigFile(cfgTmp);
    assert.equal(yCfg.preset, 'team-production');
    assert.equal(yCfg.extends, 'comprehensive');
    assert.equal(yCfg.enforcement, 'observe-only');
    assert.equal(yCfg.blockOnRegression, false);
    assert.equal(yCfg.minimumPassScore, 7.2);
    assert.equal(yCfg.standards.idealFileLines, 450);
    assert.equal(yCfg.standards.hardCeilingLines, 900);
    assert.deepEqual(yCfg.excludePaths, ['generated/**']);

    fs.unlinkSync(path.join(cfgTmp, 'scorecard.yaml'));
    fs.writeFileSync(path.join(cfgTmp, 'agentic-scorecard.config.json'), JSON.stringify({ extends: 'standard', minimumPassScore: 6.8 }), 'utf8');
    const jCfg = loadRepoConfigFile(cfgTmp);
    assert.equal(jCfg.extends, 'standard');
    assert.equal(jCfg.minimumPassScore, 6.8);

    const tree = buildComponentTree(ROOT_DIR);
    assert.equal(tree.valid, true);
    assert.ok(tree.colocatedConfigCount >= 1);
    assert.equal(tree.byPath['src/node/core'].parentId, 'src/node');
    const owned = assignFilesToComponents(['src/node/core/component-tree.mjs', 'README.md'], tree.nodes);
    assert.equal(owned.fileToComponent['src/node/core/component-tree.mjs'], 'src/node/core');
  } finally {
    fs.rmSync(cfgTmp, { recursive: true, force: true });
  }
}
