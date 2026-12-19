/**
 * Unit Tests: Operational Data Registration Templates, Dedicated `agent-habits` Discipline,
 * Static Documentation Site, and Versioned Schema Migration Engine.
 */

import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  CURRENT_SCHEMA_VERSION,
  computeVersionProvenance,
  migrateRubricPack,
  migrateOwnerConfig
} from '../../src/node/core/version-migration-engine.mjs';
import { compareScoreReports } from '../../src/node/core/trend-analyzer.mjs';
import { generatePresetPacks } from '../../src/node/presets/generate-presets.mjs';
import { validateRubricPack } from '../../src/node/core/schema-validator.mjs';
import { createOperationalDataProvider } from '../../docs/templates/operational/custom-operational-provider.template.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '../..');

export function runVersionMigrationAndAdoptionTests() {
  const { comprehensivePack, litePack } = generatePresetPacks();

  // 1. Verify dedicated `agent-habits` discipline exists and combines Configuration, Governance, Codified, and Operational evidence
  const habitsDisc = comprehensivePack.disciplines.find((d) => d.id === 'agent-habits');
  assert.ok(habitsDisc, 'Expected dedicated agent-habits discipline in comprehensive preset.');
  const habitsCrits = habitsDisc.domains.flatMap((dom) => dom.categories.flatMap((c) => c.criteria));
  assert.ok(habitsCrits.length >= 6, `Expected >= 6 criteria in expanded agent-habits discipline, got ${habitsCrits.length}.`);
  assert.ok(habitsCrits.some((c) => c.evidenceSource === 'internal-repo'));
  assert.ok(habitsCrits.some((c) => c.evidenceSource === 'external-operational'));

  // 2. Verify all 5 operational registration templates exist and parse cleanly
  const opDir = path.join(ROOT_DIR, 'docs', 'templates', 'operational');
  for (const jsonTemplate of [
    'ticket-system-api.template.json',
    'ci-test-telemetry-api.template.json',
    'observability-and-finops-api.template.json',
    'human-operational-attestation.template.json'
  ]) {
    const full = path.join(opDir, jsonTemplate);
    assert.ok(fs.existsSync(full), `Missing operational template: ${jsonTemplate}`);
    const parsed = JSON.parse(fs.readFileSync(full, 'utf8'));
    assert.ok(parsed.registrationSchemaVersion || parsed.schemaVersion);
  }
  const provider = createOperationalDataProvider({ providerId: 'test-provider' });
  assert.equal(provider.providerId, 'test-provider');

  // 3. Verify Version Provenance Fingerprinting & Cross-Version Basis Change Detection
  const prov1 = computeVersionProvenance(comprehensivePack, ROOT_DIR, { customConfigVersion: '1.0.0' });
  const prov2 = computeVersionProvenance(comprehensivePack, ROOT_DIR, { customConfigVersion: '2.0.0', extraRule: true });
  assert.equal(prov1.frameworkSchemaVersion, CURRENT_SCHEMA_VERSION);
  assert.equal(prov1.rubricFingerprint, prov2.rubricFingerprint, 'Same rubric pack should yield identical rubricFingerprint.');
  assert.notEqual(
    prov1.customInstructionsFingerprint,
    prov2.customInstructionsFingerprint,
    'Modified owner config must change customInstructionsFingerprint.'
  );

  const reportV1 = {
    versionMetadata: prov1,
    summary: { finalScore: 9.5, normalizedPercentage: 95.0 },
    disciplines: [{ id: 'engineering-design', title: 'Engineering', score: 9.5 }]
  };
  const reportV2 = {
    versionMetadata: prov2,
    summary: { finalScore: 9.8, normalizedPercentage: 98.0 },
    disciplines: [
      { id: 'engineering-design', title: 'Engineering', score: 9.8 },
      { id: 'agent-habits', title: 'Agent Habits', score: 10.0 }
    ]
  };

  const trend = compareScoreReports(reportV1, reportV2);
  assert.equal(trend.versionBasisChanged, true, 'Expected versionBasisChanged=true when customConfigVersion changes.');
  assert.ok(trend.basisChangeReasons.length >= 2);
  assert.equal(trend.overlapNormalizedDelta, 0.3, 'Expected overlapNormalizedDelta across shared engineering-design discipline.');

  // 4. Verify Backward-Compatible Schema Migration (v1.0.0 -> v1.2.0)
  const legacyPack = JSON.parse(JSON.stringify(litePack));
  delete legacyPack.schemaVersion;
  delete legacyPack.disciplines[0].domains[0].categories[0].criteria[0].evidenceSource;

  const migRes = migrateRubricPack(legacyPack);
  assert.equal(migRes.toVersion, CURRENT_SCHEMA_VERSION);
  assert.equal(
    migRes.migratedPack.disciplines[0].domains[0].categories[0].criteria[0].evidenceSource,
    'internal-repo',
    'Expected migration to backfill missing evidenceSource on legacy criteria.'
  );
  assert.equal(validateRubricPack(migRes.migratedPack).valid, true);

  const cfgMig = migrateOwnerConfig({ projectName: 'legacy-proj' });
  assert.equal(cfgMig.migratedConfig.schemaVersion, CURRENT_SCHEMA_VERSION);
  assert.ok(Array.isArray(cfgMig.migratedConfig.operationalConnectors));
}
