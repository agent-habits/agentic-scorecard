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
    const errMsg = (parsed as { error?: string })?.error || `${res.status} ${res.statusText}`;
    throw new Error(errMsg);
  }
  return parsed as T;
}

export interface DiscoveredModel {
  name: string;
  sizeGB: number;
  family: string;
  parameterSize: string;
  paramBillions: number;
  quantization: string;
  isEmbedding?: boolean;
  fitsVram?: boolean;
}

export interface HardwareProfile {
  os: string;
  arch: string;
  cpuCount: number;
  dockerInstalled: boolean;
  composeAvailable: boolean;
  dockerDaemonRunning?: boolean;
  dockerServerVersion?: string | null;
  insideContainer?: boolean;
  dockerSocketAvailable?: boolean;
  canControlDocker?: boolean;
  isAppleSilicon: boolean;
  nvidiaGpuDetected: boolean;
  gpuName: string | null;
  vramGb?: number | null;
  recommendedMode: string;
  gpuOverrideEnabled: boolean;
}

export interface ModelPullJob {
  jobId: string;
  model: string;
  baseUrl: string;
  status: 'pulling' | 'completed' | 'failed';
  progressPct: number;
  detail: string;
  startedAt: string;
  finishedAt?: string | null;
  error?: string | null;
}

export interface ProviderDiscoveryResponse extends ApiEnvelope {
  hardware: HardwareProfile;
  discovery: {
    reachable: boolean;
    provider: string;
    baseUrl: string;
    tagsUrl: string;
    installedCount: number;
    models: DiscoveredModel[];
    runningModels: Array<{ name: string; sizeVramGB: number }>;
    recommendedRoleAssignments: {
      fastFileFirstTriage: string;
      codeDisciplineChair: string;
      adversarialProsecutor: string;
      chiefArbiter: string;
      deepCrossFileSynthesizer: string;
    };
    crossFamilyAdversarialPair: boolean;
    pullRecommendations: Array<{ model: string; role: string; approxSizeGB: number; why: string; command: string }>;
    curatedCatalog: Array<{ model: string; role: string; approxSizeGB: number; why: string }>;
    hostVramGb?: number | null;
    error?: string | null;
  };
  providers: {
    provider: string;
    baseUrl: string;
    primaryModel: string;
    adversarialModel: string;
    arbiterModel: string;
    apiKeySet: boolean;
  };
  pulls: ModelPullJob[];
}

export interface RuntimeConfig {
  runtimeMode: 'host-ollama' | 'bundled-docker' | 'openai-compatible';
  services: { llmRuntime: boolean; scoringDb: boolean; scoringService: boolean };
  gpuMode: 'auto' | 'nvidia' | 'cpu';
  ollamaPort: number;
  postgresPort: number;
  portalPort: number;
  apiPort: number;
  mountWorkspaces: boolean;
  extraModels: string[];
  projectName: string;
}

export interface GeneratedComposeInfo {
  config: RuntimeConfig;
  enabledServices: string[];
  effectiveGpuMode: 'nvidia' | 'cpu';
  composePath: string;
  envPath: string;
  composeExists: boolean;
  composeYaml: string;
  envFileContent: string;
  command: string[];
  commandString: string;
  warnings: string[];
}

export interface ComposeContainer {
  service: string;
  name: string;
  state: string;
  status: string;
  health: string;
  ports: string;
  image: string;
}

export interface RuntimeSnapshotResponse extends ApiEnvelope {
  hardware: HardwareProfile;
  config: RuntimeConfig;
  generated: GeneratedComposeInfo;
  containers: { available: boolean; containers: ComposeContainer[]; note?: string; error?: string };
  hostOllamaReachable: boolean;
  workspaceCount: number;
}

export interface ComposeActionResponse extends ApiEnvelope {
  ok: boolean;
  action: string;
  command?: string;
  exitCode?: number;
  stdout?: string;
  stderr?: string;
  error?: string;
  generated?: GeneratedComposeInfo;
  containers?: ComposeContainer[];
}

export const runtimeClient = {
  discoverProviders: (opts?: { provider?: string; baseUrl?: string }) => {
    const p = new URLSearchParams();
    if (opts?.provider) p.set('provider', opts.provider);
    if (opts?.baseUrl) p.set('baseUrl', opts.baseUrl);
    const qs = p.toString();
    return reqJson<ProviderDiscoveryResponse>(`/api/v1/settings/providers/discover${qs ? `?${qs}` : ''}`);
  },
  listPulls: () => reqJson<ApiEnvelope & { pulls: ModelPullJob[] }>('/api/v1/settings/providers/pulls'),
  pullModel: (model: string, baseUrl?: string) =>
    reqJson<ApiEnvelope & { job: ModelPullJob; pulls: ModelPullJob[] }>('/api/v1/settings/providers/pull', {
      method: 'POST',
      body: JSON.stringify({ model, baseUrl }),
    }),
  getRuntime: () => reqJson<RuntimeSnapshotResponse>('/api/v1/settings/runtime'),
  saveRuntime: (config: RuntimeConfig) =>
    reqJson<RuntimeSnapshotResponse>('/api/v1/settings/runtime', {
      method: 'PUT',
      body: JSON.stringify({ config }),
    }),
  runRuntimeAction: (body: { action: string; config?: RuntimeConfig; service?: string; confirm?: boolean }) =>
    reqJson<ComposeActionResponse>('/api/v1/settings/runtime/action', {
      method: 'POST',
      body: JSON.stringify(body),
    }),
};
