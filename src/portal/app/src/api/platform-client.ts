import type { ApiEnvelope } from './types';
import type { CustomPolicyDetailResponse, PolicyCriterionDetailResponse } from './policy-types';

async function reqJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) },
    ...init,
  });
  if (!res.ok) {
    const detail = await res.text().catch(() => '');
    throw new Error(`HTTP ${res.status} ${res.statusText}${detail ? `: ${detail.slice(0, 180)}` : ''}`);
  }
  return (await res.json()) as T;
}

const enc = encodeURIComponent;

export interface IntegrationField {
  key: string;
  label: string;
  type: 'boolean' | 'select' | 'text' | 'password' | 'number';
  options?: string[];
  placeholder?: string;
}

export interface ConfigurableIntegration {
  id: string;
  name: string;
  category: string;
  status: string;
  detail: string;
  template?: string;
  configurable: boolean;
  config: Record<string, unknown>;
  fields: IntegrationField[];
  lastTestedAt?: string | null;
  lastTestResult?: { ok: boolean; message: string } | null;
}

export interface SiemEventRecord {
  timestamp: string;
  eventType: string;
  severity: string;
  repo: string;
  driver: string;
  format: string;
  payload: Record<string, unknown>;
}

export interface OpenApiDocResponse {
  openapi: string;
  info: { title: string; version: string; description: string };
  endpoints: Array<{ method: string; path: string; tag: string; summary: string }>;
}

export interface McpInfoResponse extends ApiEnvelope {
  protocolVersion: string;
  serverName: string;
  version: string;
  httpEndpoint: string;
  stdioCommand: string;
  allowMutatingTools: boolean;
  toolCount: number;
  tools: Array<{ name: string; description: string; inputSchema: Record<string, unknown> }>;
  resources: Array<{ uri: string; name: string; mimeType: string }>;
}

export interface AssistantStatusResponse extends ApiEnvelope {
  available: boolean;
  provider: string;
  model: string;
  baseUrl: string;
  installedModels: string[];
  maxContextTokens: number;
  defaultScopes: Record<string, boolean>;
  allowedActions: string[];
  error: string | null;
}

export interface AssistantContextMetrics {
  estimatedTokens: number;
  maxContextTokens: number;
  budgetPct: number;
  scopeTokens: Record<string, number>;
  activeScopes: Record<string, boolean>;
  truncated: boolean;
}

export interface AssistantProposedAction {
  action: string;
  label: string;
  params: Record<string, unknown>;
}

export interface ScanHistoryKpis {
  totalRuns: number;
  aiRunsCount: number;
  staticRunsCount: number;
  totalPromptTokens: number;
  totalOutputTokens: number;
  totalTokens: number;
  avgDurationMs: number | null;
  modelsObserved: string[];
}

export interface ScanHistoryRun {
  runId: string;
  repo: string;
  branch?: string | null;
  commitSha?: string | null;
  profile: string;
  scanStrategy?: string | null;
  mode: 'live-ollama' | 'static';
  tier?: string | null;
  verdict?: string | null;
  createdAt: string;
  rubricVersion?: string | null;
  staticScore: number | null;
  liveScore: number | null;
  hybridScore: number | null;
  prevRunId?: string | null;
  prevScore?: number | null;
  scoreDelta: number | null;
  staticDelta: number | null;
  liveDelta: number | null;
  disciplineDeltas: Array<{ disciplineId: string; prev: number; curr: number; delta: number }>;
  improvedDisciplinesCount: number;
  regressedDisciplinesCount: number;
  durationMs: number | null;
  staticPipelineMs: number | null;
  liveLlmMs: number | null;
  hasRichTelemetry: boolean;
  models: { provider?: string | null; primaryModel?: string | null; adversarialModel?: string | null; arbiterModel?: string | null; debateMode?: string | null };
  iterations: {
    batchesExecuted: number; totalBatchesAvailable: number; filesSentToLlm: number; totalFilesQueued: number;
    filesScanned: number; totalRepoFiles: number; staticCoveragePct: number; linesScanned: number;
    chunksScanned: number; chunksCached: number; chunksFresh: number; criteriaEvaluated: number;
    disciplinesCount: number; gatekeepersFailed: number;
  };
  tokenomics: {
    promptTokens: number; outputTokens: number; totalTokens: number;
    maxPromptTokensInBatch: number; configuredNumCtx: number;
    limitsCheckVerdict?: string | null; estimatedCostUsd: number;
  };
  topFindings: Array<{ id?: string; title?: string; severity?: string; valueBand?: string; valueLabel?: string; effortLabel?: string; scoreDelta?: number; estimatedGain?: number; roiScore?: number }>;
}

export interface ScanHistoryResponse extends ApiEnvelope {
  summary: ScanHistoryKpis;
  total: number;
  runs: ScanHistoryRun[];
}

export interface ScanRunDetailResponse extends ApiEnvelope {
  overview: ScanHistoryRun;
  changes: {
    prevRunId?: string | null; prevScore?: number | null;
    scoreDelta: number | null; staticDelta: number | null; liveDelta: number | null;
    disciplineDeltas: Array<{ disciplineId: string; prev: number; curr: number; delta: number }>;
    improvedCriteria: Array<{ criterionId: string; title: string; disciplineId: string; prev: number; curr: number; delta: number }>;
    regressedCriteria: Array<{ criterionId: string; title: string; disciplineId: string; prev: number; curr: number; delta: number }>;
  };
  topFindings: ScanHistoryRun['topFindings'];
  findingsSource: 'run-snapshot' | 'latest-dossier' | 'none';
  telemetry: {
    timings: Record<string, number>;
    iterations: ScanHistoryRun['iterations'];
    tokenomics: ScanHistoryRun['tokenomics'];
    models: ScanHistoryRun['models'];
    batchReviews: Array<{ batchId?: string; group?: string; score?: number; verdict?: string; filesCount?: number; inferenceMs?: number; proposedChange?: string }>;
    hasRichTelemetry: boolean;
  };
}

export interface DirectoryCoverageGap {
  directory: string; totalFiles: number; scannableFiles: number; evaluatedFiles: number;
  binaryFiles: number; excludedFiles: number; totalBytes: number; scannableCoveragePct: number;
  llmBatchesTotal: number; llmBatchesCovered: number; llmUncoveredBatches: number; llmCoveragePct: number;
}

export interface ComponentCoverageGap {
  id: string; path: string; maturity: string; score: number | null;
  llmBatchesTotal: number; llmBatchesCovered: number; llmUncoveredBatches: number; llmCoveragePct: number;
}

export interface RepoCoverageResponse extends ApiEnvelope {
  repoName: string;
  staticSummary: {
    totalFiles: number; scannableFiles: number; evaluatedFiles: number;
    binaryFiles: number; excludedFiles: number; unscannedTextFiles: number;
    scannableCoveragePct: number; rawCoveragePct: number;
    binaryBreakdown: Record<string, number>; unscannedTextSample: string[];
  };
  llmSummary: {
    totalBatches: number; coveredBatches: number; uncoveredBatches: number; llmBatchCoveragePct: number;
    totalFilesQueued: number; coveredFiles: number; uncoveredFiles: number; llmFileCoveragePct: number;
  };
  directories: DirectoryCoverageGap[];
  components: ComponentCoverageGap[];
}

export interface FindingCollectorMember {
  id: string; contentHash?: string; repo: string; type: string;
  component: string; directory: string; file: string; path: string;
  movedFromPath?: string; previousPaths?: string[];
  ruleId: string; criterionId: string; criterionScore?: number | null; criterionRank?: number | null; criterionTotal?: number | null;
  score?: number | null; targetScore?: number | null; scoreDelta: number; estimatedGain: number;
  severity: 'critical' | 'high' | 'medium' | 'low'; status: string; statusReason?: string;
  appliesToScope?: 'applicable' | 'not_applicable'; labels: string[];
  title: string; whatWeFound: string; whatToDo: string; remediation: string;
  actionGroupTitle?: string; actionSubId?: string; actionSubTitle?: string;
  effortTier: string; effortLabel: string; valueBand: string; valueLabel: string; resolvedAt?: string | null;
}

export interface FindingCollector {
  collectorId: string; mode: 'by_rule' | 'by_action' | 'by_action_area'; scope: 'org' | 'repo'; key: string;
  title: string; plainSummary: string; actionSummary: string; actionGroupId: string; actionGroupTitle: string;
  actionSubId?: string; actionSubTitle?: string; subActionCount?: number;
  subActions?: Array<{ id: string; title: string; count: number }>;
  ruleId: string; criterionId: string; disciplineId: string; disciplineTitle: string; domainId: string; domainTitle: string;
  status: string; statusReason?: string; labels: string[]; collectorLabels: string[];
  findingIds: string[]; memberCount: number; openCount: number; resolvedCount: number;
  dismissedCount: number; hiddenCount: number; notApplicableCount: number;
  repoCount: number; repos: string[]; componentCount: number; fileCount: number;
  criteriaCount: number; criteriaIds: string[]; maxSeverity: string;
  effortTier: string; effortLabel: string; combinedEstimatedGain: number; avgScoreDelta: number;
  compoundRoiScore: number; valueBand: string; valueLabel: string; leverageNote: string; remediation: string;
  members: FindingCollectorMember[];
}

export interface CollectorsListResponse extends ApiEnvelope {
  items: FindingCollector[]; total: number; rawFindingCount: number;
  mode: 'by_rule' | 'by_action' | 'by_action_area'; scope: 'org' | 'repo'; page: number; pageSize: number;
  facets: Record<string, unknown>;
  summary?: { collectors: number; findings: number; dedupeRatio: number; multiRepoCollectors: number; multiCriterionCollectors: number; hiddenTrivialCount?: number };
}

export interface RepoReportExportResponse extends ApiEnvelope {
  repoName: string;
  format: string;
  filename: string;
  mimeType: string;
  content: string;
  meta: {
    score: number;
    tier: string;
    actionCount: number;
    findingCount: number;
    contextUrls: Record<string, string>;
  };
}

export const platformClient = {
  integrations: () =>
    reqJson<ApiEnvelope & { integrations: ConfigurableIntegration[]; recentSiemEvents?: SiemEventRecord[]; activeCount?: number; configurableCount?: number; comingSoonCount?: number }>('/api/v1/settings/integrations'),
  saveIntegration: (id: string, config: Record<string, unknown>) =>
    reqJson<ApiEnvelope & { id: string; config: Record<string, unknown> }>(`/api/v1/settings/integrations/${enc(id)}`, {
      method: 'PUT',
      body: JSON.stringify({ config }),
    }),
  testIntegration: (id: string) =>
    reqJson<ApiEnvelope & { id: string; ok: boolean; message: string; testedAt: string }>(`/api/v1/settings/integrations/${enc(id)}/test`, {
      method: 'POST',
      body: JSON.stringify({}),
    }),
  openApiDocs: () => reqJson<OpenApiDocResponse>('/api/v1/docs/openapi'),
  mcpInfo: () => reqJson<McpInfoResponse>('/api/v1/mcp'),
  mcpRpc: (method: string, params: Record<string, unknown> = {}) =>
    reqJson<{ jsonrpc: string; id: number; result?: Record<string, unknown>; error?: { code: number; message: string } }>('/api/v1/mcp', {
      method: 'POST',
      body: JSON.stringify({ jsonrpc: '2.0', id: 1, method, params }),
    }),
  assistantStatus: () => reqJson<AssistantStatusResponse>('/api/v1/assistant/status'),
  assistantContext: (scopes: Record<string, boolean>, activeRepo?: string) =>
    reqJson<ApiEnvelope & AssistantContextMetrics>('/api/v1/assistant/context', {
      method: 'POST',
      body: JSON.stringify({ scopes, activeRepo }),
    }),
  assistantChat: (body: { message: string; history: Array<{ role: string; content: string }>; scopes: Record<string, boolean>; activeRepo?: string; allowActions: boolean }) =>
    reqJson<ApiEnvelope & { reply?: string; proposedActions?: AssistantProposedAction[]; contextMetrics?: AssistantContextMetrics; model?: string; durationMs?: number; error?: string }>('/api/v1/assistant/chat', {
      method: 'POST',
      body: JSON.stringify(body),
    }),
  assistantExecute: (action: string, params: Record<string, unknown>, approved: boolean) =>
    reqJson<ApiEnvelope & { ok: boolean; action: string; summary: string }>('/api/v1/assistant/execute', {
      method: 'POST',
      body: JSON.stringify({ action, params, approved }),
    }),
  scanHistory: (opts?: { repo?: string; mode?: string; limit?: number }) => {
    const p = new URLSearchParams();
    if (opts?.repo) p.set('repo', opts.repo);
    if (opts?.mode) p.set('mode', opts.mode);
    if (opts?.limit) p.set('limit', String(opts.limit));
    const q = p.toString();
    return reqJson<ScanHistoryResponse>(`/api/v1/scans/history${q ? `?${q}` : ''}`);
  },
  scanHistoryDetail: (repo: string, runId: string) =>
    reqJson<ScanRunDetailResponse>(`/api/v1/scans/history/${enc(repo)}/${enc(runId)}`),
  repoCoverage: (repo: string) =>
    reqJson<RepoCoverageResponse>(`/api/v1/repos/${enc(repo)}/coverage`),
  findingsCollectors: (query: string) =>
    reqJson<CollectorsListResponse>(`/api/v1/findings/collectors${query ? `?${query}` : ''}`),
  updateFindingLabels: (id: string, body: { labels?: string[]; add?: string[]; remove?: string[] }) =>
    reqJson<ApiEnvelope & { findingId: string; labels: string[]; updatedAt: string }>(`/api/v1/findings/${enc(id)}/labels`, {
      method: 'PUT',
      body: JSON.stringify(body),
    }),
  collectorAction: (collectorId: string, body: { action?: string; reason?: string; labels?: string[]; addLabels?: string[]; removeLabels?: string[]; applyToMembers?: boolean; memberIds?: string[] }) =>
    reqJson<ApiEnvelope & { collector: Record<string, unknown>; membersUpdated: number }>(`/api/v1/findings/collectors/${enc(collectorId)}/actions`, {
      method: 'POST',
      body: JSON.stringify(body),
    }),
  policyCriterionDetail: (criterionId: string, repo?: string) =>
    reqJson<PolicyCriterionDetailResponse>(`/api/v1/policy/criteria/${enc(criterionId)}${repo ? `?repo=${enc(repo)}` : ''}`),
  customPolicyDetail: (policyId: string) =>
    reqJson<CustomPolicyDetailResponse>(`/api/v1/policy/custom/${enc(policyId)}`),
  exportRepoReport: (repo: string, opts?: { format?: string; hideTrivial?: boolean; maxActions?: number }) => {
    const p = new URLSearchParams({ format: opts?.format || 'agent-md', hideTrivial: opts?.hideTrivial === false ? '0' : '1', maxActions: String(opts?.maxActions || 15) });
    return reqJson<RepoReportExportResponse>(`/api/v1/repos/${enc(repo)}/export?${p.toString()}`);
  },
  exportScanRunReport: (repo: string, runId: string, opts?: { format?: string; hideTrivial?: boolean; maxActions?: number }) => {
    const p = new URLSearchParams({ format: opts?.format || 'agent-md', hideTrivial: opts?.hideTrivial === false ? '0' : '1', maxActions: String(opts?.maxActions || 15) });
    return reqJson<RepoReportExportResponse>(`/api/v1/scans/history/${enc(repo)}/${enc(runId)}/export?${p.toString()}`);
  },
};
