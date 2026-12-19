/**
 * Unit Tests: Collaborative Governance Loop, MVP Improvement Proposals &
 * Pioneer Workspace Portfolio Benchmark
 */

import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  auditCollaborativeLoopCompliance,
  generateMvpImprovementProposals,
  evaluateWorkspacePortfolio,
  generateMvpProposalDossierMarkdown,
  generatePresetPacks,
  runAllProbes,
  evaluateAndRollup
} from '../../src/node/index.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '../..');

export function runMvpProposalsAndPortfolioTests() {
  // 1. Collaborative Governance Loop Audit (8 stages)
  const loopAudit = auditCollaborativeLoopCompliance(ROOT_DIR);
  assert.equal(loopAudit.totalStages, 8, 'Expected 8 stages in the Human-Agent Collaborative Governance Loop.');
  assert.equal(loopAudit.passedStages, 8, 'Expected repo-scoring to pass all 8 collaborative loop stages.');
  assert.equal(loopAudit.loopComplianceScore, 10.0, 'Expected 10.0/10.0 collaborative loop compliance score.');

  // 2. Honest MVP Improvement Proposals Generation
  const { comprehensivePack } = generatePresetPacks();
  const probeResults = runAllProbes(ROOT_DIR);
  const report = evaluateAndRollup(comprehensivePack, probeResults, {
    targetRepo: { name: 'repo-scoring', path: ROOT_DIR }
  });

  const proposals = generateMvpImprovementProposals(report);
  assert.ok(proposals.length >= 6, `Expected at least 6 ranked MVP improvement proposals, got ${proposals.length}`);
  assert.equal(proposals[0].proposalId, 'PROP-01', 'Expected first proposal ID to be PROP-01');
  assert.ok(proposals[0].priorityScore >= proposals[proposals.length - 1].priorityScore, 'Expected proposals sorted by priorityScore descending');
  assert.ok(proposals[0].atomicTasks.length >= 1, 'Expected concrete atomic implementation tasks on PROP-01');
  assert.ok(proposals[0].whatIsBringingScoreDown.length > 15, 'Expected explicit detractor explanation on PROP-01');

  // 3. Multi-Repo Workspace Portfolio Evaluation
  const portfolio = evaluateWorkspacePortfolio(
    [
      { name: 'agentic-scorecard', role: '4-Level Governance Framework', path: ROOT_DIR }
    ],
    comprehensivePack,
    runAllProbes
  );
  assert.ok(portfolio.totalReposEvaluated >= 1, 'Expected at least repo-scoring evaluated in workspace portfolio.');
  assert.ok(portfolio.averagePortfolioScore >= 7.2, `Expected calibrated portfolio average score >= 7.2, got ${portfolio.averagePortfolioScore}`);

  // 4. Proposal Dossier Markdown Generation & Persisted File Verification
  const markdown = generateMvpProposalDossierMarkdown(report, proposals, loopAudit, portfolio);
  assert.ok(markdown.includes('PROP-01'), 'Expected PROP-01 in generated proposal dossier markdown');
  assert.ok(markdown.includes('8-Stage Human-Agent Collaborative Governance Loop'), 'Expected Collaborative Loop section in dossier');

  const privateDossierPath = path.join(ROOT_DIR, 'private', 'MVP_ASSESSMENT_AND_IMPROVEMENT_PROPOSALS.md');
  if (fs.existsSync(path.join(ROOT_DIR, 'private'))) {
    assert.ok(fs.existsSync(privateDossierPath), 'Expected internal proposal dossier to exist on disk');
  }
}
