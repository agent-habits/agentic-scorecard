import { describe, expect, it } from 'vitest';
import type { ComponentNodeItem } from '../src/api/components-client';
import { buildTreeFromFlat, collectParentIds, flattenVisibleTree, formatRollupShare } from '../src/lib/component-tree-ui';

const SAMPLE: ComponentNodeItem[] = [
  {
    id: 'services',
    path: 'services',
    maturity: 'production',
    children: [
      {
        id: 'billing',
        path: 'services/billing',
        parentId: 'services',
        maturity: 'production',
        children: [
          { id: 'billing-api', path: 'services/billing/api', parentId: 'billing', maturity: 'production', tags: ['api'] },
          { id: 'billing-exp', path: 'services/billing/exp', parentId: 'billing', maturity: 'experimental', tags: ['spike'] },
        ],
      },
    ],
  },
];

describe('component-tree-ui', () => {
  it('collects parent IDs and flattens respecting expand/collapse state', () => {
    expect(collectParentIds(SAMPLE)).toEqual(['services', 'billing']);
    expect(flattenVisibleTree(SAMPLE, new Set()).map((r) => r.node.id)).toEqual(['services']);
    expect(flattenVisibleTree(SAMPLE, new Set(['services'])).map((r) => [r.node.id, r.depth])).toEqual([
      ['services', 0],
      ['billing', 1],
    ]);
    expect(flattenVisibleTree(SAMPLE, new Set(['services', 'billing'])).map((r) => r.node.id)).toEqual([
      'services',
      'billing',
      'billing-api',
      'billing-exp',
    ]);
  });

  it('auto-expands matching branches when filtering by needle or maturity', () => {
    const expRows = flattenVisibleTree(SAMPLE, new Set(), { maturity: 'experimental' });
    expect(expRows.map((r) => r.node.id)).toEqual(['services', 'billing', 'billing-exp']);
    const apiRows = flattenVisibleTree(SAMPLE, new Set(), { needle: 'api' });
    expect(apiRows.map((r) => r.node.id)).toEqual(['services', 'billing', 'billing-api']);
  });

  it('formats rollup shares and rebuilds trees from flat component lists', () => {
    expect(formatRollupShare(0.6667)).toBe('67%');
    expect(formatRollupShare(0)).toBe('—');
    expect(formatRollupShare(null)).toBe('—');

    const rebuilt = buildTreeFromFlat([
      { id: 'a', path: 'a', parentId: null },
      { id: 'a-sub', path: 'a/sub', parentId: 'a' },
    ]);
    expect(rebuilt).toHaveLength(1);
    expect(rebuilt[0].children?.[0].id).toBe('a-sub');
  });
});
