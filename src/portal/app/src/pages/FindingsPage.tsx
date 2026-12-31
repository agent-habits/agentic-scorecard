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
import { readUrlParams, writeUrlParams } from '../lib/url-state';
import { FindingDetailBody } from './FindingDetail';

function initialFilters(repoScope?: string): FindingsFilterState {
  const init = typeof window !== 'undefined' ? readUrlParams(window.location.search) : {};
  const dp = init.minDelta ? `delta:${init.minDelta}` : init.minGain ? `gain:${init.minGain}` : '';
  const gb = init.groupBy;
  return {
    repo: repoScope ?? init.repo ?? '', component: init.component ?? '', directory: init.directory ?? '',
    file: init.file ?? '', discipline: init.discipline ?? '', domain: init.domain ?? '', criterion: init.criterion ?? '',
    severity: init.severity ?? '', effortTier: init.effortTier ?? '', valueBand: init.valueBand ?? '',
    deltaPreset: dp, ftype: init.type ?? '', status: init.status ?? '', label: init.label ?? '',
    actionGroup: init.actionGroup ?? '', actionSub: init.actionSub ?? '', q: init.q ?? '', sort: init.sort ?? 'roi',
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
    repo: repoScope ?? '', component: '', directory: '', file: '', discipline: '', domain: '', criterion: '',
    severity: '', effortTier: '', valueBand: '', deltaPreset: '', ftype: '', status: '', label: '', actionGroup: '', actionSub: '',
    q: '', sort: 'roi', groupBy: 'none', hideTrivial: true, aggregate: true, aggregateMode: 'by_rule', includeResolved: false,
  });

  const buildQuery = () => {
    const p = new URLSearchParams();
    const effRepo = repoScope ?? filters.repo;
    if (effRepo) p.set('repo', effRepo);
    for (const [k, v] of [
      ['component', filters.component], ['directory', filters.directory], ['file', filters.file],
      ['discipline', filters.discipline], ['domain', filters.domain], ['criterion', filters.criterion],
      ['severity', filters.severity], ['effortTier', filters.effortTier], ['valueBand', filters.valueBand],
      ['type', filters.ftype], ['status', filters.status], ['label', filters.label], ['actionGroup', filters.actionGroup], ['actionSub', filters.actionSub],
      ['q', filters.q.trim()], ['sort', filters.sort],
    ] as const) {
      if (v) p.set(k, v);
    }
    if (filters.deltaPreset.startsWith('delta:')) p.set('minDelta', filters.deltaPreset.slice(6));
    if (filters.deltaPreset.startsWith('gain:')) p.set('minGain', filters.deltaPreset.slice(5));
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
      const qs = writeUrlParams({
        repo: filters.repo, component: filters.component, directory: filters.directory, file: filters.file,
        discipline: filters.discipline, domain: filters.domain, criterion: filters.criterion,
        severity: filters.severity, effortTier: filters.effortTier, valueBand: filters.valueBand,
        type: filters.ftype, status: filters.status, label: filters.label, actionGroup: filters.actionGroup, actionSub: filters.actionSub,
        q: filters.q || null, sort: filters.sort,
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
          <FindingsFilterBar repoScope={repoScope} state={filters} facets={facets} onChange={updateFilters} onReset={resetFilters} />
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
              <EmptyState title="No matching collectors" reason="Adjust or clear your active filters to see aggregated findings." />
            ) : (
              <FindingsCollectorsView
                collectors={colData?.items ?? []}
                repoScope={repoScope}
                onInspectMember={(m) => openMember(m.id)}
                onMutated={load}
              />
            )
          ) : items.length === 0 ? (
            <EmptyState title="No matching findings" reason="Adjust or clear your active filters to see findings across tracked repositories." />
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
                            {(f.labels ?? []).slice(0, 3).map((lb) => <span key={lb} style={{ padding: '0 4px', borderRadius: '3px', background: 'var(--bg-2)', border: '1px solid var(--border)', fontSize: '9.5px' }}>#{lb}</span>)}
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
