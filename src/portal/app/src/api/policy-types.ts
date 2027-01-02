import type { ApiEnvelope } from './types';

export interface CriterionParameterSpec {
  key: string;
  label: string;
  default: number;
  unit: string;
  min?: number;
  max?: number;
  step?: number;
  rationale: string;
  effectiveValue?: number;
  source?: string;
}

export interface CriterionOverrideConfig {
  weight?: number;
  minRequiredScore?: number;
  isGatekeeper?: boolean;
  severity?: 'critical' | 'high' | 'medium' | 'low';
  notes?: string;
  parameters?: Record<string, number>;
}

export interface PolicyCriterionUsageRow {
  repo: string;
  enabled: boolean;
  source: string;
  status: 'disabled' | 'not_in_scope' | 'passing' | 'below_threshold';
  score: number | null;
  effectiveWeight: number;
  effectiveMinRequiredScore: number;
  effectiveIsGatekeeper: boolean;
  effectiveSeverity: string | null;
  deltaToThreshold: number | null;
  openViolations: number;
  evidenceCount: number;
  detractorsCount: number;
  topDetractor: string;
  lastScannedAt: string | null;
}

export interface PolicyCriterionViolation {
  id: string;
  repo: string;
  type: string;
  severity: 'critical' | 'high' | 'medium' | 'low';
  status: string;
  title: string;
  whatWeFound: string;
  whatToDo: string;
  score: number | null;
  targetScore: number | null;
  scoreDelta: number;
  estimatedGain: number;
  roiScore: number;
  effortTier: string;
  effortLabel: string;
  valueBand: string;
  valueLabel: string;
  component: string;
  path: string;
  labels: string[];
  actionGroupTitle: string;
  actionSubTitle: string;
}

export interface PolicyCriterionDetailResponse extends ApiEnvelope {
  criterionId: string;
  disciplineId: string;
  disciplineTitle: string;
  domainId: string;
  domainTitle: string;
  categoryId: string;
  definition: Record<string, unknown>;
  actionSpace: {
    actionGroupId: string;
    actionGroupTitle: string;
    actionSubId: string;
    actionSubTitle: string;
    actionSummary: string;
  };
  policyConfig: {
    defaults: { weight: number; minRequiredScore: number; isGatekeeper: boolean; evidenceSource: string; tiers: string[] };
    parameters?: CriterionParameterSpec[];
    scoringRationale?: { minRequiredScore: string; weight: string };
    org: { enabled: boolean; override: CriterionOverrideConfig };
    groups: Array<{ id: string; name: string; repoCount: number; enabled: boolean; override: CriterionOverrideConfig }>;
    repos: Record<string, { enabled: boolean; source: string; override: CriterionOverrideConfig; effectiveWeight: number; effectiveMinRequiredScore: number; effectiveIsGatekeeper: boolean; effectiveSeverity: string | null; effectiveParameters?: Record<string, { value: number; source: string }> }>;
  };
  usageByRepo: PolicyCriterionUsageRow[];
  scoringSummary: {
    reposTotal: number;
    reposEnabled: number;
    reposDisabled: number;
    reposEvaluated: number;
    reposPassing: number;
    reposFailing: number;
    avgScore: number | null;
    minScore: number | null;
    maxScore: number | null;
    openViolationsTotal: number;
    histogram: Array<{ band: string; count: number }>;
  };
  violations: PolicyCriterionViolation[];
}

export interface CustomPolicyDetailResponse extends ApiEnvelope {
  policy: {
    id: string;
    title: string;
    description: string;
    scope: 'org' | 'group' | 'repo';
    scopeTarget: string;
    disciplineId: string;
    severity: 'critical' | 'high' | 'medium' | 'low';
    rulePattern: string;
    enabled: boolean;
    createdAt?: string;
  };
  summary: {
    reposTotal: number;
    reposApplicable: number;
    reposEnabled: number;
    reposPassing: number;
    reposViolating: number;
  };
  usageByRepo: Array<{
    repo: string;
    applicable: boolean;
    disabledByRepo: boolean;
    effectiveEnabled: boolean;
    checkStatus: 'pass' | 'violation' | 'advisory' | 'not_applicable';
    matchedFiles: string[];
  }>;
}

export interface RubricPerspective {
  lens: string;
  summary: string;
}

export interface RubricReference {
  title: string;
  author?: string;
  kind?: string;
  section?: string;
  url?: string;
  whyRead?: string;
  agentResearchHint?: string;
}

export interface DisciplineKnowledgeResponse extends ApiEnvelope {
  disciplineId: string;
  title: string;
  scope: string;
  origin: string;
  maturityStatus?: 'mature' | 'beta' | 'stub';
  disclaimer?: string;
  enhancementUrl?: string;
  curriculumSources?: string[];
  weight: number;
  tiers: string[];
  sourceDoc: string;
  summary: string;
  whatItMeans: string;
  whyItMatters: string;
  justification: string;
  perspectives: RubricPerspective[];
  references: RubricReference[];
  persona: { role?: string; personality?: string; expertise?: string[] };
  bestPractices: string[];
  considerations: string[];
  evaluationMethods: string[];
  improvementPlaybook: string[];
  docsToFollow: string[];
  orgEnabled: boolean;
  domainCount: number;
  criteriaCount: number;
  domains: Array<{ id: string; title: string; summary: string; weight: number; criteriaCount: number; criteriaIds: string[] }>;
  repoScores: Array<{ repo: string; score: number | null }>;
}

export interface DomainKnowledgeResponse extends ApiEnvelope {
  domainId: string;
  disciplineId: string;
  disciplineTitle: string;
  title: string;
  weight: number;
  tiers: string[];
  sourceDoc: string;
  summary: string;
  whatItMeans: string;
  whyItMatters: string;
  justification: string;
  perspectives: RubricPerspective[];
  references: RubricReference[];
  persona: { role?: string; personality?: string; expertise?: string[] };
  bestPractices: string[];
  considerations: string[];
  evaluationMethods: string[];
  docsToFollow: string[];
  criteriaCount: number;
  categories: Array<{
    id: string;
    title: string;
    criteria: Array<{ id: string; title: string; summary: string; weight: number; minRequiredScore: number; isGatekeeper: boolean; evidenceSource: string; tiers: string[] }>;
  }>;
  repoScores: Array<{ repo: string; score: number | null }>;
}

export interface GovernancePresetItem {
  id: string;
  label: string;
  summary: string;
  recommendedFor: string;
  profile: string;
  enforcement: 'observe-only' | 'advisory' | 'enforced';
  scoringStrictness: string;
  minimumPassScore: number;
  blockOnRegression: boolean;
  standards: { idealFileLines: number; hardCeilingLines: number };
}

export interface ConfigExplainKnob {
  key: string;
  label: string;
  value: unknown;
  source: 'default' | 'preset' | 'org' | 'group' | 'repo-file' | 'app-override';
  sourceDetail: string;
  rationale: string;
  inheritedValue: unknown;
  overridden: boolean;
}

export interface ConfigExplainResponse extends ApiEnvelope {
  repoName: string;
  configPath: string | null;
  configFormat: string | null;
  preset: string | null;
  presetSource: string;
  layers: string[];
  groups: string[];
  knobs: ConfigExplainKnob[];
}

export interface ConfigExportYamlResponse extends ApiEnvelope {
  repoName: string;
  existingConfigPath: string | null;
  existingFormat: string | null;
  yamlContent: string;
  lineCount: number;
  diffLines: string[];
  preset: string | null;
}

export interface PolicySimulateRequest {
  scope: 'org' | 'group' | 'repo';
  scopeTarget?: string;
  preset?: string;
  minimumPassScore?: number;
  strictness?: string;
  enforcement?: string;
  disabledDisciplines?: string[];
  disabledCriteria?: string[];
}

export interface PolicySimulateResponse extends ApiEnvelope {
  simulated: boolean;
  mutated: boolean;
  scope: string;
  scopeTarget: string;
  summary: {
    reposEvaluated: number;
    reposChanged: number;
    avgScoreBefore: number | null;
    avgScoreAfter: number | null;
    avgScoreDelta: number;
    totalFindingsDelta: number;
    newlyPassingRepos: number;
    newlyBelowThresholdRepos: number;
  };
  repos: Array<{
    repo: string;
    scoreBefore: number | null;
    scoreAfter: number | null;
    scoreDelta: number;
    thresholdBefore: number;
    thresholdAfter: number;
    openFindingsBefore: number;
    openFindingsAfter: number;
    findingsDelta: number;
    statusBefore: string;
    statusAfter: string;
    statusChange: 'improved' | 'regressed' | 'unchanged';
  }>;
}
