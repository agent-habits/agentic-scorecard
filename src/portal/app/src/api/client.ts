import type {
  ApiEnvelope,
  Finding,
  FindingsListResponse,
  GateRunResponse,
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
  addRepo: (path: string, scanNow = false) =>
    requestJson<ApiEnvelope & { workspace: Record<string, unknown>; job: ScanJob | null }>('/api/v1/repos', {
      method: 'POST',
      body: JSON.stringify({ path, scanNow }),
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
    requestJson<ApiEnvelope & { repoName: string; componentCount: number; anomalyCount: number; components: Array<Record<string, unknown>>; anomalies: Array<Record<string, unknown>> }>(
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
    requestJson<ApiEnvelope & { habits: Array<{ habitId: string; title: string; description?: string; url?: string; needsOperationalData?: boolean; criteriaCount?: number; repos: Record<string, number | null> }>; repoCount: number }>('/api/v1/habits'),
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
};
