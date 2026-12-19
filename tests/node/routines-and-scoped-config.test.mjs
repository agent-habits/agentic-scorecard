/**
 * Unit Tests: Four Scoring Routines (`once`, `periodic`, `pr-diff`, `ticket-intent`),
 * Multi-Dimensional Collateral Impact Matrix, and 3-Tier Scoped Module Overrides.
 */

import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  runScoringRoutine,
  evaluateTicketIntentAlignment,
  analyzeMultiDimensionalCollateralImpact
} from '../../src/node/core/routine-runner.mjs';
import {
  applyRepoOwnerCustomizations,
  evaluateScopedModules
} from '../../src/node/core/scoped-config-resolver.mjs';
import { generatePresetPacks } from '../../src/node/presets/generate-presets.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '../..');

export function runRoutinesAndScopedConfigTests() {
  const baselineReport = {
    summary: { finalScore: 9.5, normalizedPercentage: 95.0, tierLabel: 'S-Tier', gatekeepersPassed: true, adversarialAuditPassed: true },
    disciplines: [
      { id: 'product', title: 'Product Strategy', score: 9.0 },
      { id: 'reliability', title: 'Reliability & Security', score: 9.8 },
      { id: 'engineering-design', title: 'Engineering Design', score: 9.7 }
    ],
    topDetractors: []
  };

  // 1. Multi-Dimensional Collateral Impact: feature engineer boosts Product (+0.8) but introduces a Security/Reliability regression (-1.6)
  const collateralCandidateReport = {
    summary: { finalScore: 9.0, normalizedPercentage: 90.0, tierLabel: 'S-Tier', gatekeepersPassed: true, adversarialAuditPassed: true },
    disciplines: [
      { id: 'product', title: 'Product Strategy', score: 9.8 }, // Improved primary target!
      { id: 'reliability', title: 'Reliability & Security', score: 8.2 }, // Collateral damage!
      { id: 'engineering-design', title: 'Engineering Design', score: 9.7 }
    ],
    topDetractors: [
      { disciplineId: 'reliability', criterionId: 'rel.sec.boundary-and-secret-hygiene', issue: 'Unsafe eval introduced by feature PR' }
    ]
  };

  const collateral = analyzeMultiDimensionalCollateralImpact(
    baselineReport,
    collateralCandidateReport,
    ['product']
  );
  assert.equal(collateral.collateralDamageDetected, true, 'Expected collateral damage in Reliability/Security to be flagged.');
  assert.ok(collateral.collateralWarnings[0].includes('Reliability & Security'));

  // 2. PR-Diff routine blocks PR when collateral damage is detected
  const prRoutine = runScoringRoutine({
    mode: 'pr-diff',
    baselineReport,
    currentReport: collateralCandidateReport
  });
  assert.equal(prRoutine.verdict, 'PR_BLOCKED', 'Expected pr-diff mode to block PR on collateral regression.');

  // 3. Ticket-Intent routine verifies deliverables, methodology, and backlog trace
  const healthyCandidate = {
    ...baselineReport,
    summary: {
      ...baselineReport.summary,
      failedGatekeepers: [],
      adversarialChallengesCount: 0
    }
  };

  const ticketBrief = {
    ticketId: 'TASK-11',
    title: 'Multi-Repo Workspace Batch Runner',
    targetDisciplines: ['engineering-design', 'product'],
    expectedDeliverables: ['src/node/core/routine-runner.mjs', 'src/node/core/scoped-config-resolver.mjs'],
    requiredMethodology: {
      requireGatekeepersPass: true,
      requireAdversarialPass: true,
      requireBacklogOrAdrTrace: true
    }
  };

  const cleanupTmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'agentic-scorecard-ticket-'));
  fs.mkdirSync(path.join(cleanupTmpDir, 'src', 'node', 'core'), { recursive: true });
  fs.mkdirSync(path.join(cleanupTmpDir, 'docs'), { recursive: true });
  fs.writeFileSync(path.join(cleanupTmpDir, 'src', 'node', 'core', 'routine-runner.mjs'), '// stub\n');
  fs.writeFileSync(path.join(cleanupTmpDir, 'src', 'node', 'core', 'scoped-config-resolver.mjs'), '// stub\n');
  fs.writeFileSync(path.join(cleanupTmpDir, 'docs', 'BACKLOG.md'), '# Backlog\n- TASK-11: Multi-Repo Workspace Batch Runner\n');
  const ticketTarget = cleanupTmpDir;

  try {
    const ticketRoutine = runScoringRoutine({
      mode: 'ticket-intent',
      baselineReport,
      currentReport: healthyCandidate,
      ticketBrief,
      targetDir: ticketTarget
    });
    assert.equal(ticketRoutine.verdict, 'TICKET_FULFILLED', 'Expected valid ticket brief with existing deliverables to pass.');
    assert.equal(ticketRoutine.ticketAlignment.overallAlignmentScore, 10.0);

    // Missing deliverable fails ticket-intent routine
    const badTicketAlign = evaluateTicketIntentAlignment(
      { ...ticketBrief, expectedDeliverables: ['src/node/core/non-existent-file.mjs'] },
      healthyCandidate,
      ticketTarget,
      baselineReport
    );
    assert.equal(badTicketAlign.passedBrief, false);
    assert.equal(badTicketAlign.missingDeliverables.length, 1);
  } finally {
    if (cleanupTmpDir) fs.rmSync(cleanupTmpDir, { recursive: true, force: true });
  }

  // 4. 3-Tier Hierarchical Rubric Customization & Scoped Subdirectory Modules
  const { comprehensivePack } = generatePresetPacks();
  const customized = applyRepoOwnerCustomizations(comprehensivePack, {
    ownerDocsToFollow: ['CUSTOM_OWNER_GUIDE.md'],
    disciplineWeights: { 'engineering-design': 2.5 }
  });
  assert.equal(customized.disciplines[0].weight, 2.5);
  assert.ok(customized.disciplines[0].docsToFollow.includes('CUSTOM_OWNER_GUIDE.md'));

  const moduleReports = evaluateScopedModules(ROOT_DIR);
  assert.ok(moduleReports.length >= 5, 'Expected 5 scoped module reporting lines.');
  assert.ok(moduleReports.every((m) => m.status === 'PASS'), 'Expected all scoped modules in repo-scoring to PASS.');
  const coreModule = moduleReports.find((m) => m.path === 'src/node/core');
  assert.equal(coreModule.hasLocalConfigFile, true, 'Expected src/node/core/.repo-score.json local override to be detected.');
  assert.equal(coreModule.maxFileLinesLimit, 320);
}
