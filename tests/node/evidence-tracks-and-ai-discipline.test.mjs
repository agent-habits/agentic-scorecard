/**
 * Unit Tests: Dual-Track Evidence Separation (`internal-repo` vs. `external-operational`) &
 * AI & Agentic Development Governance Discipline (`ai-agent-development`).
 */

import assert from 'node:assert/strict';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  filterRubricByEvidenceTrack,
  loadExternalOperationalEvidence,
  evaluateConnectedEvidenceTracks
} from '../../src/node/core/evidence-track-engine.mjs';
import { generatePresetPacks } from '../../src/node/presets/generate-presets.mjs';
import { validateRubricPack } from '../../src/node/core/schema-validator.mjs';
import { runAllProbes } from '../../src/node/probes/repo-probes.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '../..');

export function runEvidenceTracksAndAiDisciplineTests() {
  const { comprehensivePack } = generatePresetPacks();

  // 1. Verify `ai-agent-development` discipline exists in core comprehensive preset
  const aiDisc = comprehensivePack.disciplines.find((d) => d.id === 'ai-agent-development');
  assert.ok(aiDisc, 'Expected ai-agent-development discipline in comprehensive preset.');
  assert.ok(aiDisc.domains.length >= 2, 'Expected >= 2 domains (internal management + external operational telemetry).');

  // 2. Verify every single Criterion in the entire pack is strictly either `internal-repo` or `external-operational`
  const allCriteria = comprehensivePack.disciplines.flatMap((d) =>
    d.domains.flatMap((dom) => dom.categories.flatMap((c) => c.criteria))
  );
  for (const crit of allCriteria) {
    assert.ok(
      crit.evidenceSource === 'internal-repo' || crit.evidenceSource === 'external-operational',
      `Criterion '${crit.id}' missing valid evidenceSource ('${crit.evidenceSource}')`
    );
  }

  // Reject a criterion with an invalid/hybrid evidenceSource
  const invalidPack = JSON.parse(JSON.stringify(comprehensivePack));
  invalidPack.disciplines[0].domains[0].categories[0].criteria[0].evidenceSource = 'hybrid-both';
  const invalidCheck = validateRubricPack(invalidPack);
  assert.equal(invalidCheck.valid, false, 'Expected criterion with hybrid evidenceSource to fail schema validation.');

  // 3. Verify `filterRubricByEvidenceTrack` cleanly separates internal-repo vs external-operational criteria
  const internalOnlyPack = filterRubricByEvidenceTrack(comprehensivePack, 'internal');
  const externalOnlyPack = filterRubricByEvidenceTrack(comprehensivePack, 'external');

  const internalCrits = internalOnlyPack.disciplines.flatMap((d) =>
    d.domains.flatMap((dom) => dom.categories.flatMap((c) => c.criteria))
  );
  const externalCrits = externalOnlyPack.disciplines.flatMap((d) =>
    d.domains.flatMap((dom) => dom.categories.flatMap((c) => c.criteria))
  );

  assert.ok(internalCrits.every((c) => c.evidenceSource === 'internal-repo'));
  assert.ok(externalCrits.every((c) => c.evidenceSource === 'external-operational'));
  assert.ok(externalCrits.length >= 1, 'Expected at least 1 external-operational criterion.');

  // Notice that `ai-agent-development` appears in BOTH separated packs with the exact same Discipline ID!
  assert.ok(internalOnlyPack.disciplines.some((d) => d.id === 'ai-agent-development'));
  assert.ok(externalOnlyPack.disciplines.some((d) => d.id === 'ai-agent-development'));

  // 4. Verify connected dual-track evaluation and external report ingestion
  const probes = runAllProbes(ROOT_DIR);
  const extPayload = loadExternalOperationalEvidence(ROOT_DIR);
  const connected = evaluateConnectedEvidenceTracks(comprehensivePack, probes, extPayload, {
    targetRepo: { name: 'repo-scoring', path: ROOT_DIR }
  });

  assert.equal(connected.internalReport.evidenceTrack, 'internal-repo');
  assert.ok(connected.externalReport, 'Expected logically separated externalReport to be generated.');
  assert.equal(connected.externalReport.evidenceTrack, 'external-operational');

  const aiGrouping = connected.connectedGroupings.find((g) => g.disciplineId === 'ai-agent-development');
  assert.ok(aiGrouping, 'Expected ai-agent-development in connectedGroupings.');
  assert.equal(aiGrouping.isSplitTrack, true, 'Expected ai-agent-development to be recognized as a split-track discipline.');
  assert.ok(aiGrouping.internalRepoScore >= 8.0, `Expected internalRepoScore >= 8.0, got ${aiGrouping.internalRepoScore}`);
  assert.ok(aiGrouping.externalOperationalScore >= 8.0, `Expected externalOperationalScore >= 8.0, got ${aiGrouping.externalOperationalScore}`);
  assert.ok(aiGrouping.combinedGroupingScore >= 8.0, `Expected combinedGroupingScore >= 8.0, got ${aiGrouping.combinedGroupingScore}`);
}
