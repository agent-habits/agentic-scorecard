/* Auto-generated from src/portal/api-schema/*.schema.json via `npm run gen:types`. Do not edit manually. */
import type { FindingCollector } from './platform-client';
import type { HierarchicalRollupSummary } from './components-client';

export interface ApiEnvelope {
  apiVersion: string;
  generatedAt: string;
  source: "saved-run" | "live" | "cache";
}

export interface HealthResponse extends ApiEnvelope {
  status: "ok" | "degraded";
  portalVersion: string;
  portalMode?: "legacy" | "next";
  rubricFingerprint: string;
  buildId?: string;
  workspaces: number;
  distReady?: boolean;
}

export interface FindingCheckedSignal { label: string; status: 'met' | 'missing' | 'check'; detail: string; howTo: string; }
export interface FindingRankMilestones {
  currentRank: number; currentStage: string; nextRank: number; nextStage: string;
  nextSummary: string; nextHowTo: string; targetRank: number; targetStage: string; targetSummary: string;
}
export interface FindingGuidance {
  whyItMatters: string; howItIsScored: string; checkedSignals: FindingCheckedSignal[];
  rankMilestones?: FindingRankMilestones | null; improvementPlan: string[]; rubricUrl: string;
}

export interface Finding {
  id: string;
  repo: string;
  type: "required_check" | "criterion_gap" | "component_anomaly" | "structural_lint" | "operational_gap";
  severity: "critical" | "high" | "medium" | "low";
  status: "open" | "accepted_risk" | "dismissed" | "hidden" | "not_applicable" | "resolved" | "exported";
  statusReason?: string;
  contentHash?: string; movedFromPath?: string; previousPaths?: string[]; labels?: string[];
  criterionScore?: number | null; criterionRank?: number | null; criterionTotal?: number | null;
  appliesToScope?: "applicable" | "not_applicable";
  actionGroupId?: string; actionGroupTitle?: string; actionSubId?: string; actionSubTitle?: string; actionSummary?: string;
  firstSeenAt?: string; lastSeenAt?: string; seenCount?: number; resolvedAt?: string | null;
  ruleId: string;
  title: string;
  disciplineId?: string;
  disciplineTitle?: string;
  domainId?: string;
  domainTitle?: string;
  categoryId?: string;
  criterionId?: string;
  component?: string;
  directory?: string;
  file?: string;
  path?: string;
  lineBucket?: number;
  score?: number | null;
  targetScore?: number | null;
  scoreDelta?: number;
  priorityIndex: number;
  effort: "S" | "M" | "L";
  effortTier?: "simple" | "moderate" | "complicated" | "rewrite";
  effortLabel?: string;
  valueBand?: "quick_win" | "high" | "medium" | "low";
  valueLabel?: string;
  valueRationale?: string;
  plainSummary?: { headline: string; whatWeFound: string; whyItMatters: string; whatToDo: string };
  guidance?: FindingGuidance;
  nextSteps?: string[];
  roiScore?: number;
  estimatedGain: number;
  evidence: Array<string>;
  remediation: string;
  actions: Array<Record<string, unknown>>;
}

export interface FindingsListResponse extends ApiEnvelope {
  items: Array<Finding>;
  total: number;
  page: number;
  pageSize: number;
  facets: Record<string, unknown>;
  queryError?: string | null;
  summary?: {
    totalEstimatedGain: number;
    avgScoreDelta: number;
    quickWinsCount: number;
    highValueCount?: number;
    hiddenTrivialCount?: number;
    effortCounts?: Record<string, number>;
    valueCounts?: Record<string, number>;
  };
}

export interface DecisionPolicyConfig {
  enabled: boolean;
  mode: 'observe-only' | 'advisory' | 'enforced';
  blockBelowScore: number;
  holdBelowScore: number;
  blockOnGatekeeperGap: boolean;
}

export interface PolicyDecisionEvaluation {
  enabled: boolean;
  mode: string;
  decision: string | null;
  label: string;
  tone: string;
  triggeredRules: string[];
  summary: string;
}

export interface ScoringBreakdown {
  hasAiReview: boolean;
  modeLabel: string;
  deterministicScore: number | null;
  aiReviewScore: number | null;
  mergedScore: number | null;
  weights: { deterministic: number; aiReview: number };
  primaryModel?: string | null;
  adversarialModel?: string | null;
  arbiterModel?: string | null;
  batchesExecuted: number;
  lastAiRun?: { runId: string; createdAt: string; liveScore: number; hybridScore: number; staticScore: number } | null;
}

export interface ObservationalPosture {
  status: string;
  label: string;
  tone: string;
  score: number | null;
  referenceScore: number;
  failedGatekeepersCount: number;
  failedGatekeepers: string[];
  openFindings: number;
  highOrCriticalFindings: number;
  summary: string;
  observations: string[];
}

export interface ToolingPostureCategory {
  id: string;
  title: string;
  role: 'prescribe-and-govern' | 'executed-by-scorecard';
  status: 'detected' | 'partial' | 'recommended';
  detectedItems: string[];
  operationalNote: string;
  recommendedFreeTools: string[];
}

export interface ToolingPosture {
  executionModel: string;
  executionNote: string;
  detectedCategoriesCount: number;
  totalCategories: number;
  categories: ToolingPostureCategory[];
}

export interface PortfolioPostureSummary {
  referenceScore: number;
  repoCount: number;
  avgMergedScore: number | null;
  avgDeterministicScore: number | null;
  avgAiReviewScore: number | null;
  aiReviewedCount: number;
  onTargetCount: number;
  belowReferenceCount: number;
  gatekeeperGapReposCount: number;
  highFindingsTotal: number;
  decisionPolicy: DecisionPolicyConfig & { triggeredCount: number; enforcedBlockCount: number };
}

export interface TopNextAction extends Finding {
  rank: number;
  affectedRepoCount?: number;
}

export interface TopNextActionsSummary {
  items: Array<TopNextAction>;
  totalOpen: number;
  highValueTotal: number;
  hiddenLowOrTrivialCount: number;
}

export interface PortfolioResponse extends ApiEnvelope {
  verdict: Record<string, unknown>;
  portfolioPosture?: PortfolioPostureSummary;
  decisionPolicy?: DecisionPolicyConfig & { triggeredCount?: number; enforcedBlockCount?: number };
  repos: Array<Record<string, unknown>>;
  topFindings: Array<Finding>;
  topNextActions?: TopNextActionsSummary;
  topCollectors?: FindingCollector[];
  topActionCollectors?: FindingCollector[];
  heatmap: Array<Record<string, unknown>>;
}

export interface LiveLlmSummary {
  enabled: boolean;
  scanMode: string;
  hybridScore: number | null;
  staticBaselineScore: number | null;
  liveModelScore: number | null;
  primaryModel: string | null;
  adversarialModel: string | null;
  arbiterModel: string | null;
  batchesExecuted: number;
  totalPromptTokens: number;
  totalOutputTokens: number;
  verdict: string | null;
  batchReviews: Array<{ batchId?: string; group?: string; score?: number; verdict?: string; proposedChange?: string; filesCount?: number; inferenceMs?: number }>;
}

export interface ScanTelemetry {
  whyItWasFast: string;
  files: {
    totalRepoFiles: number; evaluatedFiles: number; excludedByConfigCount: number; staticCoveragePct: number;
    authoredFiles: number; authoredEvaluated: number; authoredCoveragePct: number;
    totalBytes: number; totalKb: number; totalLinesScanned: number; totalChunks: number;
    chunksCached: number; chunksFresh: number; linesDropped: number;
    largestFiles: Array<{ path: string; bytes: number; kb: number; directory: string }>;
  };
  timings: {
    fileDiscoveryMs: number; probesMs: number; staticAnalyzersMs: number; astLintMs: number; rollupMs: number;
    staticPipelineMs: number; liveLlmMs: number; totalEndToEndMs: number;
    avgMsPerFile: number; filesPerSec: number; peakMemoryKb: number;
  };
  llmCoverage: {
    enabled: boolean; provider?: string | null; primaryModel?: string | null; adversarialModel?: string | null; arbiterModel?: string | null;
    totalFilesQueued: number; filesSentToLlm: number; llmFileCoveragePct: number;
    batchesExecuted: number; totalBatchesAvailable: number; llmBatchCoveragePct: number;
    promptTokens: number; outputTokens: number; verdict?: string | null;
    staticBaselineScore?: number | null; liveModelScore?: number | null; hybridScore?: number | null;
  };
  rubricCoverage: {
    disciplinesCount: number; domainsCount: number; categoriesCount: number; criteriaEvaluated: number;
    gatekeepersTotal: number; gatekeepersFailed: number; excludedDisciplinesCount: number;
    perDiscipline: Array<{ id: string; title: string; score: number; domainsCount: number; categoriesCount: number; criteriaCount: number; gatekeepersFailed: number }>;
  };
  directoryBreakdown: Array<{ directory: string; totalFiles: number; evaluatedFiles: number; coveragePercentage: number; totalBytes: number }>;
}

export interface RepoSummaryResponse extends ApiEnvelope {
  repoName: string;
  repoPath?: string;
  lastScannedAt?: string | null;
  verdict: Record<string, unknown>;
  posture?: ObservationalPosture;
  policyDecision?: PolicyDecisionEvaluation;
  scoringBreakdown?: ScoringBreakdown;
  toolingPosture?: ToolingPosture;
  summary?: Record<string, unknown>;
  disciplines: Array<Record<string, unknown>>;
  trend: Array<Record<string, unknown>>;
  findingCounts?: Record<string, unknown>;
  liveLlm?: LiveLlmSummary;
  discoverySetup?: Record<string, unknown>;
  telemetry?: ScanTelemetry;
  hierarchicalRollup?: HierarchicalRollupSummary;
}

export interface ScanJob {
  jobId: string;
  repo: string;
  profile: string;
  mode: string;
  status: "queued" | "running" | "completed" | "failed" | "cancelled";
  progressPct: number;
  queuePosition?: number;
  phases: Array<Record<string, unknown>>;
  logs: Array<string>;
  cancelled?: boolean;
}

export interface GateRunResponse extends ApiEnvelope {
  gateId: string;
  repoName: string;
  verdict: string;
  passed: boolean;
  score: number;
  minScore: number;
  blockingReasons: Array<string>;
  prCommentMarkdown: string;
}

export interface VerdictInfo {
  verdict: 'pass' | 'pass_advisory' | 'hold' | 'block' | 'not_scanned' | 'stale';
  label: string;
  band: 'pass' | 'hold' | 'block' | 'not_scanned';
  score: number | null;
  threshold: number;
  reasons: string[];
  isStale: boolean;
}

export interface RepoListItem {
  repoName: string;
  path: string;
  verdict: VerdictInfo;
  posture?: ObservationalPosture;
  policyDecision?: PolicyDecisionEvaluation;
  scoringBreakdown?: ScoringBreakdown;
  score: number | null;
  deterministicScore?: number | null;
  aiReviewScore?: number | null;
  mergedScore?: number | null;
  hybridScore?: number | null;
  scanMode?: string;
  repoType?: string | null;
  delta?: number | null;
  trendScores?: number[];
  severityCounts?: { critical: number; high: number; medium: number; low: number };
  topComponents?: Array<{ id: string; path: string; score: number | null; effectiveScore: number | null; maturity: string; childrenCount: number; status: string }>;
  tier?: string | null;
  lastScannedAt?: string | null;
  openFindings: number;
  highOrCriticalFindings: number;
  componentCount: number;
  anomalyCount: number;
  rubricFingerprint: string;
}

export interface HabitCriterionDetail {
  id: string; title: string; evidenceSource: string; isGatekeeper: boolean;
  avgScore: number | null; minScore: number | null; maxScore: number | null;
  status: 'practiced' | 'needs_work' | 'awaiting_ops'; operationalNote?: string;
  evidence: string[]; detractors: string[]; nextSteps: string[];
  repoScores: Record<string, number | null>;
}

export interface HabitFindingSummary {
  id: string; repo: string; title: string; whatWeFound?: string; whatToDo?: string;
  severity: 'critical' | 'high' | 'medium' | 'low'; status: string;
  valueLabel?: string; effortLabel?: string; scoreDelta?: number; estimatedGain?: number; criterionId?: string;
}

export interface HabitDetailEntry {
  habitId: string; habitNumber?: number; title: string; description?: string; url?: string;
  repos: Record<string, number | null>;
  avgScore?: number | null; minScore?: number | null; maxScore?: number | null;
  practicedCount?: number; needsWorkCount?: number;
  status?: 'practiced' | 'needs_work' | 'not_scored'; statusLabel?: string;
  needsOperationalData?: boolean; hasOperationalTrack?: boolean; operationalNote?: string; whySummary?: string;
  criteriaCount?: number; internalCriteriaCount?: number; externalCriteriaCount?: number;
  criteria?: HabitCriterionDetail[]; findingsCount?: number; findings?: HabitFindingSummary[];
}
