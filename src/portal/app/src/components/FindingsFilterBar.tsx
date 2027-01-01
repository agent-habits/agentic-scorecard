import type { JSX } from 'preact';
import { useEffect, useRef, useState } from 'preact/hooks';
import { Select, Toggle } from './Controls';
import { MultiSelectDropdown, type MultiSelectOption } from './MultiSelectDropdown';
import { pushToast } from './Overlays';
import { formatEffortTier, formatValueBand, STATUS_FILTER_OPTIONS, type GroupByKey } from '../lib/findings-helpers';
import { buildFqlFromFilters, FQL_CHEATSHEET, FQL_EXAMPLES } from '../lib/findings-jql';

export interface FindingsFilterState {
  repo: string[];
  component: string[];
  directory: string[];
  file: string[];
  discipline: string[];
  domain: string[];
  criterion: string[];
  severity: string[];
  effortTier: string[];
  valueBand: string[];
  deltaPreset: string;
  ftype: string[];
  status: string[];
  label: string[];
  actionGroup: string[];
  actionSub: string[];
  q: string;
  fql: string;
  filterMode: 'basic' | 'fql';
  sort: string;
  groupBy: GroupByKey;
  hideTrivial: boolean;
  aggregate: boolean;
  aggregateMode: 'by_rule' | 'by_action' | 'by_action_area';
  includeResolved: boolean;
}

type ExtraFilterKey = 'actionSub' | 'discipline' | 'domain' | 'criterion' | 'component' | 'directory' | 'file' | 'label' | 'type' | 'status' | 'delta';

function toMultiOpts(bucket: unknown, labels?: Record<string, string>): MultiSelectOption[] {
  if (!bucket || typeof bucket !== 'object') return [];
  return Object.entries(bucket as Record<string, number>)
    .sort((a, b) => Number(b[1]) - Number(a[1]) || a[0].localeCompare(b[0]))
    .map(([value, count]) => ({ value, label: labels?.[value] || value, count: Number(count || 0) }));
}

function toOrderedMultiOpts(bucket: unknown, order: string[], labelFn: (v: string) => string): MultiSelectOption[] {
  const rec = (bucket && typeof bucket === 'object') ? (bucket as Record<string, number>) : {};
  return order.filter((k) => (rec[k] ?? 0) > 0).map((k) => ({ value: k, label: labelFn(k), count: Number(rec[k] ?? 0) }));
}

const STATUS_OPTS: MultiSelectOption[] = STATUS_FILTER_OPTIONS.filter((o) => o.value).map((o) => ({ value: o.value, label: o.label }));

export function FindingsFilterBar({
  repoScope,
  state,
  facets,
  queryError,
  onChange,
  onReset,
}: {
  repoScope?: string;
  state: FindingsFilterState;
  facets: Record<string, unknown>;
  queryError?: string | null;
  onChange: (patch: Partial<FindingsFilterState>) => void;
  onReset: () => void;
}): JSX.Element {
  const [moreOpen, setMoreOpen] = useState(false);
  const [pinned, setPinned] = useState<ExtraFilterKey[]>([]);
  const [fqlDraft, setFqlDraft] = useState(state.fql);
  const [showSyntax, setShowSyntax] = useState(false);
  const moreRef = useRef<HTMLDivElement>(null);

  useEffect(() => { setFqlDraft(state.fql); }, [state.fql]);
  useEffect(() => {
    if (!moreOpen) return;
    const onDown = (ev: MouseEvent) => { if (moreRef.current && !moreRef.current.contains(ev.target as Node)) setMoreOpen(false); };
    const onKey = (ev: KeyboardEvent) => { if (ev.key === 'Escape') setMoreOpen(false); };
    document.addEventListener('mousedown', onDown);
    document.addEventListener('keydown', onKey);
    return () => { document.removeEventListener('mousedown', onDown); document.removeEventListener('keydown', onKey); };
  }, [moreOpen]);

  const singleRepoActive = Boolean(repoScope) || state.repo.length === 1;
  const discLabels = (facets.disciplineLabels as Record<string, string> | undefined) ?? {};
  const domLabels = (facets.domainLabels as Record<string, string> | undefined) ?? {};
  const agLabels = (facets.actionGroupLabels as Record<string, string> | undefined) ?? {};
  const asLabels = (facets.actionSubLabels as Record<string, string> | undefined) ?? {};
  const statusCounts = (facets.status as Record<string, number> | undefined) ?? {};

  const statusOpts = STATUS_OPTS.map((o) => ({ ...o, count: Number(statusCounts[o.value] ?? 0) }));
  const isPinned = (k: ExtraFilterKey) => pinned.includes(k);
  const pin = (k: ExtraFilterKey) => { setPinned((prev) => (prev.includes(k) ? prev : [...prev, k])); setMoreOpen(false); };
  const unpin = (k: ExtraFilterKey) => setPinned((prev) => prev.filter((x) => x !== k));

  const showActionSub = state.actionGroup.length > 0 || state.actionSub.length > 0 || isPinned('actionSub');
  const extraVisible: Record<ExtraFilterKey, boolean> = {
    actionSub: showActionSub,
    discipline: state.discipline.length > 0 || isPinned('discipline'),
    domain: state.domain.length > 0 || isPinned('domain'),
    criterion: state.criterion.length > 0 || isPinned('criterion'),
    component: singleRepoActive && (state.component.length > 0 || isPinned('component')),
    directory: singleRepoActive && (state.directory.length > 0 || isPinned('directory')),
    file: singleRepoActive && (state.file.length > 0 || isPinned('file')),
    label: state.label.length > 0 || isPinned('label'),
    type: state.ftype.length > 0 || isPinned('type'),
    status: state.status.length > 0 || isPinned('status'),
    delta: Boolean(state.deltaPreset) || isPinned('delta'),
  };

  const moreMenuItems: Array<{ key: ExtraFilterKey; label: string; available: boolean }> = [
    { key: 'discipline', label: 'Discipline', available: true },
    { key: 'domain', label: 'Domain', available: true },
    { key: 'criterion', label: 'Criterion', available: true },
    { key: 'actionSub', label: 'Specific fix action', available: true },
    { key: 'component', label: 'Component', available: singleRepoActive },
    { key: 'directory', label: 'Directory', available: singleRepoActive },
    { key: 'file', label: 'File', available: singleRepoActive },
    { key: 'label', label: 'Label', available: true },
    { key: 'type', label: 'Type', available: true },
    { key: 'status', label: 'Status', available: true },
    { key: 'delta', label: 'Min Δ / gain', available: true },
  ];
  const hiddenMenuItems = moreMenuItems.filter((it) => it.available && !extraVisible[it.key]);
  const activeExtraCount = Object.entries(extraVisible).filter(([k, vis]) => k !== 'actionSub' && vis).length;

  const hasAnyFilter = Boolean(
    (!repoScope && state.repo.length) || state.component.length || state.directory.length || state.file.length ||
    state.discipline.length || state.domain.length || state.criterion.length || state.severity.length ||
    state.effortTier.length || state.valueBand.length || state.deltaPreset || state.ftype.length ||
    state.status.length || state.label.length || state.actionGroup.length || state.actionSub.length ||
    state.q.trim() || state.fql.trim() || !state.hideTrivial || state.includeResolved,
  );

  const switchMode = (next: 'basic' | 'fql') => {
    if (next === 'fql' && !state.fql.trim()) {
      const built = buildFqlFromFilters(state, repoScope);
      setFqlDraft(built);
      onChange({ filterMode: 'fql', fql: built });
    } else {
      onChange({ filterMode: next });
    }
  };

  const copyShareUrl = () => {
    if (typeof window === 'undefined') return;
    navigator.clipboard?.writeText(window.location.href).then(
      () => pushToast('Copied shareable view link.'),
      () => pushToast('Could not copy link — copy it from the address bar.'),
    );
  };

  const applyFql = (raw?: string) => {
    const q = (raw !== undefined ? raw : fqlDraft).trim();
    setFqlDraft(q);
    onChange({ filterMode: 'fql', fql: q });
  };

  return (
    <div class="panel" style={{ padding: '12px 14px', display: 'flex', flexDirection: 'column', gap: '10px' }}>
      <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '10px', paddingBottom: '8px', borderBottom: '1px solid var(--rule)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
          <Toggle id="ff-aggregate" label="Aggregate findings" checked={state.aggregate} onChange={(v) => onChange({ aggregate: v })} />
          {state.aggregate && (
            <div style={{ display: 'inline-flex', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', overflow: 'hidden' }}>
              {([['by_rule', 'Same finding'], ['by_action', 'Specific fix action'], ['by_action_area', 'Fix area']] as const).map(([m, txt]) => (
                <button key={m} type="button" class={`btn sm ${state.aggregateMode === m ? 'primary' : 'ghost'}`} style={{ border: 'none', borderRadius: 0, padding: '3px 9px' }} onClick={() => onChange({ aggregateMode: m })}>
                  {txt}
                </button>
              ))}
            </div>
          )}
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
          <div style={{ display: 'inline-flex', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', overflow: 'hidden' }} role="group" aria-label="Filter mode">
            <button type="button" class={`btn sm ${state.filterMode === 'basic' ? 'primary' : 'ghost'}`} style={{ border: 'none', borderRadius: 0, padding: '3px 9px' }} onClick={() => switchMode('basic')}>Basic</button>
            <button type="button" class={`btn sm ${state.filterMode === 'fql' ? 'primary' : 'ghost'}`} style={{ border: 'none', borderRadius: 0, padding: '3px 9px' }} onClick={() => switchMode('fql')}>Query (FQL)</button>
          </div>
          <button type="button" class="btn sm ghost" onClick={copyShareUrl} title="Copy URL with active filters or query">Copy link</button>
          <Toggle id="ff-include-resolved" label="Show resolved" checked={state.includeResolved} onChange={(v) => onChange({ includeResolved: v })} />
          <Toggle id="ff-hide-trivial" label="Hide trivial" checked={state.hideTrivial} onChange={(v) => onChange({ hideTrivial: v })} />
        </div>
      </div>

      {state.filterMode === 'basic' ? (
        <>
          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '8px' }}>
            {!repoScope ? (
              <MultiSelectDropdown id="ff-repo" label="Repository" options={toMultiOpts(facets.repo)} selected={state.repo} onChange={(v) => onChange({ repo: v, component: [], directory: [], file: [] })} />
            ) : (
              <span class="badge tone-neutral mono" style={{ fontSize: '12px' }}>Repo: {repoScope}</span>
            )}
            <MultiSelectDropdown id="ff-severity" label="Severity" options={toOrderedMultiOpts(facets.severity, ['critical', 'high', 'medium', 'low'], (k) => k.charAt(0).toUpperCase() + k.slice(1))} selected={state.severity} onChange={(v) => onChange({ severity: v })} />
            <MultiSelectDropdown id="ff-value" label="Value add" options={toOrderedMultiOpts(facets.valueBand, ['quick_win', 'high', 'medium', 'low'], (k) => formatValueBand(k))} selected={state.valueBand} onChange={(v) => onChange({ valueBand: v })} />
            <MultiSelectDropdown id="ff-effort" label="Effort" options={toOrderedMultiOpts(facets.effortTier, ['simple', 'moderate', 'complicated', 'rewrite'], (k) => formatEffortTier(k))} selected={state.effortTier} onChange={(v) => onChange({ effortTier: v })} />
            <MultiSelectDropdown id="ff-action-group" label="Fix area" options={toMultiOpts(facets.actionGroup, agLabels)} selected={state.actionGroup} onChange={(v) => onChange({ actionGroup: v, actionSub: [] })} />
            {showActionSub && <MultiSelectDropdown id="ff-action-sub" label="Fix action" options={toMultiOpts(facets.actionSub, asLabels)} selected={state.actionSub} onChange={(v) => onChange({ actionSub: v })} removable={state.actionGroup.length === 0} onRemove={() => unpin('actionSub')} />}
            {extraVisible.discipline && <MultiSelectDropdown id="ff-discipline" label="Discipline" options={toMultiOpts(facets.discipline, discLabels)} selected={state.discipline} onChange={(v) => onChange({ discipline: v, domain: [], criterion: [] })} removable onRemove={() => unpin('discipline')} />}
            {extraVisible.domain && <MultiSelectDropdown id="ff-domain" label="Domain" options={toMultiOpts(facets.domain, domLabels)} selected={state.domain} onChange={(v) => onChange({ domain: v, criterion: [] })} removable onRemove={() => unpin('domain')} />}
            {extraVisible.criterion && <MultiSelectDropdown id="ff-criterion" label="Criterion" options={toMultiOpts(facets.criterion)} selected={state.criterion} onChange={(v) => onChange({ criterion: v })} removable onRemove={() => unpin('criterion')} />}
            {extraVisible.component && <MultiSelectDropdown id="ff-component" label="Component" options={toMultiOpts(facets.component)} selected={state.component} onChange={(v) => onChange({ component: v, directory: [], file: [] })} removable onRemove={() => unpin('component')} />}
            {extraVisible.directory && <MultiSelectDropdown id="ff-directory" label="Directory" options={toMultiOpts(facets.directory)} selected={state.directory} onChange={(v) => onChange({ directory: v, file: [] })} removable onRemove={() => unpin('directory')} />}
            {extraVisible.file && <MultiSelectDropdown id="ff-file" label="File" options={toMultiOpts(facets.file)} selected={state.file} onChange={(v) => onChange({ file: v })} removable onRemove={() => unpin('file')} />}
            {extraVisible.label && <MultiSelectDropdown id="ff-label" label="Label" options={toMultiOpts(facets.label)} selected={state.label} onChange={(v) => onChange({ label: v })} removable onRemove={() => unpin('label')} />}
            {extraVisible.type && <MultiSelectDropdown id="ff-type" label="Type" options={toMultiOpts(facets.type)} selected={state.ftype} onChange={(v) => onChange({ ftype: v })} removable onRemove={() => unpin('type')} />}
            {extraVisible.status && <MultiSelectDropdown id="ff-status" label="Status" options={statusOpts} selected={state.status} onChange={(v) => onChange({ status: v })} removable onRemove={() => unpin('status')} />}
            {extraVisible.delta && (
              <div style={{ display: 'inline-flex', alignItems: 'center', gap: '2px' }}>
                <Select id="ff-delta" ariaLabel="Minimum delta or gain" value={state.deltaPreset} onChange={(v) => onChange({ deltaPreset: v })} options={[{ value: '', label: 'Any Δ / gain' }, { value: 'delta:1.0', label: 'Score Δ ≥ +1.0' }, { value: 'delta:1.5', label: 'Score Δ ≥ +1.5' }, { value: 'gain:0.2', label: 'Est. gain ≥ +0.20' }, { value: 'gain:0.5', label: 'Est. gain ≥ +0.50' }]} />
                {!state.deltaPreset && <button type="button" class="btn sm ghost" aria-label="Hide Min delta filter" onClick={() => unpin('delta')}>×</button>}
              </div>
            )}

            <div ref={moreRef} style={{ position: 'relative' }}>
              <button type="button" class="btn sm ghost" aria-haspopup="menu" aria-expanded={moreOpen} onClick={() => setMoreOpen((v) => !v)} disabled={hiddenMenuItems.length === 0}>
                + More filters{activeExtraCount > 0 ? ` (${activeExtraCount})` : ''}
              </button>
              {moreOpen && hiddenMenuItems.length > 0 && (
                <div role="menu" style={{ position: 'absolute', top: 'calc(100% + 4px)', left: 0, zIndex: 40, minWidth: '200px', background: 'var(--surface)', border: '1px solid var(--rule-strong)', borderRadius: 'var(--r-md)', boxShadow: 'var(--shadow-overlay)', padding: '6px', display: 'flex', flexDirection: 'column', gap: '2px' }}>
                  {hiddenMenuItems.map((it) => (
                    <button key={it.key} type="button" role="menuitem" class="btn sm ghost" style={{ justifyContent: 'flex-start', border: 'none', fontSize: '12.5px', padding: '5px 8px' }} onClick={() => pin(it.key)}>
                      {it.label}
                    </button>
                  ))}
                  {!singleRepoActive && <div class="muted" style={{ fontSize: '11px', padding: '4px 8px', borderTop: '1px solid var(--rule)', marginTop: '4px' }}>Select 1 repo to filter by Component, Directory, or File.</div>}
                </div>
              )}
            </div>
          </div>

          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
            <input class="input" style={{ minWidth: '200px', flex: 1 }} type="search" value={state.q} aria-label="Search findings" placeholder="Search title, rule, component, file, label..." onInput={(e) => onChange({ q: (e.target as HTMLInputElement).value })} />
            <Select id="findings-sort" ariaLabel="Sort findings" value={state.sort} onChange={(v) => onChange({ sort: v })} options={[{ value: 'roi', label: 'Sort: Best ROI' }, { value: 'priority', label: 'Sort: Priority' }, { value: 'severity', label: 'Sort: Severity' }, { value: 'gain', label: 'Sort: Gain' }, { value: 'count', label: 'Sort: Most findings' }, { value: 'delta', label: 'Sort: Score delta' }, { value: 'effort', label: 'Sort: Effort' }, { value: 'label', label: 'Sort: Label' }]} />
            {!state.aggregate && (
              <Select id="findings-group" ariaLabel="Group findings" value={state.groupBy} onChange={(v) => onChange({ groupBy: v as GroupByKey })} options={[{ value: 'none', label: 'Group: None' }, { value: 'repo', label: 'Group: Repo' }, { value: 'component', label: 'Group: Component' }, { value: 'directory', label: 'Group: Directory' }, { value: 'discipline', label: 'Group: Discipline' }, { value: 'domain', label: 'Group: Domain' }, { value: 'severity', label: 'Group: Severity' }, { value: 'effort', label: 'Group: Effort' }, { value: 'value', label: 'Group: Value add' }]} />
            )}
            {hasAnyFilter && <button type="button" class="btn sm ghost" onClick={() => { setPinned([]); onReset(); }}>Clear all</button>}
          </div>
        </>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <form onSubmit={(e) => { e.preventDefault(); applyFql(); }} style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
            <input
              id="ff-fql-input"
              class="input mono"
              style={{ flex: 1, minWidth: '260px', fontSize: '12.5px' }}
              type="text"
              value={fqlDraft}
              aria-label="Findings query (FQL)"
              placeholder='severity IN (critical, high) AND (effort = simple OR value = quick_win)'
              onInput={(e) => setFqlDraft((e.target as HTMLInputElement).value)}
            />
            <button type="submit" class="btn sm primary">Apply query</button>
            <button type="button" class="btn sm ghost" onClick={() => { const built = buildFqlFromFilters(state, repoScope); applyFql(built); }}>Build from filters</button>
            <button type="button" class="btn sm ghost" onClick={() => applyFql('')}>Clear</button>
            <button type="button" class="btn sm ghost" onClick={() => setShowSyntax((v) => !v)} aria-expanded={showSyntax}>? Syntax</button>
          </form>
          {queryError && (
            <div role="alert" style={{ padding: '7px 10px', borderRadius: 'var(--r-sm)', background: 'var(--block-wash)', border: '1px solid var(--block)', color: 'var(--block)', fontSize: '12.5px' }}>
              Query error: {queryError}
            </div>
          )}
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', alignItems: 'center' }}>
            <span class="muted" style={{ fontSize: '11.5px' }}>Examples:</span>
            {FQL_EXAMPLES.map((ex) => (
              <button key={ex.label} type="button" class="btn sm ghost" onClick={() => applyFql(ex.query)} title={ex.query}>{ex.label}</button>
            ))}
            <div style={{ marginLeft: 'auto', display: 'flex', gap: '6px' }}>
              <Select id="findings-sort" ariaLabel="Sort findings" value={state.sort} onChange={(v) => onChange({ sort: v })} options={[{ value: 'roi', label: 'Sort: Best ROI' }, { value: 'priority', label: 'Sort: Priority' }, { value: 'severity', label: 'Sort: Severity' }, { value: 'gain', label: 'Sort: Gain' }, { value: 'count', label: 'Sort: Most findings' }, { value: 'delta', label: 'Sort: Score delta' }, { value: 'effort', label: 'Sort: Effort' }, { value: 'label', label: 'Sort: Label' }]} />
              {hasAnyFilter && <button type="button" class="btn sm ghost" onClick={() => { setFqlDraft(''); setPinned([]); onReset(); }}>Clear all</button>}
            </div>
          </div>
          {showSyntax && (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '6px 14px', padding: '8px 10px', background: 'var(--surface-2)', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', fontSize: '11.5px' }}>
              {FQL_CHEATSHEET.map((row) => (
                <div key={row.syntax}><code style={{ color: 'var(--ink)' }}>{row.syntax}</code> <span class="muted">— {row.note}</span></div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
