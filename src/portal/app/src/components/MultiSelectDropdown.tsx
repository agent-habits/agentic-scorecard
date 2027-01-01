import type { JSX } from 'preact';
import { useEffect, useMemo, useRef, useState } from 'preact/hooks';

export interface MultiSelectOption {
  value: string;
  label: string;
  count?: number;
}

export function MultiSelectDropdown({
  id,
  label,
  options,
  selected,
  onChange,
  placeholder,
  disabled = false,
  removable = false,
  onRemove,
}: {
  id: string;
  label: string;
  options: MultiSelectOption[];
  selected: string[];
  onChange: (next: string[]) => void;
  placeholder?: string;
  disabled?: boolean;
  removable?: boolean;
  onRemove?: () => void;
}): JSX.Element {
  const [open, setOpen] = useState(false);
  const [search, setSearch] = useState('');
  const rootRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    const onDocDown = (ev: MouseEvent) => {
      if (rootRef.current && !rootRef.current.contains(ev.target as Node)) setOpen(false);
    };
    const onKey = (ev: KeyboardEvent) => {
      if (ev.key === 'Escape') setOpen(false);
    };
    document.addEventListener('mousedown', onDocDown);
    document.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('mousedown', onDocDown);
      document.removeEventListener('keydown', onKey);
    };
  }, [open]);

  const labelByValue = useMemo(() => {
    const m = new Map<string, string>();
    for (const o of options) m.set(o.value, o.label);
    return m;
  }, [options]);

  const filtered = useMemo(() => {
    const needle = search.trim().toLowerCase();
    if (!needle) return options;
    return options.filter((o) => o.label.toLowerCase().includes(needle) || o.value.toLowerCase().includes(needle));
  }, [options, search]);

  const selectedSet = useMemo(() => new Set(selected), [selected]);
  const hasSelection = selected.length > 0;

  let summaryText = placeholder || label;
  if (selected.length === 1) summaryText = `${label}: ${labelByValue.get(selected[0]) || selected[0]}`;
  else if (selected.length > 1) summaryText = `${label} (${selected.length})`;

  const toggleVal = (val: string) => {
    if (selectedSet.has(val)) onChange(selected.filter((x) => x !== val));
    else onChange([...selected, val]);
  };

  const selectAllVisible = () => {
    const next = new Set(selected);
    for (const o of filtered) next.add(o.value);
    onChange(Array.from(next));
  };

  const clearAll = () => {
    onChange([]);
    setSearch('');
  };

  return (
    <div ref={rootRef} style={{ position: 'relative', display: 'inline-flex', alignItems: 'center', maxWidth: '100%' }}>
      <button
        id={id}
        type="button"
        disabled={disabled}
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-label={summaryText}
        class="input"
        onClick={() => setOpen((v) => !v)}
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: '6px',
          cursor: disabled ? 'not-allowed' : 'pointer',
          whiteSpace: 'nowrap',
          maxWidth: '240px',
          overflow: 'hidden',
          borderColor: hasSelection ? 'var(--seal)' : 'var(--rule)',
          background: hasSelection ? 'var(--seal-wash)' : 'var(--surface-2)',
          color: 'var(--ink)',
          paddingRight: removable ? '6px' : '10px',
        }}
      >
        <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', fontSize: '12.5px', fontWeight: hasSelection ? 500 : 400 }}>
          {summaryText}
        </span>
        <span aria-hidden="true" style={{ fontSize: '10px', color: 'var(--ink-3)', flexShrink: 0 }}>▾</span>
      </button>
      {removable && onRemove && !hasSelection && (
        <button
          type="button"
          class="btn sm ghost"
          aria-label={`Hide ${label} filter`}
          onClick={onRemove}
          style={{ marginLeft: '2px', padding: '2px 5px', fontSize: '11px' }}
        >
          ×
        </button>
      )}

      {open && (
        <div
          role="dialog"
          aria-label={`${label} options`}
          style={{
            position: 'absolute',
            top: 'calc(100% + 4px)',
            left: 0,
            zIndex: 40,
            minWidth: '248px',
            maxWidth: '330px',
            background: 'var(--surface)',
            border: '1px solid var(--rule-strong)',
            borderRadius: 'var(--r-md)',
            boxShadow: 'var(--shadow-overlay)',
            padding: '8px',
            display: 'flex',
            flexDirection: 'column',
            gap: '6px',
          }}
        >
          {options.length > 6 && (
            <input
              type="search"
              class="input"
              aria-label={`Search ${label}`}
              placeholder={`Search ${label.toLowerCase()}...`}
              value={search}
              onInput={(e) => setSearch((e.target as HTMLInputElement).value)}
              style={{ width: '100%', padding: '4px 8px', fontSize: '12px' }}
            />
          )}
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '6px', borderBottom: '1px solid var(--rule)', paddingBottom: '6px' }}>
            <div style={{ display: 'flex', gap: '4px' }}>
              <button type="button" class="btn sm ghost" onClick={selectAllVisible} disabled={filtered.length === 0}>
                Select all
              </button>
              <button type="button" class="btn sm ghost" onClick={clearAll} disabled={!hasSelection && !search}>
                Clear
              </button>
            </div>
            <span class="num muted" style={{ fontSize: '11px' }}>{selected.length} selected</span>
          </div>
          <div role="listbox" aria-multiselectable="true" aria-label={label} style={{ maxHeight: '224px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '2px' }}>
            {filtered.length === 0 ? (
              <div class="muted" style={{ fontSize: '12px', padding: '8px 4px', textAlign: 'center' }}>No options match</div>
            ) : filtered.map((opt) => {
              const checked = selectedSet.has(opt.value);
              return (
                <label
                  key={opt.value}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px',
                    padding: '4px 6px',
                    borderRadius: 'var(--r-sm)',
                    cursor: 'pointer',
                    fontSize: '12.5px',
                    background: checked ? 'var(--seal-wash)' : 'transparent',
                    color: 'var(--ink)',
                  }}
                >
                  <input type="checkbox" checked={checked} onChange={() => toggleVal(opt.value)} style={{ flexShrink: 0 }} />
                  <span style={{ flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={opt.label}>
                    {opt.label}
                  </span>
                  {opt.count !== undefined && (
                    <span class="num muted" style={{ fontSize: '11.5px', flexShrink: 0 }}>{opt.count}</span>
                  )}
                </label>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
