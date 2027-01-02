import type { ComponentNodeItem, HierarchicalRollupSummary } from './components-client';
import type {
  ApiEnvelope,
  Finding,
  FindingsListResponse,
  GateRunResponse,
  HabitDetailEntry,
  HealthResponse,
  PortfolioResponse,
  RepoSummaryResponse,
  ScanJob,
} from './types';

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) },
    ...init,
  });
  if (!res.ok) {
    const detail = await res.text().catch(() => '');
    throw new Error(`HTTP ${res.status} ${res.statusText}${detail ? `: ${detail.slice(0, 160)}` : ''}`);
  }
  return (await res.json()) as T;
}

const enc = encodeURIComponent;

export interface ConfigPreviewResponse extends ApiEnvelope {
  repoName: string;
  configPath: string;
  diff: string;
  proposed: Record<string, unknown>;
}

export interface PolicyCatalogResponse extends ApiEnvelope {
  tier: string;
  disciplineCount: number;
  totalCriteria: number;
  registryDisciplines: Array<Record<string, unknown>>;
}

export const apiClient = {
  health: () => requestJson<HealthResponse>('/api/v1/health'),
  portfolio: () => requestJson<PortfolioResponse>('/api/v1/portfolio'),
  repos: () => requestJson<ApiEnvelope & { repos: Array<Record<string, unknown>> }>('/api/v1/repos'),
  discoverDir: (path: string) =>
    requestJson<ApiEnvelope & { parentDir: string; count: number; repos: Array<{ name: string; path: string; hasExistingReport: boolean; alreadyTracked: boolean }> }>('/api/v1/repos/discover-dir', {
      method: 'POST',
      body: JSON.stringify({ path }),
    }),
  addRepo: (path: string, scanNow = false, opts?: { mode?: 'static' | 'live-ollama'; profile?: string; maxBatches?: string | number }) =>
    requestJson<ApiEnvelope & { workspace: Record<string, unknown>; job: ScanJob | null }>('/api/v1/repos', {
      method: 'POST',
      body: JSON.stringify({ path, scanNow, ...(opts ?? {}) }),
    }),
  removeRepo: (repo: string) =>
    requestJson<ApiEnvelope & { removed: string; ok: boolean }>(`/api/v1/repos/${enc(repo)}`, { method: 'DELETE' }),
  repoSummary: (repo: string) => requestJson<RepoSummaryResponse>(`/api/v1/repos/${enc(repo)}`),
  repoScorecard: (repo: string) =>
    requestJson<ApiEnvelope & { repoName: string; summary: Record<string, unknown>; disciplines: Array<Record<string, unknown>> }>(
      `/api/v1/repos/${enc(repo)}/scorecard`,
    ),
  repoCriterion: (repo: string, criterionId: string) =>
    requestJson<ApiEnvelope & { repoName: string; criterionId: string; disciplineId: string; result: Record<string, unknown> | null; definition: Record<string, unknown> | null; configPath?: string }>(
      `/api/v1/repos/${enc(repo)}/criteria/${enc(criterionId)}`,
    ),
  repoComponents: (repo: string) =>
    requestJson<ApiEnvelope & { repoName: string; componentCount: number; anomalyCount: number; components: Array<ComponentNodeItem>; anomalies: Array<Record<string, unknown>>; componentTree?: Record<string, unknown>; hierarchicalRollup?: HierarchicalRollupSummary }>(
      `/api/v1/repos/${enc(repo)}/components`,
    ),
  repoHistory: (repo: string) =>
    requestJson<ApiEnvelope & { repoName: string; runs: Array<Record<string, unknown>> }>(`/api/v1/repos/${enc(repo)}/history`),
  repoRunDiff: (repo: string, runA: string, runB: string) =>
    requestJson<ApiEnvelope & Record<string, unknown>>(`/api/v1/repos/${enc(repo)}/runs/${enc(runA)}/diff/${enc(runB)}`),
  repoConfig: (repo: string) => requestJson<ApiEnvelope & Record<string, unknown>>(`/api/v1/repos/${enc(repo)}/config`),
  previewRepoConfig: (repo: string, updates: Record<string, unknown>) =>
    requestJson<ConfigPreviewResponse>(`/api/v1/repos/${enc(repo)}/config/preview`, {
      method: 'POST',
      body: JSON.stringify({ updates }),
    }),
  saveRepoConfig: (repo: string, updates: Record<string, unknown>) =>
    requestJson<ApiEnvelope & Record<string, unknown>>(`/api/v1/repos/${enc(repo)}/config`, {
      method: 'PUT',
      body: JSON.stringify({ updates }),
    }),
  findings: (query = '') => requestJson<FindingsListResponse>(`/api/v1/findings${query ? `?${query}` : ''}`),
  findingDetail: (id: string) => requestJson<ApiEnvelope & Finding>(`/api/v1/findings/${enc(id)}`),
  findingAction: (id: string, action: string, reason = '') =>
    requestJson<ApiEnvelope & { triage: Record<string, unknown> }>(`/api/v1/findings/${enc(id)}/actions`, {
      method: 'POST',
      body: JSON.stringify({ action, reason }),
    }),
  exportFindings: (format: 'markdown' | 'csv' | 'issues', ids: string[] = []) =>
    requestJson<ApiEnvelope & { format: string; count: number; payload: unknown }>('/api/v1/findings/export', {
      method: 'POST',
      body: JSON.stringify({ format, ids }),
    }),
  scans: () => requestJson<ApiEnvelope & { jobs: ScanJob[] }>('/api/v1/scans'),
  scanDetail: (id: string) => requestJson<ScanJob & ApiEnvelope>(`/api/v1/scans/${enc(id)}`),
  cancelScan: (id: string) => requestJson<ScanJob & ApiEnvelope>(`/api/v1/scans/${enc(id)}`, { method: 'DELETE' }),
  startScan: (payload: Record<string, unknown>) =>
    requestJson<ScanJob & ApiEnvelope>('/api/v1/scans', { method: 'POST', body: JSON.stringify(payload) }),
  gates: () => requestJson<ApiEnvelope & { gates: GateRunResponse[] }>('/api/v1/gates'),
  gateDetail: (id: string) => requestJson<GateRunResponse>(`/api/v1/gates/${enc(id)}`),
  runGate: (repo: string, baseBranch = 'main', minScore = 6.5) =>
    requestJson<GateRunResponse>('/api/v1/gates', {
      method: 'POST',
      body: JSON.stringify({ repo, baseBranch, minScore }),
    }),
  policyCatalog: (tier = 'full-catalog') =>
    requestJson<PolicyCatalogResponse>(`/api/v1/policy/catalog?tier=${enc(tier)}`),
  policyCriterion: (criterionId: string) =>
    requestJson<ApiEnvelope & { criterionId: string; disciplineId: string; result: Record<string, unknown> | null; definition: Record<string, unknown> | null }>(
      `/api/v1/policy/criteria/${enc(criterionId)}`,
    ),
  habits: () =>
    requestJson<ApiEnvelope & { habits: HabitDetailEntry[]; repoCount: number }>('/api/v1/habits'),
  providers: () => requestJson<ApiEnvelope & Record<string, unknown>>('/api/v1/settings/providers'),
  integrations: () => requestJson<ApiEnvelope & { integrations: Array<Record<string, unknown>>; activeCount?: number; configurableCount?: number; comingSoonCount?: number }>('/api/v1/settings/integrations'),
  saveProviders: (body: Record<string, unknown>) =>
    requestJson<ApiEnvelope & Record<string, unknown>>('/api/v1/settings/providers', {
      method: 'PUT',
      body: JSON.stringify(body),
    }),
  testProviders: (baseUrl?: string) =>
    requestJson<ApiEnvelope & Record<string, unknown>>('/api/v1/settings/providers/test', {
      method: 'POST',
      body: JSON.stringify(baseUrl ? { baseUrl } : {}),
    }),
  repoHabits: (repo: string) =>
    requestJson<ApiEnvelope & { habits: HabitDetailEntry[]; repoCount: number }>(`/api/v1/repos/${enc(repo)}/habits`),
  governance: () => requestJson<ApiEnvelope & GovernanceSnapshot>('/api/v1/governance'),
  governanceEffective: (repo: string) => requestJson<ApiEnvelope & EffectivePolicyResponse>(`/api/v1/governance/effective?repo=${enc(repo)}`),
  updateOrgPolicy: (body: Record<string, unknown>) =>
    requestJson<ApiEnvelope & { org: Record<string, unknown> }>('/api/v1/governance/org', { method: 'PUT', body: JSON.stringify(body) }),
  upsertGroup: (body: Record<string, unknown>) =>
    requestJson<ApiEnvelope & { group: GovernanceGroup }>('/api/v1/governance/groups', { method: 'POST', body: JSON.stringify(body) }),
  deleteGroup: (groupId: string) =>
    requestJson<ApiEnvelope & { removed: string; ok: boolean }>(`/api/v1/governance/groups/${enc(groupId)}`, { method: 'DELETE' }),
  updateRepoPolicy: (repo: string, body: Record<string, unknown>) =>
    requestJson<ApiEnvelope & { repoPolicy: Record<string, unknown>; effective: EffectivePolicyResponse }>(`/api/v1/governance/repos/${enc(repo)}`, { method: 'PUT', body: JSON.stringify(body) }),
  addCustomPolicy: (body: Record<string, unknown>) =>
    requestJson<ApiEnvelope & { policy: CustomPolicyItem }>('/api/v1/governance/policies', { method: 'POST', body: JSON.stringify(body) }),
  updateCustomPolicy: (policyId: string, body: Record<string, unknown>) =>
    requestJson<ApiEnvelope & { policy: CustomPolicyItem }>(`/api/v1/governance/policies/${enc(policyId)}`, { method: 'PUT', body: JSON.stringify(body) }),
  deleteCustomPolicy: (policyId: string) =>
    requestJson<ApiEnvelope & { removed: string; ok: boolean }>(`/api/v1/governance/policies/${enc(policyId)}`, { method: 'DELETE' }),
  githubStatus: () => requestJson<ApiEnvelope & GitHubStatusResponse>('/api/v1/github/status'),
  githubAuth: (body: Record<string, unknown>) =>
    requestJson<ApiEnvelope & Record<string, unknown>>('/api/v1/github/auth', { method: 'POST', body: JSON.stringify(body) }),
  repoGithub: (repo: string) => requestJson<ApiEnvelope & RepoGitHubOpsResponse>(`/api/v1/repos/${enc(repo)}/github`),
  repoBranches: (repo: string, base?: string) =>
    requestJson<ApiEnvelope & RepoBranchesResponse>(`/api/v1/repos/${enc(repo)}/branches${base ? `?base=${enc(base)}` : ''}`),
  scanRepoBranch: (repo: string, body: { branch?: string; baseBranch?: string; minScore?: number; allChanged?: boolean; profile?: string }) =>
    requestJson<ApiEnvelope & (BranchDeltaScanResult | { repoName: string; baseBranch: string; scannedCount: number; results: BranchDeltaScanResult[] })>(
      `/api/v1/repos/${enc(repo)}/branches/scan`,
      { method: 'POST', body: JSON.stringify(body) },
    ),
};

export interface CustomPolicyItem {
  id: string;
  title: string;
  description: string;
  scope: 'org' | 'group' | 'repo';
  scopeTarget: string;
  disciplineId: string;
  severity: 'critical' | 'high' | 'medium' | 'low';
  rulePattern: string;
  enabled: boolean;
  inheritedFrom?: string;
  effectiveEnabled?: boolean;
  disabledByRepo?: boolean;
}

export interface GovernanceGroup {
  id: string;
  name: string;
  description: string;
  repos: string[];
  disabledDisciplines: string[];
  disabledCriteria: string[];
  criterionOverrides?: Record<string, Record<string, unknown>>;
  customPolicies: CustomPolicyItem[];
}

export interface GovernanceSnapshot {
  org: { name: string; preset?: string | null; minimumPassScore: number; strictness: string; defaultBaseBranch?: string; decisionPolicy?: Record<string, unknown>; disabledDisciplines: string[]; disabledCriteria: string[]; criterionOverrides?: Record<string, Record<string, unknown>>; customPolicies: CustomPolicyItem[] };
  groups: Record<string, GovernanceGroup>;
  repos: Record<string, { preset?: string | null; disabledDisciplines: string[]; enabledDisciplines: string[]; disabledCriteria: string[]; enabledCriteria: string[]; criterionOverrides?: Record<string, Record<string, unknown>>; minimumPassScore: number | null; strictness: string | null; defaultBaseBranch?: string | null; disabledCustomPolicies: string[]; customPolicies: CustomPolicyItem[] }>;
  statePath: string | null;
  persisted: boolean;
}

export interface EffectivePolicyResponse {
  repoName: string;
  orgName: string;
  groups: string[];
  minimumPassScore: number;
  strictness: string;
  defaultBaseBranch?: string;
  decisionPolicy?: Record<string, unknown>;
  disabledDisciplines: string[];
  disabledCriteria: string[];
  disciplineSources: Record<string, string>;
  criterionSources: Record<string, string>;
  repoEnabledDisciplines: string[];
  repoEnabledCriteria: string[];
  customPolicies: CustomPolicyItem[];
  localConfigPath: string | null;
  statePath: string | null;
}

export interface GitHubStatusResponse {
  connected: boolean;
  authMethod: string;
  login: string | null;
  displayName: string | null;
  scopes: string[];
  ghCliInstalled: boolean;
  tokenConfigured: boolean;
  oauthClientIdConfigured: boolean;
  oauthClientId: string | null;
  rateLimitRemaining: number | null;
  statePath: string | null;
  error: string | null;
}

export interface LocalBranchInfo {
  name: string;
  isCurrent: boolean;
  isBase: boolean;
  commitSha: string;
  committedAt: string;
  subject: string;
  aheadCount: number;
  behindCount: number;
  changedFilesCount: number;
  changedFilesSample: string[];
  dirtyCount: number;
  hasDelta: boolean;
}

export interface RepoBranchesResponse {
  repoRoot: string;
  gitDir: string;
  currentBranch: string;
  baseBranch: string;
  dirtyWorkingTreeCount: number;
  branchCount: number;
  changedBranchCount: number;
  branches: LocalBranchInfo[];
}

export interface BranchDeltaScanResult {
  gateId: string;
  repoName: string;
  branch: string;
  baseBranch: string;
  isCurrentBranch: boolean;
  evaluatedViaWorktree: boolean;
  commitSha: string;
  aheadCount: number;
  behindCount: number;
  changedFilesCount: number;
  changedFiles: string[];
  score: number;
  baseScore: number | null;
  scoreDelta: number | null;
  minScore: number;
  verdict: string;
  passed: boolean;
  blockingReasons: string[];
  changedFileFindingsCount: number;
  changedFileFindings: Array<Record<string, unknown>>;
  prCommentMarkdown: string;
  evaluatedAt: string;
}

export interface RepoGitHubOpsResponse {
  repoName: string;
  remoteDetected: boolean;
  githubRepo: string | null;
  remoteUrl: string | null;
  connected: boolean;
  authSource: string;
  collectedAt: string;
  ciActions: { runsSampled: number; passRatePct: number | null; failedCount: number; latestConclusion: string | null; avgDurationSec: number | null };
  pullRequests: { sampled: number; mergedCount: number; openCount: number };
  issues: { openIssuesCount: number };
  operationalScores: { ciStabilityScore: number; issueVelocityScore: number; overallOperationalScore: number };
  recentRuns: Array<{ id: number; name: string; branch: string; event: string; status: string; conclusion: string | null; durationSec: number | null; htmlUrl: string; createdAt: string }>;
  openPullRequests: Array<{ number: number; title: string; state: string; draft: boolean; headBranch: string; baseBranch: string; author: string; htmlUrl: string; updatedAt: string }>;
  error: string | null;
}
