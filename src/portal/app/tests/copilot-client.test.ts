import { describe, expect, it } from 'vitest';
import { assistantClient, buildSendToCopilotPayload } from '../src/api/assistant-client';

describe('assistant-client Send to Copilot payload builder', () => {
  it('builds enriched single-finding, collector, and repo payloads', () => {
    const f = buildSendToCopilotPayload('finding', {
      id: 'fnd-123',
      repo: 'alpha',
      title: 'Missing secret scan',
      severity: 'critical',
      ruleId: 'sec.secrets.ci',
      score: 1.69,
      targetScore: 7.25,
      whatWeFound: 'Verified 0/5 guardrail signals.',
      whyItMatters: 'Agents guess repo boundaries.',
      missingSignals: ['Root AI entrypoint file', 'Runnable verification commands'],
      remediation: 'Add scanner step',
    });
    expect(f.itemKind).toBe('finding');
    expect(f.activeRepo).toBe('alpha');
    expect(f.title).toContain('alpha');
    expect(f.prompt).toContain('fnd-123');
    expect(f.prompt).toContain('1.69/10');
    expect(f.prompt).toContain('Root AI entrypoint file');
    expect(f.prompt).toContain('Add scanner step');

    const c = buildSendToCopilotPayload('collector', {
      collectorId: 'col-99',
      title: 'Harden secret hygiene',
      memberCount: 12,
      repos: ['alpha', 'beta'],
      guidance: {
        whyItMatters: 'Prevents leaked tokens.',
        improvementPlan: ['Add .env.example', 'Enable CI secret scan'],
      },
    });
    expect(c.itemKind).toBe('collector');
    expect(c.activeRepo).toBeUndefined();
    expect(c.prompt).toContain('12 findings');
    expect(c.prompt).toContain('2 repo(s)');
    expect(c.prompt).toContain('Prevents leaked tokens.');
    expect(c.prompt).toContain('Add .env.example');

    const r = buildSendToCopilotPayload('repo', { repoName: 'gamma-api' });
    expect(r.itemKind).toBe('repo');
    expect(r.activeRepo).toBe('gamma-api');
    expect(r.prompt).toContain('gamma-api');
    expect(typeof assistantClient.retryTask).toBe('function');
    expect(typeof assistantClient.contextPreview).toBe('function');
  });
});
