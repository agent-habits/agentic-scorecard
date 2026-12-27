import { describe, expect, it } from 'vitest';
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

  it('marks operational habits explicitly as Needs operational data', () => {
    expect(habitDisplayState({ needsOperationalData: true, repos: { a: 6.8 } })).toEqual({ label: 'Needs operational data', tone: 'neutral' });
    expect(habitDisplayState({ needsOperationalData: false, repos: { a: 8.1 } })).toEqual({ label: 'Practiced', tone: 'pass' });
    expect(habitDisplayState({ needsOperationalData: false, repos: {} })).toEqual({ label: 'Not scored', tone: 'neutral' });
  });
});
