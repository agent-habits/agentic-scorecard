import type { Page } from '@playwright/test';
import { handlePolicyFixtureRoute } from './policy-fixtures';

const nowIso = new Date().toISOString();
const staleIso = new Date(Date.now() - 40 * 24 * 60 * 60 * 1000).toISOString();

const REPOS = [
  {
    repoName: 'alpha-service',
    path: '/fixtures/alpha-service',
    score: 8.15,
    verdict: { verdict: 'pass', label: 'Pass', threshold: 6.5, scoreBand: 'Strong' },
    lastScannedAt: nowIso,
    stale: false,
    delta: 0.25,
    trendScores: [7.5, 7.7, 7.9, 8.15],
    openFindings: 1,
    highOrCriticalFindings: 0,
    severityCounts: { critical: 0, high: 0, medium: 1, low: 0 },
    archetypes: ['service'],
    componentCount: 3,
    anomalyCount: 0,
    hasOpsEvidence: true,
  },
  {
    repoName: 'beta-lib',
    path: '/fixtures/beta-lib',
    score: 6.65,
    verdict: { verdict: 'hold', label: 'Hold', threshold: 6.5, scoreBand: 'Developing' },
    lastScannedAt: nowIso,
    stale: false,
    delta: -0.1,
    trendScores: [6.8, 6.75, 6.65],
    openFindings: 2,
    highOrCriticalFindings: 1,
    severityCounts: { critical: 0, high: 1, medium: 1, low: 0 },
    archetypes: ['library'],
    componentCount: 2,
    anomalyCount: 1,
    hasOpsEvidence: false,
  },
  {
    repoName: 'gamma-api',
    path: '/fixtures/gamma-api',
    score: 5.35,
    verdict: { verdict: 'block', label: 'Block', threshold: 6.5, scoreBand: 'Foundational' },
    lastScannedAt: nowIso,
    stale: false,
    delta: -0.45,
    trendScores: [5.9, 5.8, 5.35],
    openFindings: 2,
    highOrCriticalFindings: 2,
    severityCounts: { critical: 1, high: 1, medium: 0, low: 0 },
    archetypes: ['api'],
    componentCount: 4,
    anomalyCount: 2,
    hasOpsEvidence: true,
  },
  {
    repoName: 'delta-new',
    path: '/fixtures/delta-new',
    score: null,
    verdict: { verdict: 'not_scanned', label: 'Not scanned', threshold: 6.5, scoreBand: null },
    lastScannedAt: null,
    stale: false,
    delta: null,
    trendScores: [],
    openFindings: 0,
    highOrCriticalFindings: 0,
    severityCounts: { critical: 0, high: 0, medium: 0, low: 0 },
    archetypes: [],
    componentCount: 0,
    anomalyCount: 0,
    hasOpsEvidence: false,
  },
  {
    repoName: 'epsilon-legacy',
    path: '/fixtures/epsilon-legacy',
    score: 6.75,
    verdict: { verdict: 'stale', label: 'Stale', threshold: 6.5, scoreBand: 'Developing' },
    lastScannedAt: staleIso,
    stale: true,
    delta: 0.0,
    trendScores: [6.7, 6.75],
    openFindings: 0,
    highOrCriticalFindings: 0,
    severityCounts: { critical: 0, high: 0, medium: 0, low: 0 },
    archetypes: ['cli'],
    componentCount: 1,
    anomalyCount: 0,
    hasOpsEvidence: false,
  },
];

const FIXTURE_FINDINGS = [
  {
    id: 'fnd-1001',
    repoName: 'gamma-api',
    type: 'gatekeeper',
    severity: 'critical',
    status: 'open',
    priorityIndex: 92,
    title: 'Missing secret scanning in CI workflow',
    discipline: 'security-and-privacy',
    domain: 'secrets-management',
    criterionId: 'sec.secrets.ci-scan',
    effort: 'S',
    estimatedGain: 0.45,
    summary: 'No secret scanner executes on pull requests.',
    remediation: 'Add a secret scanning step to .github/workflows/ci.yml.',
    evidencePaths: ['.github/workflows/ci.yml'],
    firstSeenAt: nowIso,
    lastSeenAt: nowIso,
  },
  {
    id: 'fnd-1002',
    repoName: 'beta-lib',
    type: 'criterion_gap',
    severity: 'high',
    status: 'open',
    priorityIndex: 68,
    title: 'Expand unit test branch coverage',
    discipline: 'testing-and-verification',
    domain: 'unit-testing',
    criterionId: 'test.unit.coverage',
    effort: 'M',
    estimatedGain: 0.3,
    summary: 'Error handling paths lack direct assertions.',
    remediation: 'Add failure-mode unit tests for parser modules.',
    evidencePaths: ['tests/test_parser.py'],
    firstSeenAt: nowIso,
    lastSeenAt: nowIso,
  },
];

export const FIXTURE_PORTFOLIO = {
  schemaVersion: '1.0.0',
  generatedAt: nowIso,
  verdict: { verdict: 'block', label: 'Block', threshold: 6.5 },
  repos: REPOS,
  topFindings: FIXTURE_FINDINGS,
  heatmap: [
    {
      disciplineId: 'security-and-privacy',
      label: 'Security & Privacy',
      scores: { 'alpha-service': 8.2, 'beta-lib': 6.7, 'gamma-api': 5.1, 'delta-new': null, 'epsilon-legacy': 6.8 },
    },
  ],
};

export async function installApiFixtures(page: Page): Promise<void> {
  await page.route('**/api/v1/**', async (route) => {
    const url = new URL(route.request().url());
    const p = url.pathname;
    if (p === '/api/v1/health') {
      return route.fulfill({ json: { status: 'ok', portalMode: 'next', version: '0.5.0-alpha.1', workspaces: 5 } });
    }
    if (p === '/api/v1/portfolio') return route.fulfill({ json: FIXTURE_PORTFOLIO });
    if (p === '/api/v1/repos') return route.fulfill({ json: { schemaVersion: '1.0.0', repos: REPOS } });
    if (p === '/api/v1/findings') {
      return route.fulfill({ json: { schemaVersion: '1.0.0', total: FIXTURE_FINDINGS.length, findings: FIXTURE_FINDINGS, items: FIXTURE_FINDINGS, facets: { repos: [], severities: [], types: [], statuses: [] } } });
    }
    if (p.startsWith('/api/v1/findings/')) {
      return route.fulfill({ json: { schemaVersion: '1.0.0', ...FIXTURE_FINDINGS[0] } });
    }
    if (p === '/api/v1/scans') return route.fulfill({ json: { schemaVersion: '1.0.0', jobs: [] } });
    if (p === '/api/v1/gates') return route.fulfill({ json: { schemaVersion: '1.0.0', gates: [] } });
    if (p.startsWith('/api/v1/policy/criteria/')) {
      const cid = decodeURIComponent(p.slice('/api/v1/policy/criteria/'.length));
      return route.fulfill({
        json: {
          apiVersion: '1.0', generatedAt: nowIso, source: 'saved-run',
          criterionId: cid, disciplineId: 'engineering-design', disciplineTitle: 'Engineering Design',
          domainId: 'eng.solid-principles', domainTitle: 'SOLID Principles', categoryId: 'eng.solid.cat',
          definition: { id: cid, title: 'SRP File Cohesion', evidenceSource: 'internal-repo', tiers: ['standard', 'comprehensive'], weight: 1.5, minRequiredScore: 6.5, isGatekeeper: true, summary: 'Keeps executable source files focused on one responsibility.', whatItMeans: 'Small cohesive files fit comfortably in review.', whyItMatters: 'Lowers regression risk and speeds up edits.', justification: 'Line count is a fast proxy for mixed concerns.', perspectives: [{ lens: 'Canonical origin', summary: 'Robert C. Martin SOLID SRP.' }, { lens: 'When to relax', summary: 'Declarative data tables and generated SDKs.' }], references: [{ title: 'The Single Responsibility Principle', author: 'Robert C. Martin', kind: 'article', section: 'SRP', url: 'https://blog.cleancoder.com/uncle-bob/2014/05/08/SingleReponsibilityPrinciple.html', whyRead: 'Explains actor cohesion.', agentResearchHint: 'Inspect large files for mixed concerns.' }], slotAnchors: { '2': 'Monolithic files', '6': 'Reasonable modules', '9': 'Focused single-responsibility modules' }, improvementPlaybook: ['Split oversized files into focused helpers.'], industryStandards: ['SOLID SRP'] },
          actionSpace: { actionGroupId: 'action:architecture', actionGroupTitle: 'Architecture & Reliability', actionSubId: 'action:architecture/split-oversized-modules', actionSubTitle: 'Split oversized modules & SRP bounds', actionSummary: 'Decompose oversized files.' },
          policyConfig: { defaults: { weight: 1.5, minRequiredScore: 6.5, isGatekeeper: true, evidenceSource: 'internal-repo', tiers: ['standard', 'comprehensive'] }, org: { enabled: true, override: {} }, groups: [], repos: { 'alpha-service': { enabled: true, source: 'inherited', override: {}, effectiveWeight: 1.5, effectiveMinRequiredScore: 6.5, effectiveIsGatekeeper: true, effectiveSeverity: null } } },
          usageByRepo: [{ repo: 'alpha-service', enabled: true, source: 'inherited', status: 'passing', score: 8.2, effectiveWeight: 1.5, effectiveMinRequiredScore: 6.5, effectiveIsGatekeeper: true, effectiveSeverity: null, deltaToThreshold: 1.7, openViolations: 0, evidenceCount: 2, detractorsCount: 0, topDetractor: '', lastScannedAt: nowIso }],
          scoringSummary: { reposTotal: 1, reposEnabled: 1, reposDisabled: 0, reposEvaluated: 1, reposPassing: 1, reposFailing: 0, avgScore: 8.2, minScore: 8.2, maxScore: 8.2, openViolationsTotal: 0, histogram: [{ band: '< 5.0', count: 0 }, { band: '5.0–6.49', count: 0 }, { band: '6.5–7.99', count: 0 }, { band: '8.0–10.0', count: 1 }] },
          violations: [],
        },
      });
    }
    if (p.startsWith('/api/v1/policy/custom/')) {
      const pid = decodeURIComponent(p.slice('/api/v1/policy/custom/'.length));
      return route.fulfill({
        json: {
          apiVersion: '1.0', generatedAt: nowIso, source: 'live',
          policy: { id: pid, title: 'Require CODEOWNERS', description: 'Ensure reviewers are declared.', scope: 'org', scopeTarget: '', disciplineId: 'engineering-design', severity: 'high', rulePattern: '.github/CODEOWNERS', enabled: true },
          summary: { reposTotal: 1, reposApplicable: 1, reposEnabled: 1, reposPassing: 1, reposViolating: 0 },
          usageByRepo: [{ repo: 'alpha-service', applicable: true, disabledByRepo: false, effectiveEnabled: true, checkStatus: 'pass', matchedFiles: ['.github/CODEOWNERS'] }],
        },
      });
    }
    if (await handlePolicyFixtureRoute(p, route, nowIso)) return;
    if (p === '/api/v1/governance') {
      return route.fulfill({ json: { apiVersion: '1.0', generatedAt: nowIso, source: 'live', org: { name: 'Fixture Org', minimumPassScore: 6.5, strictness: 'enterprise-strict', disabledDisciplines: [], disabledCriteria: [], criterionOverrides: {}, customPolicies: [] }, groups: {}, repos: {}, statePath: null, persisted: false } });
    }
    if (p === '/api/v1/policy/catalog') {
      return route.fulfill({
        json: {
          schemaVersion: '1.0.0',
          tier: 'full-catalog',
          disciplineCount: 1,
          totalCriteria: 1,
          registryDisciplines: [
            {
              id: 'security-and-privacy',
              name: 'Security & Privacy',
              criteria: [{ id: 'sec.secrets.ci-scan', title: 'Secret scanning on pull requests', evidenceSource: 'internal-repo' }],
            },
          ],
        },
      });
    }
    if (p === '/api/v1/habits') {
      return route.fulfill({
        json: {
          schemaVersion: '1.0.0',
          repoCount: 2,
          habits: [
            {
              habitId: 'H1',
              title: 'Start with clear intent',
              description: 'Specify goals, constraints, and acceptance criteria before execution.',
              url: 'https://agent-habits.github.io',
              needsOperationalData: false,
              criteriaCount: 4,
              repos: { 'alpha-service': 8.0, 'beta-lib': 6.5 },
            },
            {
              habitId: 'H5',
              title: 'Verify in production-like loops',
              description: 'Track live operational evidence to close the verification loop.',
              url: 'https://agent-habits.github.io',
              needsOperationalData: true,
              criteriaCount: 3,
              repos: { 'alpha-service': null, 'beta-lib': null },
            },
          ],
        },
      });
    }
    if (p === '/api/v1/assistant/status') {
      return route.fulfill({ json: { apiVersion: '1.0', generatedAt: nowIso, source: 'live', available: true, provider: 'ollama', model: 'llama3.2:latest', baseUrl: 'http://127.0.0.1:11434', maxContextTokens: 8192, defaultScopes: { agentHabits: true, appDocs: true, portfolio: true, activeRepo: false, topFindings: false, governance: false }, allowedActions: ['start_scan', 'run_gate'], error: null, pendingApprovalsCount: 1, queuedCount: 1, sessionCount: 1 } });
    }
    if (p === '/api/v1/assistant/context') {
      return route.fulfill({ json: { apiVersion: '1.0', generatedAt: nowIso, source: 'live', estimatedTokens: 1240, maxContextTokens: 8192, budgetPct: 15, scopeTokens: { agentHabits: 420, appDocs: 310, portfolio: 510 }, activeScopes: { agentHabits: true, appDocs: true, portfolio: true }, truncated: false } });
    }
    if (p === '/api/v1/assistant/config') {
      return route.fulfill({ json: { apiVersion: '1.0', generatedAt: nowIso, source: 'live', config: { model: 'llama3.2:latest', provider: '', baseUrl: '', temperature: 0.2, maxContextTokens: 8192, maxHistoryTurns: 12, allowActions: true, allowedActions: ['start_scan', 'run_gate'], defaultScopes: { agentHabits: true, appDocs: true, portfolio: true, activeRepo: false, topFindings: false, governance: false }, systemInstructions: '' } } });
    }
    if (p === '/api/v1/assistant/sessions') {
      return route.fulfill({ json: { apiVersion: '1.0', generatedAt: nowIso, source: 'live', sessions: [{ sessionId: 'ses-1', title: 'Fixture triage', activeRepo: 'alpha-service', scopes: { agentHabits: true, appDocs: true, portfolio: true, activeRepo: false, topFindings: false, governance: false }, messageCount: 1, memoryCount: 1, createdAt: nowIso, updatedAt: nowIso }] } });
    }
    if (p.startsWith('/api/v1/assistant/sessions/')) {
      return route.fulfill({ json: { apiVersion: '1.0', generatedAt: nowIso, source: 'live', session: { sessionId: 'ses-1', title: 'Fixture triage', activeRepo: 'alpha-service', scopes: { agentHabits: true, appDocs: true, portfolio: true, activeRepo: false, topFindings: false, governance: false }, createdAt: nowIso, updatedAt: nowIso, messages: [{ id: 'msg-1', role: 'user', content: 'Review alpha-service', meta: '', createdAt: nowIso, attachments: [], approvalIds: [] }], memory: [{ id: 'mem-1', text: 'Prioritize quick wins.', source: 'user', createdAt: nowIso }] } } });
    }
    if (p === '/api/v1/assistant/queue') {
      return route.fulfill({ json: { apiVersion: '1.0', generatedAt: nowIso, source: 'live', tasks: [{ queueId: 'tsk-1', sessionId: 'ses-1', title: 'Finding: Missing secret scan', prompt: 'Analyze finding', itemKind: 'finding', itemRef: { findingId: 'fnd-1' }, activeRepo: 'alpha-service', status: 'awaiting_approval', createdAt: nowIso, approvalIds: ['apr-1'] }] } });
    }
    if (p === '/api/v1/settings/providers/discover') {
      return route.fulfill({
        json: {
          apiVersion: '1.0', generatedAt: nowIso, source: 'live',
          hardware: { os: 'Linux', arch: 'x86_64', cpuCount: 8, dockerInstalled: true, composeAvailable: true, dockerDaemonRunning: true, dockerServerVersion: '27.1', insideContainer: false, dockerSocketAvailable: false, canControlDocker: true, isAppleSilicon: false, nvidiaGpuDetected: true, gpuName: 'NVIDIA RTX 4070', vramGb: 8.0, recommendedMode: 'bundled-llm', gpuOverrideEnabled: true },
          discovery: { reachable: true, provider: 'ollama', baseUrl: 'http://127.0.0.1:11434', tagsUrl: 'http://127.0.0.1:11434/api/tags', installedCount: 2, models: [{ name: 'qwen2.5-coder:7b', sizeGB: 4.7, family: 'qwen2', parameterSize: '7.6B', paramBillions: 7.6, quantization: 'Q4_K_M', isEmbedding: false, fitsVram: true }, { name: 'llama3.2:latest', sizeGB: 2.0, family: 'llama', parameterSize: '3.2B', paramBillions: 3.2, quantization: 'Q4_K_M', isEmbedding: false, fitsVram: true }], runningModels: [], recommendedRoleAssignments: { fastFileFirstTriage: 'llama3.2:latest', codeDisciplineChair: 'qwen2.5-coder:7b', adversarialProsecutor: 'llama3.2:latest', chiefArbiter: 'qwen2.5-coder:7b', deepCrossFileSynthesizer: 'qwen2.5-coder:7b' }, crossFamilyAdversarialPair: true, pullRecommendations: [], curatedCatalog: [], hostVramGb: 8.0 },
          providers: { provider: 'ollama', baseUrl: 'http://127.0.0.1:11434', primaryModel: 'qwen2.5-coder:7b', adversarialModel: 'llama3.2:latest', arbiterModel: 'qwen2.5-coder:7b', apiKeySet: false },
          pulls: [],
        },
      });
    }
    if (p === '/api/v1/settings/providers/pulls') {
      return route.fulfill({ json: { apiVersion: '1.0', generatedAt: nowIso, source: 'live', pulls: [] } });
    }
    if (p === '/api/v1/settings/runtime') {
      return route.fulfill({
        json: {
          apiVersion: '1.0', generatedAt: nowIso, source: 'live',
          hardware: { os: 'Linux', arch: 'x86_64', cpuCount: 8, dockerInstalled: true, composeAvailable: true, dockerDaemonRunning: true, dockerServerVersion: '27.1', insideContainer: false, dockerSocketAvailable: false, canControlDocker: true, isAppleSilicon: false, nvidiaGpuDetected: true, gpuName: 'NVIDIA RTX 4070', vramGb: 8.0, recommendedMode: 'bundled-llm', gpuOverrideEnabled: true },
          config: { runtimeMode: 'host-ollama', services: { llmRuntime: true, scoringDb: false, scoringService: false }, gpuMode: 'auto', ollamaPort: 11435, postgresPort: 5432, portalPort: 8766, apiPort: 8780, mountWorkspaces: true, extraModels: [], projectName: 'agentic-scorecard' },
          generated: { config: { runtimeMode: 'host-ollama', services: { llmRuntime: true, scoringDb: false, scoringService: false }, gpuMode: 'auto', ollamaPort: 11435, postgresPort: 5432, portalPort: 8766, apiPort: 8780, mountWorkspaces: true, extraModels: [], projectName: 'agentic-scorecard' }, enabledServices: ['llm-runtime'], effectiveGpuMode: 'nvidia', composePath: '/fixtures/docker-compose.generated.yml', envPath: '/fixtures/docker-runtime.env', composeExists: false, composeYaml: 'services:\n  llm-runtime:\n    image: ollama/ollama:latest\n', envFileContent: 'OLLAMA_PORT=11435\n', command: ['docker', 'compose', 'up', '-d'], commandString: 'docker compose -p agentic-scorecard -f /fixtures/docker-compose.generated.yml up -d --build', warnings: [] },
          containers: { available: true, containers: [], note: 'No containers currently running.' },
          hostOllamaReachable: true, workspaceCount: 5,
        },
      });
    }
    if (p === '/api/v1/settings/providers') {
      return route.fulfill({ json: { schemaVersion: '1.0.0', ollama: { reachable: false, url: 'http://127.0.0.1:11434', models: [] } } });
    }
    if (p === '/api/v1/settings/integrations') {
      return route.fulfill({ json: { schemaVersion: '1.0.0', integrations: [{ id: 'github-actions', name: 'GitHub Actions', status: 'ACTIVE', description: 'PR check integration.' }], activeCount: 1, configurableCount: 0, comingSoonCount: 0 } });
    }
    if (p.endsWith('/export') && (p.startsWith('/api/v1/repos/') || p.startsWith('/api/v1/scans/history/'))) {
      return route.fulfill({
        json: {
          apiVersion: '1.0', generatedAt: nowIso, source: 'saved-run',
          repoName: 'alpha-service', format: 'agent-md', filename: 'alpha-service-agent-brief.md',
          mimeType: 'text/markdown; charset=utf-8',
          content: '# Coding-Agent Action Brief — `alpha-service`\n\n- https://agent-habits.github.io\n',
          meta: { score: 8.15, tier: 'B', actionCount: 2, findingCount: 1, contextUrls: { agentHabits: 'https://agent-habits.github.io', sevenHabits: 'https://agent-habits.github.io/habits/', agenticScorecardSite: 'https://agent-habits.github.io/agentic-scorecard/' } },
        },
      });
    }
    if (p.startsWith('/api/v1/repos/') && p.endsWith('/scorecard')) {
      return route.fulfill({
        json: {
          schemaVersion: '1.0.0',
          repoName: 'alpha-service',
          summary: { finalScore: 8.15 },
          disciplines: [
            {
              id: 'security-and-privacy',
              name: 'Security & Privacy',
              score: 8.2,
              domains: [
                {
                  id: 'secrets-management',
                  name: 'Secrets Management',
                  score: 8.2,
                  criteria: [{ id: 'sec.secrets.ci-scan', title: 'Secret scanning', score: 8.2, tier: 'basic' }],
                },
              ],
            },
          ],
        },
      });
    }
    if (p.startsWith('/api/v1/repos/') && p.endsWith('/components')) {
      return route.fulfill({ json: { schemaVersion: '1.0.0', repoName: 'alpha-service', componentCount: 0, anomalyCount: 0, components: [], anomalies: [] } });
    }
    if (p.startsWith('/api/v1/repos/') && p.endsWith('/history')) {
      return route.fulfill({ json: { schemaVersion: '1.0.0', repoName: 'alpha-service', runs: [] } });
    }
    if (p.startsWith('/api/v1/repos/') && p.endsWith('/config')) {
      return route.fulfill({ json: { schemaVersion: '1.0.0', repoName: 'alpha-service', config: {}, configPath: 'agentic-scorecard.config.json' } });
    }
    if (p.startsWith('/api/v1/repos/')) {
      return route.fulfill({ json: { schemaVersion: '1.0.0', ...REPOS[0] } });
    }
    return route.fulfill({ json: { schemaVersion: '1.0.0', ok: true } });
  });
}
