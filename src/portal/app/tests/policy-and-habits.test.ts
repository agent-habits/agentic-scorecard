import { describe, expect, it } from 'vitest';
import { buildRepoNavGroups } from '../src/components/NavRail';
import { filterPolicyDisciplines, habitDisplayState } from '../src/lib/policy-helpers';

describe('policy catalog and agent habits helpers', () => {
  const sample = [
    {
      id: 'engineering-design',
      title: 'Engineering',
      criteria: [
        { id: 'eng.a', title: 'SRP', tiers: ['lite', 'standard', 'comprehensive'] },
        { id: 'eng.b', title: 'Zero-CDN', tiers: ['standard', 'comprehensive'] },
      ],
    },
  ];

  it('filters criteria by tier and search query', () => {
    expect(filterPolicyDisciplines(sample, { tier: 'lite' })[0].criteria).toHaveLength(1);
    expect(filterPolicyDisciplines(sample, { query: 'zero-cdn' })[0].criteria?.map((c) => c.id)).toEqual(['eng.b']);
    expect(filterPolicyDisciplines(sample, { query: 'nope' })).toHaveLength(0);
  });

  it('scores habits when repo criteria exist and reserves Needs operational data for unscored ops-only habits', () => {
    expect(habitDisplayState({ needsOperationalData: true, repos: {} })).toEqual({ label: 'Needs operational data', tone: 'neutral' });
    expect(habitDisplayState({ needsOperationalData: false, repos: { a: 6.4 } })).toEqual({ label: 'Needs work', tone: 'hold' });
    expect(habitDisplayState({ needsOperationalData: false, repos: { a: 8.1 } })).toEqual({ label: 'Practiced', tone: 'pass' });
    expect(habitDisplayState({ needsOperationalData: false, repos: {} })).toEqual({ label: 'Not scored', tone: 'neutral' });
  });

  it('builds single-repo scoped navigation including Policy and Agent Habits', () => {
    const groups = buildRepoNavGroups('my-repo');
    const hrefs = groups.flatMap((g) => g.items.map((i) => i.href));
    expect(hrefs).toContain('/repos/my-repo');
    expect(hrefs).toContain('/repos/my-repo/policy');
    expect(hrefs).toContain('/repos/my-repo/habits');
    expect(hrefs).toContain('/repos/my-repo/scans');
    expect(hrefs).toContain('/repos/my-repo/gates');
    expect(hrefs).toContain('/repos/my-repo/telemetry');
  });
});
