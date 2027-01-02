import type { ApiEnvelope } from './types';

export interface ComponentDisciplineSummary {
  id: string;
  title: string;
  score: number;
  weight?: number;
  criteria?: Array<{ id: string; title: string; score: number; weight?: number }>;
}

export interface ComponentNodeItem {
  id: string;
  path: string;
  parentId?: string | null;
  ancestors?: string[];
  depth?: number;
  childrenIds?: string[];
  children?: ComponentNodeItem[];
  maturity?: string;
  tags?: string[];
  weight?: number;
  allowScoreDip?: boolean;
  rollupMode?: string;
  source?: string;
  configPath?: string | null;
  score?: number | null;
  ownScore?: number | null;
  childrenRollupScore?: number | null;
  effectiveScore?: number | null;
  rollupContribution?: number;
  isolatedChildren?: string[];
  disciplines?: ComponentDisciplineSummary[];
  fileCount?: number;
  codeFileCount?: number;
  totalLines?: number;
  matchingTestsCount?: number;
  status?: string;
}

export interface HierarchicalRollupSummary {
  repoWideScore?: number | null;
  componentRollupScore?: number | null;
  compositeScore?: number | null;
  rollupWeights?: { repoWide: number; components: number };
  isolatedDips?: Array<{ id: string; path: string; maturity: string; score: number; reason: string }>;
  tree?: ComponentNodeItem[];
}

export interface ComponentKnobItem {
  key: string;
  label: string;
  value: unknown;
  source: string;
  sourceDetail: string;
  rationale: string;
  inheritedValue: unknown;
  overridden: boolean;
  overriddenAtComponent: boolean;
}

export interface ComponentPolicyResponse extends ApiEnvelope {
  repoName: string;
  componentId: string;
  componentPath: string;
  parentId: string | null;
  ancestors: string[];
  depth: number;
  childrenIds: string[];
  hasAppOverride: boolean;
  configPath: string | null;
  layers: string[];
  preset: string | null;
  maturity: string;
  weight: number;
  allowScoreDip: boolean;
  rollupMode: string;
  minimumPassScore: number;
  strictness: string;
  disciplines: string[];
  disabledDisciplines: string[];
  disabledCriteria: string[];
  standards: { idealFileLines: number; hardCeilingLines: number };
  knobs: ComponentKnobItem[];
}

export interface ComponentDetailResponse extends ApiEnvelope {
  repo: string;
  node: ComponentNodeItem;
  policy: ComponentPolicyResponse;
  score: number | null;
  ownScore: number | null;
  childrenRollupScore: number | null;
  effectiveScore: number | null;
  rollupContribution: number | null;
  status: string;
  fileCount: number;
  codeFileCount: number;
  totalLines: number;
  matchingTestsCount: number;
  disciplines: ComponentDisciplineSummary[];
  children: ComponentNodeItem[];
  ancestors: string[];
  directFindingsCount: number;
  subtreeFindingsCount: number;
}

export interface ComponentConfigResponse extends ApiEnvelope {
  repoName: string;
  componentId: string;
  componentPath: string;
  layers: string[];
  knobs: ComponentKnobItem[];
  yamlExport: { targetConfigPath: string; existingConfigPath: string | null; yamlContent: string; diffLines: string[] };
}

export interface ComponentHistoryItem {
  runId: string;
  componentId: string;
  path: string;
  score: number;
  ownScore: number | null;
  childrenRollupScore: number | null;
  maturity: string;
  weight: number;
  status: string;
  branch: string;
  commitSha: string;
  createdAt: string;
}

async function reqJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, { headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) }, ...init });
  if (!res.ok) {
    const detail = await res.text().catch(() => '');
    throw new Error(`HTTP ${res.status} ${res.statusText}${detail ? `: ${detail.slice(0, 160)}` : ''}`);
  }
  return (await res.json()) as T;
}

const enc = encodeURIComponent;

export const componentsApi = {
  detail: (repo: string, compId: string) => reqJson<ComponentDetailResponse>(`/api/v1/repos/${enc(repo)}/components/${enc(compId)}`),
  scorecard: (repo: string, compId: string) => reqJson<ApiEnvelope & { repo: string; componentId: string; componentPath: string; disciplines: ComponentDisciplineSummary[]; ownScore: number | null; childrenRollupScore: number | null; effectiveScore: number | null }>(`/api/v1/repos/${enc(repo)}/components/${enc(compId)}/scorecard`),
  config: (repo: string, compId: string) => reqJson<ComponentConfigResponse>(`/api/v1/repos/${enc(repo)}/components/${enc(compId)}/config`),
  policy: (repo: string, compId: string) => reqJson<ComponentPolicyResponse>(`/api/v1/repos/${enc(repo)}/components/${enc(compId)}/policy`),
  savePolicy: (repo: string, compId: string, body: Record<string, unknown>) => reqJson<ComponentPolicyResponse>(`/api/v1/repos/${enc(repo)}/components/${enc(compId)}/policy`, { method: 'PUT', body: JSON.stringify(body) }),
  resetPolicy: (repo: string, compId: string) => reqJson<ApiEnvelope & { reset: boolean; policy: ComponentPolicyResponse }>(`/api/v1/repos/${enc(repo)}/components/${enc(compId)}/policy`, { method: 'DELETE' }),
  history: (repo: string, compId: string) => reqJson<ApiEnvelope & { repo: string; componentId: string; history: ComponentHistoryItem[] }>(`/api/v1/repos/${enc(repo)}/components/${enc(compId)}/history`),
  exportBrief: (repo: string, compId: string, format = 'agent-md') => reqJson<{ filename: string; mimeType: string; content: string; format: string }>(`/api/v1/repos/${enc(repo)}/components/${enc(compId)}/export?format=${enc(format)}`),
};
