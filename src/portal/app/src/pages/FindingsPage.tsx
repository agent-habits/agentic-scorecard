import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient } from '../api/client';
import type { Finding, FindingsListResponse } from '../api/types';
import { PageHeader } from '../components/AppShell';
import { SeverityBadge, StatusBadge } from '../components/Badges';
import { Select } from '../components/Controls';
import { FacetBar, type FacetOption } from '../components/DataTable';
import { Dialog, Drawer, pushToast } from '../components/Overlays';
import { EmptyState, ErrorPanel, Skeleton } from '../components/Widgets';
import { formatDelta } from '../lib/format';
import {
  downloadTextFile,
  formatFindingType,
  groupFindings,
  type GroupByKey,
} from '../lib/findings-helpers';
import { readUrlParams, writeUrlParams } from '../lib/url-state';
import { FindingDetailBody } from './FindingDetail';

function toFacetOpts(bucket: unknown): FacetOption[] {
  if (!bucket || typeof bucket !== 'object') return [];
  return Object.entries(bucket as Record<string, number>).map(([value, count]) => ({
    value,
    label: value.replace(/_/g, ' '),
    count: Number(count || 0),
  }));
}

export function FindingsPage({
  repoScope,
  findingId,
}: {
  repoScope?: string;
  findingId?: string;
}): JSX.Element {
  const loc = useLocation();
  const initial = typeof window !== 'undefined' ? readUrlParams(window.location.search) : {};
  const [severity, setSeverity] = useState(initial.severity ?? '');
  const [repo, setRepo] = useState(repoScope ?? initial.repo ?? '');
  const [ftype, setFtype] = useState(initial.type ?? '');
  const [status, setStatus] = useState(initial.status ?? '');
  const [q, setQ] = useState(initial.q ?? '');
  const [sort, setSort] = useState(initial.sort ?? 'priority');
  const [groupBy, setGroupBy] = useState<GroupByKey>((initial.groupBy as GroupByKey) || 'none');

  const [data, setData] = useState<FindingsListResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [activeFinding, setActiveFinding] = useState<Finding | null>(null);
  const [exportModal, setExportModal] = useState<{ title: string; body: string } | null>(null);
  const [bulkModal, setBulkModal] = useState<'accept_risk' | 'dismiss' | null>(null);
  const [bulkReason, setBulkReason] = useState('');

  const buildQuery = () => {
    const p = new URLSearchParams();
    if (severity) p.set('severity', severity);
    const effRepo = repoScope ?? repo;
    if (effRepo) p.set('repo', effRepo);
    if (ftype) p.set('type', ftype);
    if (status) p.set('status', status);
    if (q.trim()) p.set('q', q.trim());
    if (sort) p.set('sort', sort);
    p.set('pageSize', '100');
    return p.toString();
  };

  const load = () => {
    setError(null);
    apiClient.findings(buildQuery()).then(setData).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => {
    if (!repoScope && !findingId && typeof window !== 'undefined') {
      const qs = writeUrlParams({ severity, repo, type: ftype, status, q: q || null, sort, groupBy: groupBy === 'none' ? null : groupBy });
      window.history.replaceState(null, '', `${window.location.pathname}${qs}`);
    }
    load();
  }, [severity, repo, repoScope, ftype, status, q, sort]);

  useEffect(() => {
    if (!findingId) { setActiveFinding(null); return; }
    apiClient.findingDetail(findingId).then((f) => setActiveFinding(f)).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  }, [findingId]);

  const toggleSelect = (id: string) => {
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  const runExport = (fmt: 'markdown' | 'csv' | 'issues') => {
    apiClient
      .exportFindings(fmt, selectedIds)
      .then((res) => {
        if (fmt === 'csv') {
          downloadTextFile('findings.csv', String(res.payload), 'text/csv;charset=utf-8');
          pushToast(`Downloaded ${res.count} finding(s) as CSV.`);
        } else {
          const text = fmt === 'markdown' ? String(res.payload) : JSON.stringify(res.payload, null, 2);
          setExportModal({ title: fmt === 'markdown' ? 'Backlog export (Markdown)' : 'Draft GitHub issues (dry run)', body: text });
        }
      })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const runBulkTriage = () => {
    if (!bulkModal || !bulkReason.trim()) {
      pushToast('A non-empty reason is required for bulk triage.');
      return;
    }
    Promise.all(selectedIds.map((id) => apiClient.findingAction(id, bulkModal, bulkReason.trim())))
      .then(() => {
        pushToast(`Updated ${selectedIds.length} finding(s).`);
        setSelectedIds([]);
        setBulkModal(null);
        setBulkReason('');
        load();
      })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  if (findingId) {
    return (
      <>
        <PageHeader
          title="Finding detail"
          question="Why was this flagged and how should it be resolved?"
          actions={<a class="btn ghost" href="/findings">← Back to findings</a>}
        />
        {error ? <ErrorPanel message={error} onRetry={load} /> : !activeFinding ? <div class="panel"><Skeleton rows={6} /></div> : (
          <div class="panel"><FindingDetailBody finding={activeFinding} onMutated={() => apiClient.findingDetail(findingId).then(setActiveFinding)} /></div>
        )}
      </>
    );
  }

  const items = data?.items ?? [];
  const groups = groupFindings(items, groupBy);
  const facets = (data?.facets ?? {}) as Record<string, unknown>;

  const content = (
    <>
      {error && <ErrorPanel message={error} onRetry={load} />}
      {!data && !error && <div class="panel"><Skeleton rows={6} /></div>}
      {data && (
        <>
          <div class="panel" style={{ padding: '12px 14px' }}>
            <FacetBar label="Filter by severity" options={toFacetOpts(facets.severity)} active={severity} onChange={setSeverity} />
            {!repoScope && <FacetBar label="Filter by repository" options={toFacetOpts(facets.repo)} active={repo} onChange={setRepo} />}
            <FacetBar label="Filter by type" options={toFacetOpts(facets.type)} active={ftype} onChange={setFtype} />
            <FacetBar label="Filter by status" options={toFacetOpts(facets.status)} active={status} onChange={setStatus} />
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center', marginTop: '8px' }}>
              <input class="input" style={{ minWidth: '240px', flex: 1 }} type="search" value={q} aria-label="Search findings" placeholder="Search title, rule, path, or remediation..." onInput={(e) => setQ((e.target as HTMLInputElement).value)} />
              <Select id="findings-sort" ariaLabel="Sort findings" value={sort} onChange={setSort} options={[
                { value: 'priority', label: 'Sort: Priority' },
                { value: 'severity', label: 'Sort: Severity' },
                { value: 'gain', label: 'Sort: Est. gain' },
                { value: 'effort', label: 'Sort: Effort' },
              ]} />
              <Select id="findings-group" ariaLabel="Group findings" value={groupBy} onChange={(v) => setGroupBy(v as GroupByKey)} options={[
                { value: 'none', label: 'Group: None' },
                { value: 'repo', label: 'Group: Repo' },
                { value: 'discipline', label: 'Group: Discipline' },
                { value: 'severity', label: 'Group: Severity' },
              ]} />
            </div>
          </div>

          <div class="bulk-bar">
            <span class="num muted" style={{ fontSize: '12px' }}>
              {selectedIds.length > 0 ? `${selectedIds.length} selected` : `${data.total} total`}
            </span>
            <button type="button" class="btn sm ghost" onClick={() => runExport('markdown')}>Export Markdown</button>
            <button type="button" class="btn sm ghost" onClick={() => runExport('csv')}>Export CSV</button>
            <button type="button" class="btn sm ghost" onClick={() => runExport('issues')}>Draft issues</button>
            {selectedIds.length > 0 && (
              <>
                <button type="button" class="btn sm ghost" onClick={() => setBulkModal('accept_risk')}>Accept risk</button>
                <button type="button" class="btn sm ghost" onClick={() => setBulkModal('dismiss')}>Dismiss</button>
                <button type="button" class="btn sm ghost" onClick={() => setSelectedIds([])}>Clear</button>
              </>
            )}
          </div>

          {items.length === 0 ? (
            <EmptyState title="No matching findings" reason="Adjust or clear your active filters to see findings across tracked repositories." />
          ) : (
            groups.map((grp) => (
              <div key={grp.key} style={{ marginBottom: '16px' }}>
                {grp.label && <h3 style={{ fontSize: '13px', textTransform: 'uppercase', letterSpacing: '0.06em', color: 'var(--ink-3)', margin: '0 0 8px' }}>{grp.label} ({grp.items.length})</h3>}
                <div class="table-wrap">
                  <table class="data-table">
                    <thead>
                      <tr>
                        <th style={{ width: '32px' }}><span class="sr-only">Select</span></th>
                        <th>Severity</th>
                        <th>Title</th>
                        {!repoScope && <th>Repo</th>}
                        <th>Type</th>
                        <th>Est. gain</th>
                        <th>Effort</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {grp.items.map((f) => (
                        <tr key={f.id}>
                          <td><input type="checkbox" checked={selectedIds.includes(f.id)} aria-label={`Select ${f.title}`} onChange={() => toggleSelect(f.id)} /></td>
                          <td><SeverityBadge severity={f.severity} /></td>
                          <td>
                            <button type="button" class="btn sm ghost" style={{ border: 'none', padding: 0, textAlign: 'left', color: 'var(--ink)' }} onClick={() => setActiveFinding(f)}>
                              {f.title}
                            </button>
                            <div class="mono muted" style={{ fontSize: '11px' }}>{f.ruleId}{f.path ? ` · ${f.path}` : ''}</div>
                          </td>
                          {!repoScope && <td class="muted">{f.repo}</td>}
                          <td class="muted" style={{ fontSize: '12px' }}>{formatFindingType(f.type)}</td>
                          <td class="num">{formatDelta(f.estimatedGain)}</td>
                          <td class="mono">{f.effort}</td>
                          <td><StatusBadge status={f.status} /></td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            ))
          )}
        </>
      )}

      <Drawer open={Boolean(activeFinding && !findingId)} title="Finding detail" onClose={() => setActiveFinding(null)}>
        {activeFinding && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <a class="u-link" style={{ fontSize: '12px' }} href={`/findings/${encodeURIComponent(activeFinding.id)}`} onClick={(e) => { e.preventDefault(); loc.route(`/findings/${encodeURIComponent(activeFinding.id)}`); }}>
              Open full finding page →
            </a>
            <FindingDetailBody finding={activeFinding} onMutated={() => { load(); setActiveFinding(null); }} />
          </div>
        )}
      </Drawer>

      <Dialog open={Boolean(exportModal)} title={exportModal?.title ?? ''} onClose={() => setExportModal(null)}>
        {exportModal && (
          <>
            <div style={{ marginBottom: '8px' }}>
              <button type="button" class="btn sm primary" onClick={() => { navigator.clipboard?.writeText(exportModal.body); pushToast('Copied export to clipboard.'); }}>Copy all</button>
            </div>
            <pre class="diff-view" style={{ maxHeight: '52vh' }}>{exportModal.body}</pre>
          </>
        )}
      </Dialog>

      <Dialog open={Boolean(bulkModal)} title={`Bulk ${bulkModal === 'accept_risk' ? 'accept risk' : 'dismiss'} (${selectedIds.length})`} onClose={() => setBulkModal(null)}>
        <label htmlFor="bulk-reason" style={{ display: 'block', fontSize: '12px', marginBottom: '6px' }}>Reason (required)</label>
        <textarea id="bulk-reason" class="textarea" value={bulkReason} onInput={(e) => setBulkReason((e.target as HTMLTextAreaElement).value)} />
        <div style={{ display: 'flex', gap: '8px', marginTop: '10px' }}>
          <button type="button" class="btn sm primary" onClick={runBulkTriage}>Apply to {selectedIds.length}</button>
          <button type="button" class="btn sm ghost" onClick={() => setBulkModal(null)}>Cancel</button>
        </div>
      </Dialog>
    </>
  );

  if (repoScope) return content;
  return (
    <>
      <PageHeader title="Findings" question="What should I fix next?" />
      {content}
    </>
  );
}
