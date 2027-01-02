import type { JSX } from 'preact';
import { useMemo, useState } from 'preact/hooks';
import type { ComponentNodeItem, HierarchicalRollupSummary } from '../api/components-client';
import { buildTreeFromFlat, collectParentIds, flattenVisibleTree, formatRollupShare } from '../lib/component-tree-ui';
import { formatScore } from '../lib/format';
import { ScoreMeter } from './ScoreMeter';

interface Props {
  repo: string;
  components: ComponentNodeItem[];
  anomaliesCount: number;
  rollup?: HierarchicalRollupSummary | null;
  busy?: boolean;
  onScanSubtree: (compPath: string) => void;
}

export function ComponentTreeTable({ repo, components, anomaliesCount, rollup, busy = false, onScanSubtree }: Props): JSX.Element {
  const tree = useMemo<ComponentNodeItem[]>(() => {
    if (rollup?.tree && rollup.tree.length > 0) return rollup.tree;
    return buildTreeFromFlat(components);
  }, [rollup, components]);

  const allParents = useMemo(() => collectParentIds(tree), [tree]);
  const [expanded, setExpanded] = useState<Set<string>>(() => new Set(allParents));
  const [needle, setNeedle] = useState('');
  const [maturity, setMaturity] = useState('');

  const rows = useMemo(() => flattenVisibleTree(tree, expanded, { needle, maturity }), [tree, expanded, needle, maturity]);

  const toggle = (id: string) => {
    setExpanded((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id); else next.add(id);
      return next;
    });
  };

  const w = rollup?.rollupWeights ?? { repoWide: 0.3, components: 0.7 };
  const dips = rollup?.isolatedDips ?? [];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
      {rollup && rollup.compositeScore != null && (
        <div class="panel" style={{ display: 'flex', flexWrap: 'wrap', gap: '16px', alignItems: 'center', padding: '12px 16px' }}>
          <div>
            <div class="muted" style={{ fontSize: '11px' }}>Composite ({Math.round(w.repoWide * 100)}/{Math.round(w.components * 100)})</div>
            <div class="num" style={{ fontSize: '18px', fontWeight: 600 }}>{formatScore(rollup.compositeScore)}</div>
          </div>
          <div>
            <div class="muted" style={{ fontSize: '11px' }}>Repo-Wide Governance</div>
            <div class="num" style={{ fontSize: '15px' }}>{formatScore(rollup.repoWideScore ?? null)}</div>
          </div>
          <div>
            <div class="muted" style={{ fontSize: '11px' }}>Component Tree Rollup</div>
            <div class="num" style={{ fontSize: '15px' }}>{formatScore(rollup.componentRollupScore ?? null)}</div>
          </div>
          {dips.length > 0 && (
            <span class="badge tone-advisory" title="Experimental or allowScoreDip components are isolated from parent rollups">
              {dips.length} isolated dip{dips.length === 1 ? '' : 's'}
            </span>
          )}
        </div>
      )}

      <div class="panel">
        <div class="panel-hdr" style={{ flexWrap: 'wrap', gap: '8px' }}>
          <h2 class="panel-title">Component Tree ({components.length})</h2>
          <div style={{ display: 'flex', gap: '8px', alignItems: 'center', flexWrap: 'wrap' }}>
            <input
              type="search"
              class="input"
              aria-label="Filter components"
              placeholder="Filter id, path, tag..."
              value={needle}
              onInput={(e) => setNeedle((e.target as HTMLInputElement).value)}
              style={{ maxWidth: '180px', padding: '4px 8px', fontSize: '12px' }}
            />
            <select
              class="select"
              aria-label="Filter by maturity"
              value={maturity}
              onChange={(e) => setMaturity((e.target as HTMLSelectElement).value)}
              style={{ padding: '4px 8px', fontSize: '12px' }}
            >
              <option value="">All maturities</option>
              <option value="production">production</option>
              <option value="beta">beta</option>
              <option value="experimental">experimental</option>
              <option value="deprecated">deprecated</option>
              <option value="unclassified">unclassified</option>
            </select>
            {allParents.length > 0 && (
              <>
                <button type="button" class="btn sm ghost" onClick={() => setExpanded(new Set(allParents))}>Expand all</button>
                <button type="button" class="btn sm ghost" onClick={() => setExpanded(new Set())}>Collapse all</button>
              </>
            )}
            <span class="muted" style={{ fontSize: '12px' }}>{anomaliesCount} anomal{anomaliesCount === 1 ? 'y' : 'ies'}</span>
          </div>
        </div>

        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Component</th>
                <th>Maturity</th>
                <th>Weight / Share</th>
                <th>Score</th>
                <th>Code / Tests</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {rows.length === 0 ? (
                <tr><td colSpan={6} class="muted">No matching components.</td></tr>
              ) : rows.map(({ node, depth, hasChildren, expanded: isOpen }) => {
                const eff = node.effectiveScore ?? node.score ?? null;
                const href = `/repos/${encodeURIComponent(repo)}/components/${encodeURIComponent(node.id)}`;
                const isDip = node.status === 'DIP_TOLERATED' || node.rollupMode === 'isolated';
                return (
                  <tr key={node.id}>
                    <td>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '6px', paddingLeft: `${depth * 18}px` }}>
                        {hasChildren ? (
                          <button
                            type="button"
                            class="btn sm ghost"
                            aria-expanded={isOpen}
                            aria-label={`${isOpen ? 'Collapse' : 'Expand'} ${node.id}`}
                            onClick={() => toggle(node.id)}
                            style={{ padding: '0 4px', minWidth: '20px', fontSize: '11px' }}
                          >
                            {isOpen ? '▾' : '▸'}
                          </button>
                        ) : (
                          <span style={{ display: 'inline-block', width: '20px' }} />
                        )}
                        <div>
                          <a class="u-link mono" href={href} style={{ fontWeight: depth === 0 ? 600 : 400 }}>{node.id}</a>
                          <div class="muted mono" style={{ fontSize: '11px' }}>{node.path}</div>
                        </div>
                      </div>
                    </td>
                    <td>
                      <span class={`badge ${isDip ? 'tone-advisory' : 'tone-neutral'}`}>{node.maturity ?? 'unclassified'}</span>
                      {node.rollupMode === 'isolated' && <div class="muted" style={{ fontSize: '10px' }}>isolated</div>}
                    </td>
                    <td class="num" style={{ fontSize: '12px' }}>
                      {(node.weight ?? 1).toFixed(1)}× <span class="muted">({formatRollupShare(node.rollupContribution)})</span>
                    </td>
                    <td>
                      <div title={`Own: ${formatScore(node.ownScore ?? null)} · Children rollup: ${formatScore(node.childrenRollupScore ?? null)}`}>
                        <ScoreMeter score={eff} threshold={6.5} size="sm" />
                      </div>
                    </td>
                    <td class="num muted" style={{ fontSize: '12px' }}>
                      {node.codeFileCount ?? 0} / {node.matchingTestsCount ?? 0}
                    </td>
                    <td>
                      <div class="row-actions">
                        <a class="btn sm ghost" href={href}>Inspect</a>
                        <button type="button" class="btn sm ghost" disabled={busy} onClick={() => onScanSubtree(node.path || node.id)}>Scan subtree</button>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
