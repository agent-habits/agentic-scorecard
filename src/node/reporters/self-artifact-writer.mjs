/**
 * Self-Scoring Artifact Persistence Helper (`src/node/bin/agentic-scorecard.mjs` companion).
 *
 * Writes runtime scoring reports cleanly into git-ignored `.repo-scoring/reports/`
 * by default, keeping `docs/` purely for static documentation. Only writes a
 * posture snapshot into a configured repo path when `commitPostureSnapshot: true`
 * (or `--commit-posture`) is explicitly enabled.
 */

import fs from 'node:fs';
import path from 'node:path';
import {
  generateScoringRegisterMarkdown,
  generateHtmlDashboard,
  generateStaticDocumentationSite,
  generateInstructionSetBundles,
  generateMvpProposalDossierMarkdown,
  auditCollaborativeLoopCompliance,
  generateMvpImprovementProposals,
  evaluateWorkspacePortfolio,
  runAllProbes
} from '../index.mjs';

function sanitizeSelfJson(payload, rootDir) {
  const norm = rootDir.replace(/\\/g, '/');
  const win = rootDir.replace(/\//g, '\\').replace(/\\/g, '\\\\');
  return JSON.stringify(payload, null, 2).replaceAll(norm, '.').replaceAll(win, '.') + '\n';
}

export function writeSelfScoreArtifacts({
  rootDir,
  currentReport,
  externalReport,
  updatedHistory,
  routineResult,
  activePack,
  staticAnalysisReport,
  provenanceLedger,
  ownerConfig = {},
  commitPosture = false
}) {
  const reportsDir = path.join(rootDir, '.repo-scoring', 'reports');
  fs.mkdirSync(reportsDir, { recursive: true });

  const reportJsonText = sanitizeSelfJson(currentReport, rootDir);
  const registerMd = generateScoringRegisterMarkdown(currentReport, routineResult.trend);

  fs.writeFileSync(path.join(reportsDir, 'self-score.report.json'), reportJsonText, 'utf8');
  if (externalReport) {
    fs.writeFileSync(path.join(reportsDir, 'external-operational.report.json'), sanitizeSelfJson(externalReport, rootDir), 'utf8');
  }
  if (staticAnalysisReport) {
    fs.writeFileSync(path.join(reportsDir, 'static-analysis.report.json'), sanitizeSelfJson(staticAnalysisReport, rootDir), 'utf8');
  }
  if (provenanceLedger) {
    fs.writeFileSync(path.join(reportsDir, 'assessment-provenance.ledger.json'), sanitizeSelfJson(provenanceLedger, rootDir), 'utf8');
  }

  fs.writeFileSync(path.join(reportsDir, 'self-score.history.json'), JSON.stringify(updatedHistory, null, 2) + '\n', 'utf8');
  fs.writeFileSync(path.join(reportsDir, 'SCORING_REGISTER.md'), registerMd, 'utf8');
  fs.writeFileSync(path.join(reportsDir, 'self-score.dashboard.html'), generateHtmlDashboard(currentReport, updatedHistory), 'utf8');

  if (commitPosture || ownerConfig?.commitPostureSnapshot === true) {
    const relPosture = String(ownerConfig?.postureSnapshotPath || '.scorecard/posture').replace(/^\/+|\/+$/g, '');
    const postureDir = path.join(rootDir, relPosture);
    fs.mkdirSync(postureDir, { recursive: true });
    fs.writeFileSync(path.join(postureDir, 'self-score.report.json'), reportJsonText, 'utf8');
    fs.writeFileSync(path.join(postureDir, 'SCORING_REGISTER.md'), registerMd, 'utf8');
  }

  generateStaticDocumentationSite(currentReport, path.join(rootDir, 'docs/site'));
  generateInstructionSetBundles(rootDir, path.join(rootDir, 'docs/site', 'downloads'));

  const dossierPath = path.join(reportsDir, 'MVP_ASSESSMENT_AND_IMPROVEMENT_PROPOSALS.md');
  const loopAudit = auditCollaborativeLoopCompliance(rootDir);
  const proposals = generateMvpImprovementProposals(currentReport);
  const portfolio = evaluateWorkspacePortfolio(
    [
      { name: 'agentic-scorecard', role: '4-Level Governance & Scoring Framework', path: rootDir }
    ],
    activePack,
    runAllProbes
  );

  fs.writeFileSync(path.join(reportsDir, 'workspace-portfolio.report.json'), JSON.stringify(portfolio, null, 2) + '\n', 'utf8');
  fs.writeFileSync(dossierPath, generateMvpProposalDossierMarkdown(currentReport, proposals, loopAudit, portfolio), 'utf8');
}
