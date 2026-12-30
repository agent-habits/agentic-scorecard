import { describe, expect, it } from 'vitest';
import type { Finding } from '../src/api/types';
import { buildAnchorLevels, formatDisciplineShort } from '../src/components/Charts';
import { formatEffortTier, formatFindingType, formatValueBand, getTypeSpecificActions, groupFindings } from '../src/lib/findings-helpers';

const baseFinding: Finding = {
  id: 'fnd-0123456789abcdef',
  repo: 'demo',
  type: 'component_anomaly',
  severity: 'medium',
  status: 'open',
  ruleId: 'MATURITY_MISMATCH',
  title: 'Component mismatch',
  path: 'src/sub',
  priorityIndex: 4.5,
  effort: 'S',
  estimatedGain: 0.2,
  evidence: ['ev'],
  remediation: 'Fix it',
  actions: [],
};

describe('findings helpers & type-specific actions', () => {
  it('returns tailored actions per finding type', () => {
    expect(getTypeSpecificActions({ ...baseFinding, type: 'required_check' }).some((a) => a.id === 'recheck')).toBe(true);
    expect(getTypeSpecificActions({ ...baseFinding, type: 'component_anomaly' }).some((a) => a.id === 'preview-config')).toBe(true);
    expect(getTypeSpecificActions({ ...baseFinding, type: 'structural_lint' }).some((a) => a.id === 'draft-refactor')).toBe(true);
    expect(getTypeSpecificActions({ ...baseFinding, type: 'operational_gap' }).some((a) => a.id === 'open-integrations')).toBe(true);
    expect(getTypeSpecificActions({ ...baseFinding, type: 'criterion_gap' }).some((a) => a.id === 'open-criterion')).toBe(true);
  });

  it('groups findings and formats labels cleanly', () => {
    const items: Finding[] = [
      { ...baseFinding, id: 'fnd-0000000000000001', repo: 'a', severity: 'high' },
      { ...baseFinding, id: 'fnd-0000000000000002', repo: 'b', severity: 'low' },
    ];
    expect(groupFindings(items, 'none')).toHaveLength(1);
    expect(groupFindings(items, 'repo')).toHaveLength(2);
    expect(groupFindings(items, 'severity').map((g) => g.label)).toEqual(['High', 'Low']);
    expect(groupFindings([{ ...baseFinding, component: 'core', directory: 'src/core', domainId: 'eng.solid', domainTitle: 'SOLID', effortTier: 'simple', valueBand: 'quick_win' }], 'component')[0].label).toBe('core');
    expect(groupFindings([{ ...baseFinding, domainId: 'eng.solid', domainTitle: 'SOLID' }], 'domain')[0].label).toBe('SOLID');
    expect(groupFindings([{ ...baseFinding, effortTier: 'rewrite' }], 'effort')[0].label).toBe('Complete rewrite');
    expect(groupFindings([{ ...baseFinding, valueBand: 'quick_win' }], 'value')[0].label).toBe('Quick win');
    expect(formatEffortTier('complicated')).toBe('Complicated fix');
    expect(formatValueBand('high')).toBe('High value');
    expect(formatFindingType('component_anomaly')).toBe('Component anomaly');
  });

  it('builds anchor ladder levels and short discipline names', () => {
    const levels = buildAnchorLevels({ low: 'L', msp: 'M', benchmark: 'B', high: 'H', aaa: 'A' });
    expect(levels).toHaveLength(5);
    expect(levels[0]).toEqual({ level: 2, label: 'L' });
    expect(levels[4]).toEqual({ level: 10, label: 'A' });
    expect(formatDisciplineShort('engineering-design')).toBe('Engineering Design');
  });
});
