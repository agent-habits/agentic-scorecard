import type { Route } from '@playwright/test';

export async function handlePolicyFixtureRoute(p: string, route: Route, nowIso: string): Promise<boolean> {
  if (p === '/api/v1/policy/presets') {
    await route.fulfill({
      json: {
        apiVersion: '1.0', generatedAt: nowIso, source: 'live',
        presets: [
          { id: 'prototype-solo', label: 'Prototype / Solo', summary: 'Fast observational posture with relaxed bounds.', recommendedFor: 'Prototypes', profile: 'lite', enforcement: 'observe-only', scoringStrictness: 'lenient', minimumPassScore: 5.0, blockOnRegression: false, standards: { idealFileLines: 750, hardCeilingLines: 1500 } },
          { id: 'team-production', label: 'Team Production', summary: 'Balanced defaults without hard CI blocks.', recommendedFor: 'Team repos', profile: 'standard', enforcement: 'advisory', scoringStrictness: 'balanced', minimumPassScore: 6.5, blockOnRegression: false, standards: { idealFileLines: 500, hardCeilingLines: 1000 } },
          { id: 'enterprise-governed', label: 'Enterprise Governed', summary: 'Strict gatekeepers and regression blocking.', recommendedFor: 'Critical platforms', profile: 'comprehensive', enforcement: 'enforced', scoringStrictness: 'enterprise-strict', minimumPassScore: 7.0, blockOnRegression: true, standards: { idealFileLines: 400, hardCeilingLines: 800 } },
          { id: 'observe-only', label: 'Observe Only', summary: 'Comprehensive visibility with zero blocks.', recommendedFor: 'Onboarding repos', profile: 'comprehensive', enforcement: 'observe-only', scoringStrictness: 'balanced', minimumPassScore: 6.5, blockOnRegression: false, standards: { idealFileLines: 500, hardCeilingLines: 1000 } },
        ],
      },
    });
    return true;
  }
  if (p.startsWith('/api/v1/policy/disciplines/')) {
    const did = decodeURIComponent(p.slice('/api/v1/policy/disciplines/'.length));
    await route.fulfill({
      json: {
        apiVersion: '1.0', generatedAt: nowIso, source: 'live',
        disciplineId: did, title: 'Engineering Design & Architecture', scope: 'core', origin: 'core', weight: 1.5, tiers: ['lite', 'standard', 'comprehensive'],
        sourceDoc: `rubrics/disciplines/${did}/discipline.md`,
        summary: 'Checks whether code is decomposed into cohesive, contract-bounded modules.',
        whatItMeans: 'Small focused modules simplify edits and review.',
        whyItMatters: 'Reduces regression risk and speeds up delivery.',
        justification: 'Architecture determines long-term changeability.',
        perspectives: [{ lens: 'Canonical origin', summary: 'SOLID Principles & DDD.' }, { lens: 'When to relax', summary: 'Throwaway prototypes and data tables.' }],
        references: [{ title: 'The Clean Architecture', author: 'Robert C. Martin', kind: 'article', section: 'Boundaries', url: 'https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html', whyRead: 'Visual mental model for pure core isolation.', agentResearchHint: 'Inspect core imports.' }],
        persona: { role: 'Principal Architect', personality: 'Focused on cohesive modules.', expertise: ['SOLID'] },
        bestPractices: ['Isolate domain logic from I/O.'], considerations: [], evaluationMethods: [], improvementPlaybook: ['Extract pure modules cleanly.'], docsToFollow: ['AGENTS.md'],
        orgEnabled: true, domainCount: 1, criteriaCount: 1,
        domains: [{ id: 'eng.solid-principles', title: 'SOLID Principles & Modularity', summary: 'Keeps modules focused and extensible.', weight: 1.0, criteriaCount: 1, criteriaIds: ['eng.solid.srp.file-cohesion'] }],
        repoScores: [{ repo: 'alpha-service', score: 8.15 }],
      },
    });
    return true;
  }
  if (p.startsWith('/api/v1/policy/domains/')) {
    const domId = decodeURIComponent(p.slice('/api/v1/policy/domains/'.length));
    await route.fulfill({
      json: {
        apiVersion: '1.0', generatedAt: nowIso, source: 'live',
        domainId: domId, disciplineId: 'engineering-design', disciplineTitle: 'Engineering Design & Architecture',
        title: 'SOLID Principles & Modularity', weight: 1.0, tiers: ['lite', 'standard', 'comprehensive'],
        sourceDoc: `rubrics/disciplines/engineering-design/domains/${domId}/domain.md`,
        summary: 'Checks single responsibility and declarative extensibility.',
        whatItMeans: 'Adding rules touches one file, not five switches.',
        whyItMatters: 'Keeps PRs small and predictable.',
        justification: 'Without cohesion boundaries, files grow brittle.',
        perspectives: [{ lens: 'Canonical origin', summary: 'Robert C. Martin SOLID.' }, { lens: 'Pragmatic delivery', summary: 'Split when responsibilities diverge.' }],
        references: [{ title: 'Clean Architecture', author: 'Robert C. Martin', kind: 'book', section: 'Ch. 7-11', url: 'https://blog.cleancoder.com/uncle-bob/2020/10/18/Solid-Relevance.html', whyRead: 'Practical SRP/OCP relevance.', agentResearchHint: 'Check largest modules.' }],
        persona: { role: 'SOLID Lead', personality: 'Prefers small cohesive files.', expertise: ['SRP'] },
        bestPractices: ['One actor per module.'], considerations: ['Exclude generated assets.'], evaluationMethods: [], docsToFollow: [],
        criteriaCount: 1,
        categories: [{ id: 'eng.solid.srp-and-ocp', title: 'Single Responsibility & OCP', criteria: [{ id: 'eng.solid.srp.file-cohesion', title: 'File Cohesion & SRP Bounds', summary: 'Configurable ideal/hard line bounds.', weight: 1.0, minRequiredScore: 8.0, isGatekeeper: true, evidenceSource: 'internal-repo', tiers: ['lite', 'standard', 'comprehensive'] }] }],
        repoScores: [{ repo: 'alpha-service', score: 8.2 }],
      },
    });
    return true;
  }
  if (p === '/api/v1/policy/simulate') {
    await route.fulfill({
      json: {
        apiVersion: '1.0', generatedAt: nowIso, source: 'live',
        simulated: true, mutated: false, scope: 'org', scopeTarget: '',
        summary: { reposEvaluated: 3, reposChanged: 2, avgScoreBefore: 6.72, avgScoreAfter: 6.72, avgScoreDelta: 0.0, totalFindingsDelta: 1, newlyPassingRepos: 0, newlyBelowThresholdRepos: 1 },
        repos: [{ repo: 'beta-lib', scoreBefore: 6.65, scoreAfter: 6.65, scoreDelta: 0, thresholdBefore: 6.5, thresholdAfter: 7.0, openFindingsBefore: 2, openFindingsAfter: 3, findingsDelta: 1, statusBefore: 'passing', statusAfter: 'below_threshold', statusChange: 'regressed' }],
      },
    });
    return true;
  }
  if (p.endsWith('/config/explain')) {
    await route.fulfill({
      json: {
        apiVersion: '1.0', generatedAt: nowIso, source: 'live',
        repoName: 'alpha-service', configPath: 'scorecard.yaml', configFormat: 'yaml', preset: 'team-production', presetSource: 'repo-file',
        layers: ['default', 'preset', 'org', 'group', 'repo-file', 'app-override'], groups: [],
        knobs: [{ key: 'preset', label: 'Governance Preset', value: 'team-production', source: 'repo-file', sourceDetail: 'scorecard.yaml', rationale: 'Named baseline bundle.', inheritedValue: null, overridden: true }],
      },
    });
    return true;
  }
  if (p.endsWith('/config/export-yaml')) {
    await route.fulfill({
      json: {
        apiVersion: '1.0', generatedAt: nowIso, source: 'live',
        repoName: 'alpha-service', existingConfigPath: 'agentic-scorecard.config.json', existingFormat: 'json',
        yamlContent: '# Agentic Scorecard config\npreset: team-production  # balanced defaults\n', lineCount: 2, diffLines: ['--- agentic-scorecard.config.json', '+++ scorecard.yaml'], preset: 'team-production',
      },
    });
    return true;
  }
  if (p === '/api/v1/assistant/approvals') {
    await route.fulfill({
      json: {
        apiVersion: '1.0', generatedAt: nowIso, source: 'live',
        approvals: [
          { approvalId: 'apr-1', sessionId: 'ses-1', queueId: 'tsk-1', kind: 'access', action: 'request_context_access', label: 'Unlock Top Findings context', params: { scopes: ['topFindings'] }, status: 'pending', createdAt: nowIso },
          { approvalId: 'apr-2', sessionId: 'ses-1', queueId: 'tsk-2', kind: 'action', action: 'propose_policy_diff', label: 'Switch org to Observe Only', params: { scope: 'org', preset: 'observe-only', minimumPassScore: 6.5, reasoning: 'Avoid hard blocks while baselining new repos.', diffRows: [{ field: 'preset', label: 'Posture preset', before: 'enterprise-governed', after: 'observe-only' }, { field: 'minimumPassScore', label: 'Reference score', before: 7.0, after: 6.5 }], impactPreview: { reposEvaluated: 3, avgScoreBefore: 6.72, avgScoreAfter: 6.72, totalFindingsDelta: -1, newlyPassingRepos: 1, newlyBelowThresholdRepos: 0 } }, status: 'pending', createdAt: nowIso },
        ],
      },
    });
    return true;
  }
  return false;
}
