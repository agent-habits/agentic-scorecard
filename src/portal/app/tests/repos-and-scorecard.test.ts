import { describe, expect, it } from 'vitest';
import {
  configToFormState,
  filterScorecardTree,
  formStateToConfigUpdates,
  type ScorecardDiscipline,
} from '../src/lib/scorecard-helpers';

const sampleTree: ScorecardDiscipline[] = [
  {
    id: 'engineering-design',
    title: 'Engineering',
    score: 7.5,
    domains: [
      {
        id: 'eng.solid',
        categories: [
          {
            id: 'eng.cat',
            criteria: [
              { id: 'eng.pass', title: 'Passing', score: 8.2 },
              { id: 'eng.fail', title: 'Below bar', score: 5.9 },
            ],
          },
        ],
      },
    ],
  },
  {
    id: 'quality',
    title: 'Quality',
    score: 6.2,
    domains: [
      {
        id: 'qual.tests',
        categories: [{ id: 'qual.cat', criteria: [{ id: 'qual.low', title: 'Low', score: 6.1 }] }],
      },
    ],
  },
];

describe('scorecard tree & config form helpers', () => {
  it('filters by discipline and below-threshold toggle', () => {
    const onlyEng = filterScorecardTree(sampleTree, { disciplineFilter: 'engineering-design' });
    expect(onlyEng).toHaveLength(1);
    expect(onlyEng[0].id).toBe('engineering-design');

    const below = filterScorecardTree(sampleTree, { belowThresholdOnly: true, threshold: 6.5 });
    expect(below).toHaveLength(2);
    expect(below[0].domains![0].categories![0].criteria!.map((c) => c.id)).toEqual(['eng.fail']);
  });

  it('round-trips config form state into updates payload', () => {
    const form = configToFormState({
      profile: 'standard',
      scoringStrictness: 'balanced',
      planningHorizon: 'next-step',
      minimumPassScore: 7.0,
      maxFileLines: 300,
      excludePaths: ['dist/**', 'tmp/**'],
      disabledDisciplines: ['artistic-audiovisual'],
    });
    const upd = formStateToConfigUpdates(form);
    expect(upd.profile).toBe('standard');
    expect(upd.minimumPassScore).toBe(7.0);
    expect(upd.excludePaths).toEqual(['dist/**', 'tmp/**']);
    expect(upd.disabledDisciplines).toEqual(['artistic-audiovisual']);
  });
});
