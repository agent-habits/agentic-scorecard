import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient } from '../api/client';
import { platformClient, type CollectorsListResponse } from '../api/platform-client';
import type { Finding, FindingsListResponse } from '../api/types';
import { PageHeader } from '../components/AppShell';
import { SeverityBadge, StatusBadge } from '../components/Badges';
import { FindingsCollectorsView } from '../components/FindingsCollectorsView';
import { FindingsFilterBar, type FindingsFilterState } from '../components/FindingsFilterBar';
import { Dialog, Drawer, pushToast } from '../components/Overlays';
import { EmptyState, ErrorPanel, Skeleton } from '../components/Widgets';
import { formatDelta } from '../lib/format';
import {
  downloadTextFile, effortTone, formatEffortTier, formatFindingType,
  formatValueBand, groupFindings, valueTone, type GroupByKey,
} from '../lib/findings-helpers';
import { parseMulti, serializeMulti } from '../lib/findings-jql';
import { readUrlParams, writeUrlParams } from '../lib/url-state';
import { FindingDetailBody } from './FindingDetail';

function initialFilters(repoScope?: string): FindingsFilterState {
  const init = typeof window !== 'undefined' ? readUrlParams(window.location.search) : {};
  const dp = init.minDelta ? `delta:${init.minDelta}` : init.minGain ? `gain:${init.minGain}` : '';
  const gb = init.groupBy;
  const fql = init.fql ?? '';
  return {
    repo: repoScope ? [repoScope] : parseMulti(init.repo), component: parseMulti(init.component),
    directory: parseMulti(init.directory), file: parseMulti(init.file), discipline: parseMulti(init.discipline),
    domain: parseMulti(init.domain), criterion: parseMulti(init.criterion), severity: parseMulti(init.severity),
    effortTier: parseMulti(init.effortTier), valueBand: parseMulti(init.valueBand), deltaPreset: dp,
    ftype: parseMulti(init.type), status: parseMulti(init.status), label: parseMulti(init.label),
    actionGroup: parseMulti(init.actionGroup), actionSub: parseMulti(init.actionSub), q: init.q ?? '',
    fql, filterMode: fql ? 'fql' : 'basic', sort: init.sort ?? 'roi',
    groupBy: (!gb || gb === 'by_rule' || gb === 'by_action' || gb === 'by_action_area') ? 'none' : (gb as GroupByKey),
    hideTrivial: init.hideTrivial !== '0' && init.hideTrivial !== 'false',
    aggregate: init.aggregate !== '0' && init.aggregate !== 'false',
    aggregateMode: gb === 'by_action_area' ? 'by_action_area' : (gb === 'by_action' ? 'by_action' : 'by_rule'),
    includeResolved: init.includeResolved === '1' || init.includeResolved === 'true',
  };
}

export function FindingsPage({ repoScope, findingId }: { repoScope?: string; findingId?: string }): JSX.Element {
  const loc = useLocation();
  const [filters, setFilters] = useState<FindingsFilterState>(() => initialFilters(repoScope));
  const [data, setData] = useState<FindingsListResponse | null>(null);
  const [colData, setColData] = useState<CollectorsListResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [activeFinding, setActiveFinding] = useState<Finding | null>(null);
  const [exportModal, setExportModal] = useState<{ title: string; body: string } | null>(null);
  const [bulkModal, setBulkModal] = useState<'accept_risk' | 'dismiss' | null>(null);
  const [bulkReason, setBulkReason] = useState('');

  const updateFilters = (patch: Partial<FindingsFilterState>) => setFilters((prev) => ({ ...prev, ...patch }));
  const resetFilters = () => setFilters({
    repo: repoScope ? [repoScope] : [], component: [], directory: [], file: [], discipline: [], domain: [], criterion: [],
    severity: [], effortTier: [], valueBand: [], deltaPreset: '', ftype: [], status: [], label: [], actionGroup: [], actionSub: [],
    q: '', fql: '', filterMode: 'basic', sort: 'roi', groupBy: 'none', hideTrivial: true, aggregate: true, aggregateMode: 'by_rule', includeResolved: false,
  });

  const buildQuery = () => {
    const p = new URLSearchParams();
    if (repoScope) p.set('repo', repoScope);
    if (filters.filterMode === 'fql') {
      if (filters.fql.trim()) p.set('fql', filters.fql.trim());
    } else {
      if (!repoScope) { const r = serializeMulti(filters.repo); if (r) p.set('repo', r); }
      for (const [k, v] of [
        ['component', serializeMulti(filters.component)], ['directory', serializeMulti(filters.directory)],
        ['file', serializeMulti(filters.file)], ['discipline', serializeMulti(filters.discipline)],
        ['domain', serializeMulti(filters.domain)], ['criterion', serializeMulti(filters.criterion)],
        ['severity', serializeMulti(filters.severity)], ['effortTier', serializeMulti(filters.effortTier)],
        ['valueBand', serializeMulti(filters.valueBand)], ['type', serializeMulti(filters.ftype)],
        ['status', serializeMulti(filters.status)], ['label', serializeMulti(filters.label)],
        ['actionGroup', serializeMulti(filters.actionGroup)], ['actionSub', serializeMulti(filters.actionSub)],
        ['q', filters.q.trim()],
      ] as const) {
        if (v) p.set(k, v);
      }
      if (filters.deltaPreset.startsWith('delta:')) p.set('minDelta', filters.deltaPreset.slice(6));
      if (filters.deltaPreset.startsWith('gain:')) p.set('minGain', filters.deltaPreset.slice(5));
    }
    p.set('sort', filters.sort);
    p.set('hideTrivial', filters.hideTrivial ? '1' : '0');
    if (filters.includeResolved) p.set('includeResolved', '1');
    if (filters.aggregate) p.set('mode', filters.aggregateMode);
    p.set('pageSize', '100');
    return p.toString();
  };

  const load = () => {
    setError(null);
    const qs = buildQuery();
    if (filters.aggregate) {
      platformClient.findingsCollectors(qs).then(setColData).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
    } else {
      apiClient.findings(qs).then(setData).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
    }
  };

  useEffect(() => {
    if (!repoScope && !findingId && typeof window !== 'undefined') {
      const isFql = filters.filterMode === 'fql';
      const qs = writeUrlParams({
        repo: isFql ? null : serializeMulti(filters.repo), component: isFql ? null : serializeMulti(filters.component),
        directory: isFql ? null : serializeMulti(filters.directory), file: isFql ? null : serializeMulti(filters.file),
        discipline: isFql ? null : serializeMulti(filters.discipline), domain: isFql ? null : serializeMulti(filters.domain),
        criterion: isFql ? null : serializeMulti(filters.criterion), severity: isFql ? null : serializeMulti(filters.severity),
        effortTier: isFql ? null : serializeMulti(filters.effortTier), valueBand: isFql ? null : serializeMulti(filters.valueBand),
        type: isFql ? null : serializeMulti(filters.ftype), status: isFql ? null : serializeMulti(filters.status),
        label: isFql ? null : serializeMulti(filters.label), actionGroup: isFql ? null : serializeMulti(filters.actionGroup),
        actionSub: isFql ? null : serializeMulti(filters.actionSub),
        minDelta: !isFql && filters.deltaPreset.startsWith('delta:') ? filters.deltaPreset.slice(6) : null,
        minGain: !isFql && filters.deltaPreset.startsWith('gain:') ? filters.deltaPreset.slice(5) : null,
        q: isFql ? null : (filters.q.trim() || null),
        fql: isFql ? (filters.fql.trim() || null) : null,
        sort: filters.sort,
        aggregate: filters.aggregate ? null : '0',
        groupBy: filters.aggregate ? filters.aggregateMode : (filters.groupBy === 'none' ? null : filters.groupBy),
        hideTrivial: filters.hideTrivial ? null : '0',
        includeResolved: filters.includeResolved ? '1' : null,
      });
      window.history.replaceState(null, '', `${window.location.pathname}${qs}`);
    }
    load();
  }, [filters, repoScope]);

  useEffect(() => {
    if (!findingId) { setActiveFinding(null); return; }
    apiClient.findingDetail(findingId).then(setActiveFinding).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  }, [findingId]);

  const openMember = (fid: string) => {
    apiClient.findingDetail(fid).then(setActiveFinding).catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const toggleSelect = (id: string) => setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  const runExport = (fmt: 'markdown' | 'csv' | 'issues') => {
    const ids = selectedIds.length > 0 ? selectedIds : [];
    apiClient.exportFindings(fmt, ids)
      .then((res) => {
        if (fmt === 'csv') { downloadTextFile('findings.csv', String(res.payload), 'text/csv;charset=utf-8'); pushToast(`Downloaded ${res.count} finding(s) as CSV.`); }
        else setExportModal({ title: fmt === 'markdown' ? 'Backlog export (Markdown)' : 'Draft GitHub issues (dry run)', body: fmt === 'markdown' ? String(res.payload) : JSON.stringify(res.payload, null, 2) });
      })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const runBulkTriage = () => {
    if (!bulkModal || !bulkReason.trim()) { pushToast('A non-empty reason is required.'); return; }
    Promise.all(selectedIds.map((id) => apiClient.findingAction(id, bulkModal, bulkReason.trim())))
      .then(() => { pushToast(`Updated ${selectedIds.length} finding(s).`); setSelectedIds([]); setBulkModal(null); setBulkReason(''); load(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  if (findingId) {
    return (
      <>
        <PageHeader title="Finding detail" question="Why was this flagged and how should it be resolved?" actions={<a class="btn ghost" href="/findings">← Back to findings</a>} />
        {error ? <ErrorPanel message={error} onRetry={load} /> : !activeFinding ? <div class="panel"><Skeleton rows={6} /></div> : (
          <div class="panel"><FindingDetailBody finding={activeFinding} onMutated={() => apiClient.findingDetail(findingId).then(setActiveFinding)} /></div>
        )}
      </>
    );
  }

  const ready = filters.aggregate ? Boolean(colData) : Boolean(data);
  const facets = ((filters.aggregate ? colData?.facets : data?.facets) ?? {}) as Record<string, unknown>;
  const queryError = filters.aggregate ? colData?.queryError : data?.queryError;
  const items = data?.items ?? [];
  const groups = groupFindings(items, filters.groupBy);
  const sum = data?.summary;
  const colSum = colData?.summary;

  const content = (
    <>
      {error && <ErrorPanel message={error} onRetry={load} />}
      {!ready && !error && <div class="panel"><Skeleton rows={6} /></div>}
      {ready && (
        <>
          <FindingsFilterBar repoScope={repoScope} state={filters} facets={facets} queryError={queryError} onChange={updateFilters} onReset={resetFilters} />
          <div class="bulk-bar">
            <span class="num muted" style={{ fontSize: '12px' }}>
              {filters.aggregate && colData
                ? `${colData.total} collector${colData.total === 1 ? '' : 's'} covering ${colData.rawFindingCount} finding${colData.rawFindingCount === 1 ? '' : 's'} (${colSum?.dedupeRatio?.toFixed(1) ?? '1.0'}× focus${colSum?.multiCriterionCollectors ? ` · ${colSum.multiCriterionCollectors} cross-criteria` : ''}${filters.hideTrivial && colSum?.hiddenTrivialCount ? ` · ${colSum.hiddenTrivialCount} trivial hidden` : ''})`
                : `${selectedIds.length > 0 ? `${selectedIds.length} selected` : `${data?.total ?? 0} matching`}${sum ? ` · Est. gain +${sum.totalEstimatedGain.toFixed(2)} · ${sum.quickWinsCount} quick win${sum.quickWinsCount === 1 ? '' : 's'}` : ''}${filters.hideTrivial && sum?.hiddenTrivialCount ? ` · ${sum.hiddenTrivialCount} trivial hidden` : ''}`}
            </span>
            <button type="button" class="btn sm ghost" onClick={() => runExport('markdown')}>Export Markdown</button>
            <button type="button" class="btn sm ghost" onClick={() => runExport('csv')}>Export CSV</button>
            <button type="button" class="btn sm ghost" onClick={() => runExport('issues')}>Draft issues</button>
            {!filters.aggregate && selectedIds.length > 0 && (
              <>
                <button type="button" class="btn sm ghost" onClick={() => setBulkModal('accept_risk')}>Accept risk</button>
                <button type="button" class="btn sm ghost" onClick={() => setBulkModal('dismiss')}>Dismiss</button>
                <button type="button" class="btn sm ghost" onClick={() => setSelectedIds([])}>Clear</button>
              </>
            )}
          </div>

          {filters.aggregate ? (
            (colData?.items ?? []).length === 0 ? (
              <EmptyState title={queryError ? 'Fix query syntax' : 'No matching collectors'} reason={queryError || 'Adjust or clear your active filters to see aggregated findings.'} />
            ) : (
              <FindingsCollectorsView collectors={colData?.items ?? []} repoScope={repoScope} onInspectMember={(m) => openMember(m.id)} onMutated={load} />
            )
          ) : items.length === 0 ? (
            <EmptyState title={queryError ? 'Fix query syntax' : 'No matching findings'} reason={queryError || 'Adjust or clear your active filters to see findings across tracked repositories.'} />
          ) : groups.map((grp) => (
            <div key={grp.key} style={{ marginBottom: '16px' }}>
              {grp.label && <h3 style={{ fontSize: '13px', textTransform: 'uppercase', letterSpacing: '0.06em', color: 'var(--ink-3)', margin: '0 0 8px' }}>{grp.label} ({grp.items.length})</h3>}
              <div class="table-wrap">
                <table class="data-table">
                  <thead>
                    <tr>
                      <th style={{ width: '28px' }}><span class="sr-only">Select</span></th>
                      <th>Severity</th><th>Title &amp; labels</th>{!repoScope && <th>Repo</th>}
                      <th>Value</th><th>Δ / Gain</th><th>Effort</th><th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {grp.items.map((f) => (
                      <tr key={f.id}>
                        <td><input type="checkbox" checked={selectedIds.includes(f.id)} aria-label={`Select ${f.title}`} onChange={() => toggleSelect(f.id)} /></td>
                        <td><SeverityBadge severity={f.severity} /></td>
                        <td>
                          <button type="button" class="btn sm ghost" style={{ border: 'none', padding: 0, textAlign: 'left', color: 'var(--ink)', fontWeight: 500 }} onClick={() => setActiveFinding(f)}>
                            {f.plainSummary?.headline || f.title}
                          </button>
                          <div class="mono muted" style={{ fontSize: '11px', display: 'flex', gap: '5px', flexWrap: 'wrap', alignItems: 'center' }}>
                            <span>{f.disciplineTitle || formatFindingType(f.type)}{f.file || f.component ? ` · ${f.file || f.component}` : ''}</span>
                            {f.criterionRank != null && f.criterionTotal && <span>· #{f.criterionRank}/{f.criterionTotal}</span>}
                            {f.movedFromPath && <span class="badge tone-advisory" style={{ fontSize: '9.5px', padding: '0 4px' }}>Moved</span>}
                            {(f.labels ?? []).slice(0, 3).map((lb) => <span key={lb} style={{ padding: '0 4px', borderRadius: '3px', background: 'var(--surface-2)', border: '1px solid var(--rule)', fontSize: '9.5px' }}>#{lb}</span>)}
                          </div>
                        </td>
                        {!repoScope && <td class="muted" style={{ fontSize: '12px', whiteSpace: 'nowrap' }}>{f.repo}</td>}
                        <td><span class={`badge tone-${valueTone(f.valueBand)}`}>{f.valueLabel || formatValueBand(f.valueBand)}</span></td>
                        <td class="num" style={{ whiteSpace: 'nowrap', fontSize: '12px' }}>{f.scoreDelta ? `Δ +${f.scoreDelta.toFixed(2)}` : '—'} <span class="muted">{formatDelta(f.estimatedGain)}</span></td>
                        <td><span class={`badge tone-${effortTone(f.effortTier)}`}>{f.effortLabel || formatEffortTier(f.effortTier, f.effort)}</span></td>
                        <td><StatusBadge status={f.status} /></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          ))}
        </>
      )}

      <Drawer open={Boolean(activeFinding && !findingId)} title="Finding detail" onClose={() => setActiveFinding(null)}>
        {activeFinding && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <a class="u-link" style={{ fontSize: '12px' }} href={`/findings/${encodeURIComponent(activeFinding.id)}`} onClick={(e) => { e.preventDefault(); loc.route(`/findings/${encodeURIComponent(activeFinding.id)}`); }}>
              Open full finding page (permanent link) →
            </a>
            <FindingDetailBody finding={activeFinding} onMutated={() => { load(); apiClient.findingDetail(activeFinding.id).then(setActiveFinding).catch(() => setActiveFinding(null)); }} />
          </div>
        )}
      </Drawer>

      <Dialog open={Boolean(exportModal)} title={exportModal?.title ?? ''} onClose={() => setExportModal(null)}>
        {exportModal && (<><div style={{ marginBottom: '8px' }}><button type="button" class="btn sm primary" onClick={() => { navigator.clipboard?.writeText(exportModal.body); pushToast('Copied export to clipboard.'); }}>Copy all</button></div><pre class="diff-view" style={{ maxHeight: '52vh' }}>{exportModal.body}</pre></>)}
      </Dialog>

      <Dialog open={Boolean(bulkModal)} title={`Bulk ${bulkModal === 'accept_risk' ? 'accept risk' : 'dismiss'} (${selectedIds.length})`} onClose={() => setBulkModal(null)}>
        <label htmlFor="bulk-reason" style={{ display: 'block', fontSize: '12px', marginBottom: '6px' }}>Reason (required)</label>
        <textarea id="bulk-reason" class="textarea" value={bulkReason} onInput={(e) => setBulkReason((e.target as HTMLTextAreaElement).value)} />
        <div style={{ display: 'flex', gap: '8px', marginTop: '10px' }}><button type="button" class="btn sm primary" onClick={runBulkTriage}>Apply</button><button type="button" class="btn sm ghost" onClick={() => setBulkModal(null)}>Cancel</button></div>
      </Dialog>
    </>
  );

  if (repoScope) return content;
  return (<><PageHeader title="Findings" question="What should I fix next?" />{content}</>);
}
