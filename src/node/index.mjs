/**
 * Public Programmatic API for Agentic Scorecard (@agent-habits/agentic-scorecard).
 */

export {
  FRAMEWORK_VERSION,
  FRAMEWORK_NAME,
  AGENT_HABITS_FAMILY,
  AGENT_HABITS_HOMEPAGE,
  CREATOR_NAME,
  CREATOR_URL,
  ORIGIN_INSPIRATION
} from './core/version.mjs';
export { validateRubricPack, validateScoreReport } from './core/schema-validator.mjs';
export { resolveCriterionContext, buildAgentJudgePrompt } from './core/persona-resolver.mjs';
export { auditCriterionEvaluation, buildAdversarialChallengePrompt } from './core/adversarial-auditor.mjs';
export {
  assessRepositoryMaturity,
  prioritizeNextSteps,
  inferRiskCategory,
  RISK_CATEGORY_WEIGHTS,
  SDLC_STAGE_MULTIPLIERS
} from './core/prioritization-engine.mjs';
export {
  applyRepoOwnerCustomizations,
  evaluateScopedModules
} from './core/scoped-config-resolver.mjs';
export {
  runScoringRoutine,
  evaluateTicketIntentAlignment,
  analyzeMultiDimensionalCollateralImpact,
  VALID_ROUTINES,
  VALID_CADENCES
} from './core/routine-runner.mjs';
export {
  filterRubricByEvidenceTrack,
  loadExternalOperationalEvidence,
  evaluateConnectedEvidenceTracks,
  VALID_EVIDENCE_TRACKS
} from './core/evidence-track-engine.mjs';
export {
  CURRENT_SCHEMA_VERSION,
  SUPPORTED_SCHEMA_VERSIONS,
  computeVersionProvenance,
  migrateRubricPack,
  migrateOwnerConfig
} from './core/version-migration-engine.mjs';
export { evaluateAndRollup, classifyTier } from './core/rollup-engine.mjs';
export { STRICTNESS_PRESETS, HORIZON_PRESETS, applyStrictnessCalibration, prepareCalibratedEvaluation, computeRealisticCriterionTarget, selectSprintCriteriaIds } from './core/calibration.mjs';
export { compareScoreReports, appendToHistoryLedger } from './core/trend-analyzer.mjs';
export { runAllProbes } from './probes/repo-probes.mjs';
export { generateScoringRegisterMarkdown } from './reporters/markdown-reporter.mjs';
export { generateHtmlDashboard } from './reporters/html-dashboard-reporter.mjs';
export { generateStaticDocumentationSite } from './reporters/static-site-generator.mjs';
export {
  SCORES_CSV_HEADERS,
  SCORECARD_CSV_HEADERS,
  toYaml,
  renderPureScoresCsv,
  renderScorecardCsv,
  resolveNodeFormat,
  formatNodeReport,
  emitNodeFormattedReport
} from './reporters/machine-readable-exporter.mjs';
export {
  generateInstructionSetBundles,
  exportInstructionBundleToDirectory
} from './reporters/instruction-bundle-generator.mjs';
export { generateMvpProposalDossierMarkdown } from './reporters/proposal-dossier-reporter.mjs';
export {
  COLLABORATIVE_LOOP_STAGES,
  auditCollaborativeLoopCompliance,
  generateMvpImprovementProposals,
  evaluateWorkspacePortfolio
} from './core/proposal-and-portfolio-engine.mjs';
export {
  discoverAndEvaluateStaticAnalyzers,
  buildAssessmentProvenanceLedger
} from './core/static-analyzer-and-provenance-engine.mjs';
export {
  SLIDING_SCALE_GEARS,
  loadDotEnvConfig,
  buildLlmEndpointConfigFromEnv,
  resolveSlidingScaleGear,
  validateLlmEndpointConfig,
  buildCompatibleHttpRequestPayload,
  orchestrateScriptedLlmScoring
} from './core/llm-endpoint-orchestrator.mjs';
export {
  buildAllDisciplines,
  filterRubricByScopeAndDepth,
  generatePresetPacks,
  writePresetFiles
} from './presets/generate-presets.mjs';
export {
  parseRubricMarkdown,
  mergeRubricExtensions,
  filterDisciplinesByTier,
  compileRubricsFromSource,
  buildEvaluationPlanLock,
  auditEvaluationPlanLock,
  computeCanonicalRubricFingerprint
} from './core/rubric-compiler.mjs';
export { RubricStore } from './core/rubric-store.mjs';
