/* Auto-generated from src/portal/api-schema/*.schema.json via `npm run gen:types`. Do not edit manually. */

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

export interface Finding {
  id: string;
  repo: string;
  type: "required_check" | "criterion_gap" | "component_anomaly" | "structural_lint" | "operational_gap";
  severity: "critical" | "high" | "medium" | "low";
  status: "open" | "accepted_risk" | "dismissed" | "exported";
  statusReason?: string;
  ruleId: string;
  title: string;
  disciplineId?: string;
  path?: string;
  lineBucket?: number;
  score?: number | null;
  targetScore?: number | null;
  priorityIndex: number;
  effort: "S" | "M" | "L";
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
}

export interface PortfolioResponse extends ApiEnvelope {
  verdict: Record<string, unknown>;
  repos: Array<Record<string, unknown>>;
  topFindings: Array<Finding>;
  heatmap: Array<Record<string, unknown>>;
}

export interface RepoSummaryResponse extends ApiEnvelope {
  repoName: string;
  repoPath?: string;
  verdict: Record<string, unknown>;
  summary?: Record<string, unknown>;
  disciplines: Array<Record<string, unknown>>;
  trend: Array<Record<string, unknown>>;
  findingCounts?: Record<string, unknown>;
}

export interface ScanJob {
  jobId: string;
  repo: string;
  profile: string;
  mode: string;
  status: "queued" | "running" | "completed" | "failed" | "cancelled";
  progressPct: number;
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
  score: number | null;
  delta?: number | null;
  trendScores?: number[];
  severityCounts?: { critical: number; high: number; medium: number; low: number };
  tier?: string | null;
  lastScannedAt?: string | null;
  openFindings: number;
  highOrCriticalFindings: number;
  componentCount: number;
  anomalyCount: number;
  rubricFingerprint: string;
}
