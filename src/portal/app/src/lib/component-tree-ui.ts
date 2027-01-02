import type { ComponentNodeItem } from '../api/components-client';

export interface FlatTreeRow {
  node: ComponentNodeItem;
  depth: number;
  hasChildren: boolean;
  expanded: boolean;
}

export function collectParentIds(tree: ComponentNodeItem[]): string[] {
  const out: string[] = [];
  const walk = (nodes: ComponentNodeItem[]) => {
    for (const n of nodes) {
      if (Array.isArray(n.children) && n.children.length > 0) {
        out.push(n.id);
        walk(n.children);
      }
    }
  };
  walk(tree);
  return out;
}

export function flattenVisibleTree(
  tree: ComponentNodeItem[],
  expandedIds: Set<string>,
  opts?: { needle?: string; maturity?: string },
): FlatTreeRow[] {
  const needle = (opts?.needle ?? '').trim().toLowerCase();
  const matFilter = (opts?.maturity ?? '').trim().toLowerCase();
  const filtering = Boolean(needle || matFilter);

  const matches = (n: ComponentNodeItem): boolean => {
    const okNeedle = !needle || `${n.id} ${n.path} ${(n.tags ?? []).join(' ')}`.toLowerCase().includes(needle);
    const okMat = !matFilter || (n.maturity ?? '').toLowerCase() === matFilter;
    return okNeedle && okMat;
  };

  const hasMatchingDesc = (n: ComponentNodeItem): boolean => {
    if (matches(n)) return true;
    return (n.children ?? []).some(hasMatchingDesc);
  };

  const rows: FlatTreeRow[] = [];
  const walk = (nodes: ComponentNodeItem[], depth: number) => {
    for (const node of nodes) {
      if (filtering && !hasMatchingDesc(node)) continue;
      const kids = node.children ?? [];
      const hasChildren = kids.length > 0;
      const expanded = filtering ? true : expandedIds.has(node.id);
      rows.push({ node, depth, hasChildren, expanded });
      if (hasChildren && expanded) walk(kids, depth + 1);
    }
  };
  walk(tree, 0);
  return rows;
}

export function formatRollupShare(contribution?: number | null): string {
  if (contribution == null || !Number.isFinite(contribution) || contribution <= 0) return '—';
  return `${Math.round(contribution * 100)}%`;
}

export function buildTreeFromFlat(components: ComponentNodeItem[]): ComponentNodeItem[] {
  const map = new Map<string, ComponentNodeItem>();
  for (const c of components) map.set(c.id, { ...c, children: [] });
  const roots: ComponentNodeItem[] = [];
  for (const node of map.values()) {
    const pid = node.parentId;
    if (pid && map.has(pid)) {
      map.get(pid)!.children!.push(node);
    } else {
      roots.push(node);
    }
  }
  return roots;
}
