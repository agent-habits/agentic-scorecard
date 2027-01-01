import { describe, expect, it } from 'vitest';
import { buildFqlFromFilters, parseMulti, serializeMulti } from '../src/lib/findings-jql';

describe('findings-jql helpers', () => {
  it('parses and serializes comma-separated multi values cleanly', () => {
    expect(parseMulti('critical, high, critical, ')).toEqual(['critical', 'high']);
    expect(parseMulti('')).toEqual([]);
    expect(serializeMulti(['repo-a', ' repo-b ', 'repo-a', ''])).toBe('repo-a,repo-b');
  });

  it('builds readable FQL from active multiselect filters', () => {
    const fql = buildFqlFromFilters({
      repo: ['repo-a'],
      component: [],
      directory: [],
      file: [],
      discipline: [],
      domain: [],
      criterion: [],
      severity: ['critical', 'high'],
      effortTier: ['simple'],
      valueBand: [],
      deltaPreset: 'gain:0.2',
      ftype: [],
      status: [],
      label: [],
      actionGroup: ['action:ai-guardrails'],
      actionSub: [],
      q: 'secret scan',
    });
    expect(fql).toBe(
      'repo = repo-a AND severity IN (critical, high) AND effort = simple AND area = "action:ai-guardrails" AND gain >= 0.2 AND text ~ "secret scan"',
    );
  });

  it('omits repo clause when repoScope is already fixed', () => {
    const fql = buildFqlFromFilters(
      {
        repo: ['repo-a'], component: [], directory: [], file: [], discipline: [], domain: [],
        criterion: [], severity: ['high'], effortTier: [], valueBand: [], deltaPreset: 'delta:1.0',
        ftype: [], status: [], label: [], actionGroup: [], actionSub: [], q: '',
      },
      'repo-a',
    );
    expect(fql).toBe('severity = high AND delta >= 1.0');
  });
});
