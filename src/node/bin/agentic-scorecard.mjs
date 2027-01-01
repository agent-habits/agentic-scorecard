#!/usr/bin/env node
/**
 * repo-score CLI — 4-Level Hierarchical Governance & Repository Scoring Runner
 *
 * Supports:
 *   - 4 Canonical Routines (--mode once | periodic | pr-diff | ticket-intent, --cadence daily|weekly|release)
 *   - 5-Gear Adaptive Sliding Scale (--profile lite|standard|comprehensive, --no-llm / --static-only, --llm-config <json>)
 *   - Static Code Analyzer Outcome Bridge & Methodical Provenance Ledger (docs/reports/assessment-provenance.ledger.json)
 *   - Dual-Track Evidence Separation (--evidence-track internal | external | combined, --external-data <json>)
 *   - Ticket Brief Verification & Collateral Impact (--ticket <id>, --ticket-file <path>, --target-disciplines <ids>)
 *   - 3-Tier Scoped Customizations & Instruction Bundle Exporter (--export-bundle <dir> / --init <dir>)
 */

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  validateRubricPack, evaluateAndRollup, appendToHistoryLedger, runAllProbes, resolveCriterionContext,
  buildAgentJudgePrompt, buildAdversarialChallengePrompt, buildAllDisciplines, filterRubricByScopeAndDepth,
  applyRepoOwnerCustomizations, evaluateScopedModules, runScoringRoutine, filterRubricByEvidenceTrack,
  loadExternalOperationalEvidence, evaluateConnectedEvidenceTracks, exportInstructionBundleToDirectory,
  discoverAndEvaluateStaticAnalyzers, buildAssessmentProvenanceLedger, buildLlmEndpointConfigFromEnv,
  resolveSlidingScaleGear, orchestrateScriptedLlmScoring, migrateRubricPack, migrateOwnerConfig,
  writePresetFiles, prepareCalibratedEvaluation, RubricStore
} from '../index.mjs';
import { writeSelfScoreArtifacts } from '../reporters/self-artifact-writer.mjs';
import { emitNodeFormattedReport } from '../reporters/machine-readable-exporter.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '../../..');

function parseArgs(argv) {
  const args = {
    self: false,
    target: ROOT_DIR,
    mode: 'once',
    cadence: 'weekly',
    evidenceTrack: 'internal',
    externalDataFile: null,
    ticketId: null,
    ticketFile: null,
    targetDisciplines: null,
    profile: 'comprehensive',
    noLlm: false,
    llmConfigFile: null,
    disciplines: null,
    domains: null,
    allDisciplines: false,
    sdlcStage: null,
    enforceAdversarial: true,
    noWrite: false,
    check: false,
    minScore: 6.5,
    strictness: null,
    horizon: null,
    promptCriterion: null,
    adversarialPromptCriterion: null,
    migrateFile: null,
    exportBundleDir: null,
    format: null,
    outputPath: null,
    help: false
  };

  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--self') { args.self = true; args.target = ROOT_DIR; args.profile = 'comprehensive'; }
    else if (a === '--target' && argv[i + 1]) args.target = path.resolve(argv[++i]);
    else if (a === '--mode' && argv[i + 1]) args.mode = argv[++i];
    else if (a === '--cadence' && argv[i + 1]) args.cadence = argv[++i];
    else if (a === '--evidence-track' && argv[i + 1]) args.evidenceTrack = argv[++i];
    else if (a === '--external-data' && argv[i + 1]) args.externalDataFile = path.resolve(argv[++i]);
    else if (a === '--ticket' && argv[i + 1]) args.ticketId = argv[++i];
    else if (a === '--ticket-file' && argv[i + 1]) args.ticketFile = path.resolve(argv[++i]);
    else if (a === '--target-disciplines' && argv[i + 1]) args.targetDisciplines = argv[++i].split(',').map((s) => s.trim()).filter(Boolean);
    else if (a === '--profile' && argv[i + 1]) args.profile = argv[++i];
    else if (a === '--format' && argv[i + 1]) args.format = argv[++i];
    else if ((a === '--output' || a === '-o') && argv[i + 1]) args.outputPath = argv[++i];
    else if (a === '--no-llm' || a === '--static-only') args.noLlm = true;
    else if (a === '--llm-config' && argv[i + 1]) args.llmConfigFile = path.resolve(argv[++i]);
    else if (a === '--disciplines' && argv[i + 1]) args.disciplines = argv[++i].split(',').map((s) => s.trim()).filter(Boolean);
    else if (a === '--domains' && argv[i + 1]) args.domains = argv[++i].split(',').map((s) => s.trim()).filter(Boolean);
    else if (a === '--all-disciplines') args.allDisciplines = true;
    else if (a === '--sdlc' && argv[i + 1]) args.sdlcStage = argv[++i];
    else if (a === '--no-write') args.noWrite = true;
    else if (a === '--commit-posture') args.commitPosture = true;
    else if (a === '--check') args.check = true;
    else if (a === '--min-score' && argv[i + 1]) args.minScore = Number(argv[++i]);
    else if (a === '--strictness' && argv[i + 1]) args.strictness = argv[++i];
    else if (a === '--horizon' && argv[i + 1]) args.horizon = argv[++i];
    else if (a === '--prompt' && argv[i + 1]) args.promptCriterion = argv[++i];
    else if (a === '--adversarial-prompt' && argv[i + 1]) args.adversarialPromptCriterion = argv[++i];
    else if (a === '--migrate' && argv[i + 1]) args.migrateFile = path.resolve(argv[++i]);
    else if ((a === '--export-bundle' || a === '--init') && argv[i + 1]) args.exportBundleDir = path.resolve(argv[++i]);
    else if (a === '--help' || a === '-h') args.help = true;
  }
  return args;
}

function loadAndFilterRubric(args) {
  const store = new RubricStore(ROOT_DIR);
  let basePack;
  if (store.isHierarchical) {
    basePack = store.loadTierPack('comprehensive', true);
  } else {
    const presetFile = path.join(ROOT_DIR, 'rubrics', 'presets', 'comprehensive.rubric.json');
    if (!fs.existsSync(presetFile)) writePresetFiles();
    basePack = JSON.parse(fs.readFileSync(presetFile, 'utf8'));
  }

  if (args.allDisciplines || (args.disciplines && args.disciplines.some((id) => !basePack.disciplines.some((d) => d.id === id)))) {
    basePack.disciplines = buildAllDisciplines({ includeExtended: true });
  }

  const ownerConfigPath = fs.existsSync(path.join(args.target, 'agentic-scorecard.config.json'))
    ? path.join(args.target, 'agentic-scorecard.config.json')
   : path.join(args.target, 'repo-score.config.json');
  const ownerConfig = fs.existsSync(ownerConfigPath) ? JSON.parse(fs.readFileSync(ownerConfigPath, 'utf8')): {};
  basePack = applyRepoOwnerCustomizations(basePack, ownerConfig);

  return {
    rubricPack: filterRubricByScopeAndDepth(basePack, {
      depth: args.profile,
      disciplines: args.disciplines,
      domains: args.domains
    }),
    ownerConfig
  };
}

export function executeCli(argv = process.argv.slice(2)) {
  const args = parseArgs(argv);

  if (args.help) {
    console.log(
      [
        'repo-score — Human-Above-the-Loop Repository Governance & Scoring CLI',
        '',
        'Routines (--mode), Sliding Scale (--profile / --no-llm / --llm-config) & Evidence Tracks:',
        '  --mode once | periodic | pr-diff | ticket-intent',
        '  --no-llm | --static-only                         Run 100% deterministic static code analyzers & probes ($0 LLM cost)',
        '  --llm-config <path>                              Script-controlled LLM endpoint configuration JSON',
        '  --evidence-track internal | external | combined  Separate local repo vs external operational data',
        '  --export-bundle <dir> | --init <dir>             Scaffold Agent Skill, Rule, AGENTS.md & config into target dir',
        '  --self                                           Grade agentic-scorecard against itself (writes register, provenance & bundles)'
      ].join('\n')
    );
    return { exitCode: 0 };
  }

  if (args.exportBundleDir) {
    const exported = exportInstructionBundleToDirectory(ROOT_DIR, args.exportBundleDir);
    console.log(
      `[repo-score] Exported Agent Instruction Set Bundle (v${exported.version}) to ${exported.destination}: ${exported.filesWritten.join(', ')}`
    );
    return { exitCode: 0, exportedBundle: exported };
  }

  if (args.migrateFile) {
    const raw = JSON.parse(fs.readFileSync(args.migrateFile, 'utf8'));
    const isRubric = Array.isArray(raw.disciplines);
    const res = isRubric ? migrateRubricPack(raw): migrateOwnerConfig(raw);
    console.log(
      `[repo-score] Migrated ${isRubric ? 'Rubric Pack': 'Owner Config'} from v${res.fromVersion} -> v${res.toVersion}: ${res.stepsApplied.join(' ')}`
    );
    return { exitCode: 0, migrationResult: res };
  }

  const { rubricPack: fullScopedPack, ownerConfig } = loadAndFilterRubric(args);
  const schemaCheck = validateRubricPack(fullScopedPack);
  if (!schemaCheck.valid) {
    console.error('Rubric Pack Schema Validation Failed:', schemaCheck.errors);
    return { exitCode: 1 };
  }

  const rawProbeResults = runAllProbes(args.target);
  const effStrict = args.strictness || ownerConfig.scoringStrictness || 'enterprise-strict';
  const effHorizon = args.horizon || ownerConfig.planningHorizon || 'next-step';
  const { rubricPack: calScopedPack, probeResults } = prepareCalibratedEvaluation(fullScopedPack, rawProbeResults, effStrict);
  const staticAnalysisReport = discoverAndEvaluateStaticAnalyzers(args.target, probeResults);

  if (args.promptCriterion) {
    console.log(buildAgentJudgePrompt(fullScopedPack, args.promptCriterion));
    return { exitCode: 0 };
  }

  if (args.adversarialPromptCriterion) {
    const ctx = resolveCriterionContext(fullScopedPack, args.adversarialPromptCriterion);
    if (!ctx) {
      console.error(`Criterion '${args.adversarialPromptCriterion}' not found.`);
      return { exitCode: 1 };
    }
    console.log(buildAdversarialChallengePrompt(ctx, probeResults[args.adversarialPromptCriterion]));
    return { exitCode: 0 };
  }

  const llmConfig =
    args.llmConfigFile && fs.existsSync(args.llmConfigFile)
      ? JSON.parse(fs.readFileSync(args.llmConfigFile, 'utf8'))
     : ownerConfig.llmEndpoints || (!args.noLlm && !args.self ? buildLlmEndpointConfigFromEnv(args.target): null);

  const slidingScaleGear = resolveSlidingScaleGear(args.profile, {
    noLlm: args.noLlm,
    hasLlmEndpoints: Boolean(llmConfig)
  });

  const activePack = filterRubricByEvidenceTrack(calScopedPack, args.evidenceTrack);
  let provenanceLedger = buildAssessmentProvenanceLedger(args.target, activePack, probeResults, staticAnalysisReport, null);
  let llmOrchestration = null;

  if (slidingScaleGear.useLlmEndpoints && llmConfig) {
    llmOrchestration = orchestrateScriptedLlmScoring(activePack, provenanceLedger, probeResults, llmConfig);
    provenanceLedger = buildAssessmentProvenanceLedger(args.target, activePack, probeResults, staticAnalysisReport, llmOrchestration);
  }

  const targetName = path.basename(args.target);
  const reportsDir = path.join(ROOT_DIR, '.repo-scoring', 'reports');
  const reportJsonPath = path.join(reportsDir, 'self-score.report.json');
  const historyJsonPath = path.join(reportsDir, 'self-score.history.json');

  const previousReport =
    fs.existsSync(reportJsonPath) && (args.self || args.target === ROOT_DIR)
      ? JSON.parse(fs.readFileSync(reportJsonPath, 'utf8'))
     : null;
  const existingHistory =
    fs.existsSync(historyJsonPath) && (args.self || args.target === ROOT_DIR)
      ? JSON.parse(fs.readFileSync(historyJsonPath, 'utf8'))
     : [];

  const timestamp = '2026-11-22T15:55:00.000Z';
  const externalPayload = loadExternalOperationalEvidence(args.target, args.externalDataFile);

  const { internalReport, externalReport, connectedGroupings } = evaluateConnectedEvidenceTracks(
    calScopedPack,
    probeResults,
    externalPayload,
    {
      targetRepo: { name: targetName, path: args.target.replace(/\\/g, '/') },
      timestamp,
      enforceAdversarialCaps: args.enforceAdversarial,
      sdlcStage: args.sdlcStage,
      ownerConfig
    }
  );

  const currentReport =
    args.evidenceTrack === 'external' && externalReport
      ? externalReport
     : args.evidenceTrack === 'combined'
      ? evaluateAndRollup(
          activePack,
          { ...probeResults, ...(externalPayload.criteriaEvaluations || {}) },
          { targetRepo: { name: targetName, path: args.target.replace(/\\/g, '/') }, timestamp, enforceAdversarialCaps: args.enforceAdversarial, sdlcStage: args.sdlcStage }
        )
     : internalReport;

  currentReport.moduleReports = evaluateScopedModules(args.target, ownerConfig);
  currentReport.connectedEvidenceTracks = connectedGroupings;
  currentReport.slidingScaleGear = slidingScaleGear;
  currentReport.calibration = { strictness: effStrict, horizon: effHorizon };
  currentReport.staticAnalysisSummary = {
    analyzerCount: staticAnalysisReport.analyzerCount,
    allAnalyzersPassed: staticAnalysisReport.allAnalyzersPassed,
    evaluatedWithoutLlmCount: provenanceLedger.summary.evaluatedWithoutLlmCount,
    evaluatedWithScriptedLlmCount: provenanceLedger.summary.evaluatedWithScriptedLlmCount
  };

  let ticketBrief = null;
  if (args.ticketFile && fs.existsSync(args.ticketFile)) {
    ticketBrief = JSON.parse(fs.readFileSync(args.ticketFile, 'utf8'));
  } else if (args.ticketId) {
    ticketBrief = {
      ticketId: args.ticketId,
      title: `Task ${args.ticketId} Execution`,
      targetDisciplines: args.targetDisciplines || ['engineering-design', 'product'],
      expectedDeliverables: [],
      requiredMethodology: { requireGatekeepersPass: true, requireAdversarialPass: true, requireBacklogOrAdrTrace: true }
    };
  }

  const routineResult = runScoringRoutine({
    mode: args.mode,
    cadence: args.cadence,
    baselineReport: previousReport,
    currentReport,
    historyLedger: existingHistory,
    ticketBrief,
    targetDir: args.target
  });

  currentReport.routine = routineResult;
  const updatedHistory = appendToHistoryLedger(existingHistory, currentReport, 'v1.0.0');

  if (!args.noWrite && args.self) {
    writeSelfScoreArtifacts({
      rootDir: ROOT_DIR, currentReport, externalReport, updatedHistory, routineResult, activePack,
      staticAnalysisReport, provenanceLedger, ownerConfig, commitPosture: Boolean(args.commitPosture)
    });
  }

  const s = currentReport.summary;
  if (!emitNodeFormattedReport(currentReport, { format: args.format, outputPath: args.outputPath })) {
    console.log(
      `[repo-score] Gear: ${slidingScaleGear.gear} (${slidingScaleGear.id}) | Mode: ${routineResult.mode} (${routineResult.verdict}) | Static Analyzers: ${staticAnalysisReport.analyzerCount} PASS | Target: ${targetName} | Score: ${s.finalScore.toFixed(2)}/10.00 (${s.normalizedPercentage.toFixed(1)}%)`
    );
  }

  const failedRoutine = ['GATE_FAILED', 'DEGRADATION_ALERT', 'PR_BLOCKED', 'TICKET_MISALIGNED'].includes(routineResult.verdict);
  if (args.check && (!s.gatekeepersPassed || s.finalScore < args.minScore || !s.adversarialAuditPassed || failedRoutine)) {
    console.error('[repo-score] Governance Check Failed:', routineResult.summaryText);
    return { exitCode: 1, report: currentReport, provenanceLedger, staticAnalysisReport, llmOrchestration };
  }

  return { exitCode: 0, report: currentReport, externalReport, provenanceLedger, staticAnalysisReport, llmOrchestration };
}

if (process.argv[1] === __filename) {
  const res = executeCli();
  if (res.exitCode !== 0) process.exit(res.exitCode);
}
