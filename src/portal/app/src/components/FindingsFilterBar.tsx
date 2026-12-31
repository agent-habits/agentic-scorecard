import type { JSX } from 'preact';
import { Select, Toggle } from './Controls';
import { FacetBar, type FacetOption } from './DataTable';
import { formatEffortTier, formatValueBand, STATUS_FILTER_OPTIONS, type GroupByKey } from '../lib/findings-helpers';

export interface FindingsFilterState {
  repo: string;
  component: string;
  directory: string;
  file: string;
  discipline: string;
  domain: string;
  criterion: string;
  severity: string;
  effortTier: string;
  valueBand: string;
  deltaPreset: string;
  ftype: string;
  status: string;
  label: string;
  actionGroup: string;
  actionSub: string;
  q: string;
  sort: string;
  groupBy: GroupByKey;
  hideTrivial: boolean;
  aggregate: boolean;
  aggregateMode: 'by_rule' | 'by_action' | 'by_action_area';
  includeResolved: boolean;
}

function toSelectOpts(bucket: unknown, allLabel: string, labels?: Record<string, string>): Array<{ value: string; label: string }> {
  const out = [{ value: '', label: allLabel }];
  if (!bucket || typeof bucket !== 'object') return out;
  for (const [value, count] of Object.entries(bucket as Record<string, number>).sort((a, b) => Number(b[1]) - Number(a[1]) || a[0].localeCompare(b[0]))) {
    out.push({ value, label: `${labels?.[value] || value} (${Number(count || 0)})` });
  }
  return out;
}

function toOrderedChipOpts(bucket: unknown, order: string[], labelFn: (v: string) => string): FacetOption[] {
  const rec = (bucket && typeof bucket === 'object') ? (bucket as Record<string, number>) : {};
  return order.filter((k) => (rec[k] ?? 0) > 0 || k === 'critical').map((k) => ({ value: k, label: labelFn(k), count: Number(rec[k] ?? 0) }));
}

export function FindingsFilterBar({
  repoScope,
  state,
  facets,
  onChange,
  onReset,
}: {
  repoScope?: string;
  state: FindingsFilterState;
  facets: Record<string, unknown>;
  onChange: (patch: Partial<FindingsFilterState>) => void;
  onReset: () => void;
}): JSX.Element {
  const activeRepo = repoScope || state.repo;
  const discLabels = (facets.disciplineLabels as Record<string, string> | undefined) ?? {};
  const domLabels = (facets.domainLabels as Record<string, string> | undefined) ?? {};
  const agLabels = (facets.actionGroupLabels as Record<string, string> | undefined) ?? {};
  const asLabels = (facets.actionSubLabels as Record<string, string> | undefined) ?? {};

  const hasAnyFilter = Boolean(
    (!repoScope && state.repo) || state.component || state.directory || state.file ||
    state.discipline || state.domain || state.criterion || state.severity ||
    state.effortTier || state.valueBand || state.deltaPreset || state.ftype ||
    state.status || state.label || state.actionGroup || state.actionSub || state.q.trim() || !state.hideTrivial || state.includeResolved,
  );

  return (
    <div class="panel" style={{ padding: '12px 14px', display: 'flex', flexDirection: 'column', gap: '10px' }}>
      <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '10px', paddingBottom: '8px', borderBottom: '1px solid var(--border)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
          <Toggle id="ff-aggregate" label="Aggregate findings" checked={state.aggregate} onChange={(v) => onChange({ aggregate: v })} />
          {state.aggregate && (
            <div style={{ display: 'inline-flex', border: '1px solid var(--border)', borderRadius: '5px', overflow: 'hidden' }}>
              <button
                type="button"
                class={`btn sm ${state.aggregateMode === 'by_rule' ? 'primary' : 'ghost'}`}
                style={{ border: 'none', borderRadius: 0, padding: '2px 9px', fontSize: '11.5px' }}
                onClick={() => onChange({ aggregateMode: 'by_rule' })}
              >
                Same finding
              </button>
              <button
                type="button"
                class={`btn sm ${state.aggregateMode === 'by_action' ? 'primary' : 'ghost'}`}
                style={{ border: 'none', borderRadius: 0, padding: '2px 9px', fontSize: '11.5px' }}
                onClick={() => onChange({ aggregateMode: 'by_action' })}
              >
                Specific fix action
              </button>
              <button
                type="button"
                class={`btn sm ${state.aggregateMode === 'by_action_area' ? 'primary' : 'ghost'}`}
                style={{ border: 'none', borderRadius: 0, padding: '2px 9px', fontSize: '11.5px' }}
                onClick={() => onChange({ aggregateMode: 'by_action_area' })}
              >
                Fix area
              </button>
            </div>
          )}
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flexWrap: 'wrap' }}>
          <Toggle id="ff-include-resolved" label="Show resolved & hidden" checked={state.includeResolved} onChange={(v) => onChange({ includeResolved: v })} />
          <Toggle id="ff-hide-trivial" label="Hide low-value & trivial" checked={state.hideTrivial} onChange={(v) => onChange({ hideTrivial: v })} />
        </div>
      </div>

      <div class="form-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(175px, 1fr))' }}>
        {!repoScope ? (
          <Select id="ff-repo" ariaLabel="Filter by repository" value={state.repo} onChange={(v) => onChange({ repo: v, component: '', directory: '', file: '' })} options={toSelectOpts(facets.repo, 'All repositories')} />
        ) : (
          <div class="input mono" style={{ display: 'flex', alignItems: 'center', fontSize: '12px' }}>Repo: {repoScope}</div>
        )}
        {activeRepo && (
          <>
            <Select id="ff-component" ariaLabel="Filter by component" value={state.component} onChange={(v) => onChange({ component: v, directory: '', file: '' })} options={toSelectOpts(facets.component, 'All components')} />
            <Select id="ff-directory" ariaLabel="Filter by directory" value={state.directory} onChange={(v) => onChange({ directory: v, file: '' })} options={toSelectOpts(facets.directory, 'All directories')} />
            <Select id="ff-file" ariaLabel="Filter by file" value={state.file} onChange={(v) => onChange({ file: v })} options={toSelectOpts(facets.file, 'All files')} />
          </>
        )}
        <Select id="ff-action-group" ariaLabel="Filter by fix area" value={state.actionGroup} onChange={(v) => onChange({ actionGroup: v, actionSub: '' })} options={toSelectOpts(facets.actionGroup, 'All fix areas', agLabels)} />
        <Select id="ff-action-sub" ariaLabel="Filter by specific fix action" value={state.actionSub} onChange={(v) => onChange({ actionSub: v })} options={toSelectOpts(facets.actionSub, state.actionGroup ? 'All actions in area' : 'All specific fix actions', asLabels)} />
      </div>

      <div class="form-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(195px, 1fr))' }}>
        <Select id="ff-discipline" ariaLabel="Filter by discipline" value={state.discipline} onChange={(v) => onChange({ discipline: v, domain: '', criterion: '' })} options={toSelectOpts(facets.discipline, 'All disciplines', discLabels)} />
        {state.discipline && (
          <>
            <Select id="ff-domain" ariaLabel="Filter by domain" value={state.domain} onChange={(v) => onChange({ domain: v, criterion: '' })} options={toSelectOpts(facets.domain, 'All domains', domLabels)} />
            <Select id="ff-criterion" ariaLabel="Filter by criterion" value={state.criterion} onChange={(v) => onChange({ criterion: v })} options={toSelectOpts(facets.criterion, 'All criteria')} />
          </>
        )}
        <Select id="ff-label" ariaLabel="Filter by label" value={state.label} onChange={(v) => onChange({ label: v })} options={toSelectOpts(facets.label, 'All labels')} />
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
        <FacetBar label="Severity" options={toOrderedChipOpts(facets.severity, ['critical', 'high', 'medium', 'low'], (k) => k.charAt(0).toUpperCase() + k.slice(1))} active={state.severity} onChange={(v) => onChange({ severity: v })} />
        <FacetBar label="Effort required" options={toOrderedChipOpts(facets.effortTier, ['simple', 'moderate', 'complicated', 'rewrite'], (k) => formatEffortTier(k))} active={state.effortTier} onChange={(v) => onChange({ effortTier: v })} />
        <FacetBar label="Value add" options={toOrderedChipOpts(facets.valueBand, ['quick_win', 'high', 'medium', 'low'], (k) => formatValueBand(k))} active={state.valueBand} onChange={(v) => onChange({ valueBand: v })} />
      </div>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
        <input class="input" style={{ minWidth: '190px', flex: 1 }} type="search" value={state.q} aria-label="Search findings" placeholder="Search title, rule, component, file, label..." onInput={(e) => onChange({ q: (e.target as HTMLInputElement).value })} />
        <Select id="ff-delta" ariaLabel="Minimum delta or gain" value={state.deltaPreset} onChange={(v) => onChange({ deltaPreset: v })} options={[{ value: '', label: 'Any delta / gain' }, { value: 'delta:1.0', label: 'Score Δ ≥ +1.0' }, { value: 'delta:1.5', label: 'Score Δ ≥ +1.5' }, { value: 'gain:0.2', label: 'Est. gain ≥ +0.20' }, { value: 'gain:0.5', label: 'Est. gain ≥ +0.50' }]} />
        <Select id="ff-type" ariaLabel="Filter by type" value={state.ftype} onChange={(v) => onChange({ ftype: v })} options={toSelectOpts(facets.type, 'All types')} />
        <Select id="ff-status" ariaLabel="Filter by status" value={state.status} onChange={(v) => onChange({ status: v })} options={STATUS_FILTER_OPTIONS} />
        <Select
          id="findings-sort"
          ariaLabel="Sort findings"
          value={state.sort}
          onChange={(v) => onChange({ sort: v })}
          options={[
            { value: 'roi', label: 'Sort: Best ROI (value/effort)' },
            { value: 'priority', label: 'Sort: Priority' },
            { value: 'severity', label: 'Sort: Severity' },
            { value: 'gain', label: 'Sort: Combined / est. gain' },
            { value: 'count', label: 'Sort: Most findings' },
            { value: 'delta', label: 'Sort: Score delta' },
            { value: 'effort', label: 'Sort: Effort' },
            { value: 'label', label: 'Sort: Label' },
          ]}
        />
        {!state.aggregate && (
          <Select
            id="findings-group"
            ariaLabel="Group findings"
            value={state.groupBy}
            onChange={(v) => onChange({ groupBy: v as GroupByKey })}
            options={[
              { value: 'none', label: 'Group: None' }, { value: 'repo', label: 'Group: Repo' },
              { value: 'component', label: 'Group: Component' }, { value: 'directory', label: 'Group: Directory' },
              { value: 'discipline', label: 'Group: Discipline' }, { value: 'domain', label: 'Group: Domain' },
              { value: 'severity', label: 'Group: Severity' }, { value: 'effort', label: 'Group: Effort' },
              { value: 'value', label: 'Group: Value add' },
            ]}
          />
        )}
        {hasAnyFilter && <button type="button" class="btn sm ghost" onClick={onReset}>Clear filters</button>}
      </div>
    </div>
  );
}
