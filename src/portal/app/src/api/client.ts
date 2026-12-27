import type {
  FindingsListResponse,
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

export const apiClient = {
  health: () => requestJson<HealthResponse>('/api/v1/health'),
  portfolio: () => requestJson<PortfolioResponse>('/api/v1/portfolio'),
  repoSummary: (repo: string) => requestJson<RepoSummaryResponse>(`/api/v1/repos/${encodeURIComponent(repo)}`),
  findings: (query = '') => requestJson<FindingsListResponse>(`/api/v1/findings${query ? `?${query}` : ''}`),
  scans: () => requestJson<{ apiVersion: string; jobs: ScanJob[] }>('/api/v1/scans'),
  startScan: (payload: Record<string, unknown>) =>
    requestJson<ScanJob & { apiVersion: string }>('/api/v1/scans', { method: 'POST', body: JSON.stringify(payload) }),
};
