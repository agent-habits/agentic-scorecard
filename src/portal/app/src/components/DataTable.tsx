import type { JSX } from 'preact';
import { useState } from 'preact/hooks';

export interface Column<T> {
  key: string;
  label: string;
  sortable?: boolean;
  render: (row: T) => JSX.Element | string | number | null;
  sortValue?: (row: T) => string | number;
}

export function DataTable<T extends Record<string, unknown>>({
  rows,
  columns,
  rowKey,
  emptyMessage = 'No matching rows.',
}: {
  rows: T[];
  columns: Column<T>[];
  rowKey: (row: T) => string;
  emptyMessage?: string;
}): JSX.Element {
  const [sortKey, setSortKey] = useState<string>('');
  const [asc, setAsc] = useState(false);

  const sorted = [...rows];
  if (sortKey) {
    const col = columns.find((c) => c.key === sortKey);
    if (col?.sortValue) {
      sorted.sort((a, b) => {
        const va = col.sortValue!(a);
        const vb = col.sortValue!(b);
        const cmp = typeof va === 'number' && typeof vb === 'number' ? va - vb : String(va).localeCompare(String(vb));
        return asc ? cmp : -cmp;
      });
    }
  }

  const toggleSort = (key: string) => {
    if (sortKey === key) setAsc(!asc);
    else { setSortKey(key); setAsc(false); }
  };

  return (
    <div class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            {columns.map((c) => (
              <th key={c.key} class={c.sortable ? 'sortable' : undefined} onClick={c.sortable ? () => toggleSort(c.key) : undefined}>
                {c.label}{sortKey === c.key ? (asc ? ' ▲' : ' ▼') : ''}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {sorted.length === 0 ? (
            <tr><td colSpan={columns.length} class="muted" style={{ textAlign: 'center', padding: '24px' }}>{emptyMessage}</td></tr>
          ) : (
            sorted.map((r) => (
              <tr key={rowKey(r)}>
                {columns.map((c) => <td key={c.key}>{c.render(r)}</td>)}
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}

export interface FacetOption {
  value: string;
  label: string;
  count: number;
}

export function FacetBar({
  options,
  active,
  onChange,
  label,
}: {
  options: FacetOption[];
  active: string;
  onChange: (value: string) => void;
  label: string;
}): JSX.Element {
  return (
    <div class="facet-bar" role="group" aria-label={label}>
      <button type="button" class={`facet-chip${active === '' ? ' active' : ''}`} onClick={() => onChange('')}>All</button>
      {options.map((opt) => (
        <button
          key={opt.value}
          type="button"
          class={`facet-chip${active === opt.value ? ' active' : ''}`}
          onClick={() => onChange(active === opt.value ? '' : opt.value)}
        >
          <span>{opt.label}</span>
          <span class="num muted">{opt.count}</span>
        </button>
      ))}
    </div>
  );
}
