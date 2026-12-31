import type { Page } from '@playwright/test';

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
      return route.fulfill({ json: { status: 'ok', portalMode: 'next', version: '0.3.0-alpha.5', workspaces: 5 } });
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
          definition: { id: cid, title: 'SRP File Cohesion', evidenceSource: 'internal-repo', tiers: ['standard', 'comprehensive'], weight: 1.5, minRequiredScore: 6.5, isGatekeeper: true, slotAnchors: { '2': 'Monolithic files', '6': 'Reasonable modules', '9': 'Focused single-responsibility modules' }, improvementPlaybook: ['Split oversized files into focused helpers.'], industryStandards: ['SOLID SRP'] },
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
