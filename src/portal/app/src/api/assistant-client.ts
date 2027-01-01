import type { ApiEnvelope } from './types';

async function reqJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) },
    ...init,
  });
  const txt = await res.text().catch(() => '');
  let parsed: unknown = {};
  try { parsed = txt ? JSON.parse(txt) : {}; } catch { parsed = { error: txt }; }
  if (!res.ok) {
    throw new Error((parsed as { error?: string })?.error || `HTTP ${res.status} ${res.statusText}`);
  }
  return parsed as T;
}

const enc = encodeURIComponent;

export interface CopilotConfig {
  model: string;
  provider: string;
  baseUrl: string;
  temperature: number;
  maxContextTokens: number;
  maxHistoryTurns: number;
  requestTimeoutSec?: number;
  allowActions: boolean;
  allowedActions: string[];
  defaultScopes: Record<string, boolean>;
  systemInstructions: string;
}

export interface CopilotMemoryItem {
  id: string;
  text: string;
  source: string;
  createdAt: string;
}

export interface CopilotMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  meta?: string;
  createdAt: string;
  attachments?: Array<Record<string, unknown>>;
  approvalIds?: string[];
}

export interface CopilotSessionSummary {
  sessionId: string;
  title: string;
  activeRepo: string;
  scopes: Record<string, boolean>;
  messageCount: number;
  memoryCount: number;
  createdAt: string;
  updatedAt: string;
}

export interface CopilotSession {
  sessionId: string;
  title: string;
  activeRepo: string;
  scopes: Record<string, boolean>;
  createdAt: string;
  updatedAt: string;
  messages: CopilotMessage[];
  memory: CopilotMemoryItem[];
}

export interface CopilotApproval {
  approvalId: string;
  sessionId: string;
  queueId?: string;
  kind: 'action' | 'access';
  action: string;
  label: string;
  reason?: string;
  params: Record<string, unknown>;
  status: 'pending' | 'approved' | 'denied' | 'executed' | 'failed';
  createdAt: string;
  decidedAt?: string | null;
  decisionReason?: string;
  resultSummary?: string;
}

export interface CopilotQueueTask {
  queueId: string;
  sessionId: string;
  title: string;
  prompt: string;
  itemKind: string;
  itemRef: Record<string, unknown>;
  activeRepo: string;
  status: 'queued' | 'running' | 'awaiting_approval' | 'completed' | 'failed' | 'cancelled';
  stage?: string;
  stageLabel?: string;
  model?: string;
  durationMs?: number | null;
  createdAt: string;
  startedAt?: string | null;
  finishedAt?: string | null;
  reply?: string;
  approvalIds?: string[];
  error?: string | null;
}

export interface CopilotStatusResponse extends ApiEnvelope {
  available: boolean;
  provider: string;
  model: string;
  baseUrl: string;
  maxContextTokens: number;
  defaultScopes: Record<string, boolean>;
  allowedActions: string[];
  error: string | null;
  config?: CopilotConfig;
  pendingApprovalsCount?: number;
  queuedCount?: number;
  runningTasks?: Array<{ queueId: string; sessionId: string; title: string; status: string; stage?: string; stageLabel?: string; model?: string; startedAt?: string | null }>;
  sessionCount?: number;
}

export interface CopilotContextMetrics {
  estimatedTokens: number;
  maxContextTokens: number;
  budgetPct: number;
  scopeTokens: Record<string, number>;
  activeScopes: Record<string, boolean>;
  truncated: boolean;
}

export interface SendToCopilotPayload {
  title: string;
  prompt: string;
  itemKind: 'finding' | 'collector' | 'repo' | 'prompt';
  itemRef: Record<string, unknown>;
  activeRepo?: string;
  sessionId?: string;
}

export function buildSendToCopilotPayload(
  kind: 'finding' | 'collector' | 'repo',
  item: Record<string, unknown>,
): SendToCopilotPayload {
  if (kind === 'finding') {
    const id = String(item.id || '');
    const repo = String(item.repo || '');
    const title = String(item.title || id);
    const sc = item.score != null ? Number(item.score).toFixed(2) : '';
    const tgt = item.targetScore != null ? Number(item.targetScore).toFixed(2) : '';
    const plain = (item.plainSummary && typeof item.plainSummary === 'object' ? item.plainSummary : {}) as Record<string, unknown>;
    const what = String(item.whatWeFound || plain.whatWeFound || '').trim();
    const why = String(item.whyItMatters || plain.whyItMatters || '').trim();
    const todo = String(item.whatToDo || plain.whatToDo || item.remediation || '').trim();
    const missing = Array.isArray(item.missingSignals) ? (item.missingSignals as string[]).filter(Boolean) : [];
    const lines = [
      `Analyze single finding ${id} in repo "${repo}": ${title}${sc ? ` (score ${sc}/10${tgt ? `, target ${tgt}` : ''})` : ''}.`,
      what ? `Observation: ${what}` : '',
      why ? `Why it matters: ${why}` : '',
      missing.length > 0 ? `Missing signals: ${missing.join(', ')}.` : '',
      todo ? `Current hint: ${todo}` : '',
      'Give a concise root-cause explanation and step-by-step fix tailored to this repo.',
    ].filter(Boolean);
    return {
      title: `Finding: ${repo ? `${repo} · ` : ''}${title}`.slice(0, 80),
      prompt: lines.join('\n'),
      itemKind: 'finding',
      itemRef: { findingId: id, repo, severity: item.severity, ruleId: item.ruleId || item.criterionId },
      activeRepo: repo || undefined,
    };
  }
  if (kind === 'collector') {
    const cid = String(item.collectorId || '');
    const title = String(item.title || cid);
    const repos = Array.isArray(item.repos) ? (item.repos as string[]) : [];
    const repo = repos.length === 1 ? repos[0] : '';
    const g = (item.guidance && typeof item.guidance === 'object' ? item.guidance : {}) as Record<string, unknown>;
    const why = String(g.whyItMatters || '').trim();
    const plan = Array.isArray(g.improvementPlan) ? (g.improvementPlan as string[]).slice(0, 3) : [];
    const lines = [
      `Prioritize collector "${title}" (${cid}) covering ${Number(item.memberCount || 0)} findings across ${repos.length} repo(s)${repos.length ? ` (${repos.slice(0, 5).join(', ')})` : ''}.`,
      why ? `Why it matters: ${why}` : '',
      plan.length > 0 ? `Baseline steps: ${plan.join(' | ')}` : '',
      'Suggest a phased rollout plan with the highest ROI repos first.',
    ].filter(Boolean);
    return {
      title: `Collector: ${title.slice(0, 60)}`,
      prompt: lines.join('\n'),
      itemKind: 'collector',
      itemRef: { collectorId: cid, memberCount: item.memberCount, repoCount: repos.length },
      activeRepo: repo || undefined,
    };
  }
  const repo = String(item.repoName || item.repo || '');
  return {
    title: `Repo review: ${repo}`,
    prompt: `Summarize the posture and top 3 high-ROI next actions for repository "${repo}".`,
    itemKind: 'repo',
    itemRef: { repo },
    activeRepo: repo || undefined,
  };
}

export const assistantClient = {
  status: () => reqJson<CopilotStatusResponse>('/api/v1/assistant/status'),
  contextPreview: (scopes: Record<string, boolean>, activeRepo?: string) =>
    reqJson<ApiEnvelope & CopilotContextMetrics>('/api/v1/assistant/context', {
      method: 'POST',
      body: JSON.stringify({ scopes, activeRepo }),
    }),
  getConfig: () => reqJson<ApiEnvelope & { config: CopilotConfig }>('/api/v1/assistant/config'),
  saveConfig: (config: Partial<CopilotConfig>) =>
    reqJson<ApiEnvelope & { config: CopilotConfig }>('/api/v1/assistant/config', { method: 'PUT', body: JSON.stringify({ config }) }),
  listSessions: () => reqJson<ApiEnvelope & { sessions: CopilotSessionSummary[] }>('/api/v1/assistant/sessions'),
  createSession: (body: { title?: string; activeRepo?: string; scopes?: Record<string, boolean> }) =>
    reqJson<ApiEnvelope & { session: CopilotSession }>('/api/v1/assistant/sessions', { method: 'POST', body: JSON.stringify(body) }),
  getSession: (id: string) => reqJson<ApiEnvelope & { session: CopilotSession }>(`/api/v1/assistant/sessions/${enc(id)}`),
  updateSession: (id: string, body: { title?: string; activeRepo?: string; scopes?: Record<string, boolean> }) =>
    reqJson<ApiEnvelope & { session: CopilotSession }>(`/api/v1/assistant/sessions/${enc(id)}`, { method: 'PUT', body: JSON.stringify(body) }),
  deleteSession: (id: string) => reqJson<ApiEnvelope & { ok: boolean }>(`/api/v1/assistant/sessions/${enc(id)}`, { method: 'DELETE' }),
  addMemory: (sid: string, text: string) =>
    reqJson<ApiEnvelope & { memory: CopilotMemoryItem; session: CopilotSession }>(`/api/v1/assistant/sessions/${enc(sid)}/memory`, { method: 'POST', body: JSON.stringify({ text }) }),
  removeMemory: (sid: string, memId: string) =>
    reqJson<ApiEnvelope & { ok: boolean; session: CopilotSession }>(`/api/v1/assistant/sessions/${enc(sid)}/memory/${enc(memId)}`, { method: 'DELETE' }),
  listQueue: (sessionId?: string) =>
    reqJson<ApiEnvelope & { tasks: CopilotQueueTask[] }>(`/api/v1/assistant/queue${sessionId ? `?sessionId=${enc(sessionId)}` : ''}`),
  enqueue: (body: SendToCopilotPayload & { runNow?: boolean }) =>
    reqJson<ApiEnvelope & { task: CopilotQueueTask; sessionId: string }>('/api/v1/assistant/queue', { method: 'POST', body: JSON.stringify(body) }),
  cancelTask: (id: string) => reqJson<ApiEnvelope & { task: CopilotQueueTask }>(`/api/v1/assistant/queue/${enc(id)}`, { method: 'DELETE' }),
  retryTask: (id: string) => reqJson<ApiEnvelope & { task: CopilotQueueTask }>(`/api/v1/assistant/queue/${enc(id)}/retry`, { method: 'POST', body: JSON.stringify({ runNow: true }) }),
  listApprovals: (status?: string) =>
    reqJson<ApiEnvelope & { approvals: CopilotApproval[] }>(`/api/v1/assistant/approvals${status ? `?status=${enc(status)}` : ''}`),
  decideApproval: (id: string, approved: boolean, reason = '') =>
    reqJson<ApiEnvelope & { approval: CopilotApproval; session?: CopilotSession | null }>(`/api/v1/assistant/approvals/${enc(id)}/decide`, { method: 'POST', body: JSON.stringify({ approved, reason }) }),
  chat: (body: { sessionId?: string; message: string; scopes?: Record<string, boolean>; activeRepo?: string; allowActions?: boolean }) =>
    reqJson<ApiEnvelope & { reply?: string; session?: CopilotSession; approvals?: CopilotApproval[]; contextMetrics?: { estimatedTokens: number; maxContextTokens: number; budgetPct: number }; model?: string; durationMs?: number; error?: string }>('/api/v1/assistant/chat', { method: 'POST', body: JSON.stringify(body) }),
};
