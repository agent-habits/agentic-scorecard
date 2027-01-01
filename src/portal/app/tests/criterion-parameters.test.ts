import { describe, expect, it } from 'vitest';
import { buildParameterPatch } from '../src/components/CriterionParametersPanel';

describe('CriterionParametersPanel helpers', () => {
  it('serializes only valid numeric parameter drafts and omits blanks', () => {
    expect(buildParameterPatch({
      idealFileLines: '650',
      hardCeilingLines: ' ',
      maxCyclomaticComplexity: '25',
      invalid: 'abc',
      empty: '',
    })).toEqual({
      idealFileLines: 650,
      maxCyclomaticComplexity: 25,
    });
  });

  it('returns empty object when all drafts are blank', () => {
    expect(buildParameterPatch({ idealFileLines: '', hardCeilingLines: '' })).toEqual({});
  });
});
