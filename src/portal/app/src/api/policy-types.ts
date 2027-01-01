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
