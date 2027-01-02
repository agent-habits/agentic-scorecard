import type { JSX } from 'preact';
import { useState } from 'preact/hooks';
import type { PolicyCriterionDetailResponse } from '../api/policy-types';
import { formatDelta } from '../lib/format';
import { effortTone, valueTone } from '../lib/findings-helpers';
import { SeverityBadge, StatusBadge } from './Badges';
import { Select, Toggle } from './Controls';
import { ScoreMeter } from './ScoreMeter';
import { EmptyState } from './Widgets';

export function PolicyCriterionUsageTab({
  criterionId,
  data,
  onToggleRepo,
}: {
  criterionId: string;
  data: PolicyCriterionDetailResponse;
  onToggleRepo: (repo: string, nextOn: boolean) => void;
}): JSX.Element {
  const [usageQ, setUsageQ] = useState('');
  const [usageStatus, setUsageStatus] = useState('');
  const sum = data.scoringSummary;
  const maxHist = Math.max(1, ...sum.histogram.map((b) => b.count));
  const filtered = data.usageByRepo.filter((r) => (!usageStatus || r.status === usageStatus) && (!usageQ.trim() || r.repo.toLowerCase().includes(usageQ.trim().toLowerCase())));

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
      <div class="panel" style={{ marginBottom: 0 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px', flexWrap: 'wrap', gap: '8px' }}>
          <h2 class="panel-title">Score distribution</h2>
          <span class="mono muted" style={{ fontSize: '12px' }}>
            Avg {sum.avgScore != null ? sum.avgScore.toFixed(2) : '—'} · Min {sum.minScore != null ? sum.minScore.toFixed(2) : '—'} · Max {sum.maxScore != null ? sum.maxScore.toFixed(2) : '—'}
          </span>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, minmax(0, 1fr))', gap: '10px' }}>
          {sum.histogram.map((b) => (
            <div key={b.band}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11.5px', marginBottom: '4px' }}>
                <span class="muted">{b.band}</span><span class="num">{b.count}</span>
              </div>
              <div style={{ height: '8px', borderRadius: '4px', background: 'var(--bg-2)', overflow: 'hidden' }}>
                <div style={{ width: `${(b.count / maxHist) * 100}%`, height: '100%', background: b.band === '< 5.0' ? 'var(--bad, #d14343)' : b.band === '5.0–6.49' ? 'var(--warn, #c98a12)' : 'var(--good, #2e8b57)' }} />
              </div>
            </div>
          ))}
        </div>
      </div>
      <div class="panel" style={{ marginBottom: 0 }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '10px' }}>
          <input class="input" style={{ minWidth: '190px', flex: 1 }} type="search" aria-label="Filter repositories" placeholder="Search repository..." value={usageQ} onInput={(e) => setUsageQ((e.target as HTMLInputElement).value)} />
          <Select id="pc-usage-status" ariaLabel="Filter by status" value={usageStatus} onChange={setUsageStatus} options={[
            { value: '', label: 'All statuses' }, { value: 'below_threshold', label: 'Below threshold' },
            { value: 'passing', label: 'Passing' }, { value: 'disabled', label: 'Disabled' }, { value: 'not_in_scope', label: 'Not in scope' },
          ]} />
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead><tr><th>Repository</th><th>Status</th><th>Policy source &amp; effective config</th><th>Score</th><th>Violations</th><th>Active</th></tr></thead>
            <tbody>
              {filtered.map((r) => (
                <tr key={r.repo}>
                  <td>{r.score != null ? <a class="u-link mono" href={`/repos/${encodeURIComponent(r.repo)}/scorecard/${encodeURIComponent(criterionId)}`}>{r.repo}</a> : <span class="mono">{r.repo}</span>}</td>
                  <td><span class={`badge tone-${r.status === 'passing' ? 'pass' : r.status === 'below_threshold' ? 'block' : r.status === 'disabled' ? 'hold' : 'neutral'}`}>{r.status.replace('_', ' ')}</span></td>
                  <td style={{ fontSize: '12px' }}><div>{r.source}</div><div class="mono muted" style={{ fontSize: '11px' }}>w={r.effectiveWeight.toFixed(1)} · min={r.effectiveMinRequiredScore.toFixed(1)} · {r.effectiveIsGatekeeper ? 'GK' : 'adv'}{r.effectiveSeverity ? ` · ${r.effectiveSeverity}` : ''}</div></td>
                  <td>{r.score != null ? <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}><ScoreMeter score={r.score} threshold={r.effectiveMinRequiredScore} size="sm" /><span class="num muted" style={{ fontSize: '11px' }}>{r.deltaToThreshold != null ? `${r.deltaToThreshold >= 0 ? '+' : ''}${r.deltaToThreshold.toFixed(2)}` : ''}</span></div> : <span class="muted">—</span>}</td>
                  <td class="num">{r.openViolations}</td>
                  <td><Toggle id={`usage-tog-${r.repo}`} label={r.enabled ? 'On' : 'Off'} checked={r.enabled} onChange={(v) => onToggleRepo(r.repo, v)} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

export function PolicyCriterionViolationsTab({
  criterionId,
  data,
  repoScope,
}: {
  criterionId: string;
  data: PolicyCriterionDetailResponse;
  repoScope?: string;
}): JSX.Element {
  const [violRepo, setViolRepo] = useState(repoScope || '');
  const [violSev, setViolSev] = useState('');
  const [showResolved, setShowResolved] = useState(false);
  const filtered = data.violations.filter((v) => (!violRepo || v.repo === violRepo) && (!violSev || v.severity === violSev) && (showResolved || (v.status !== 'resolved' && v.status !== 'hidden')));

  return (
    <div class="panel">
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center', justifyContent: 'space-between', marginBottom: '10px' }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', alignItems: 'center' }}>
          {!repoScope && <Select id="pc-viol-repo" ariaLabel="Filter violations by repo" value={violRepo} onChange={setViolRepo} options={[{ value: '', label: 'All repos' }, ...data.usageByRepo.map((r) => ({ value: r.repo, label: r.repo }))]} />}
          <Select id="pc-viol-sev" ariaLabel="Filter violations by severity" value={violSev} onChange={setViolSev} options={[{ value: '', label: 'All severities' }, { value: 'critical', label: 'Critical' }, { value: 'high', label: 'High' }, { value: 'medium', label: 'Medium' }, { value: 'low', label: 'Low' }]} />
          <Toggle id="pc-viol-res" label="Show resolved & hidden" checked={showResolved} onChange={setShowResolved} />
        </div>
        <a class="u-link" style={{ fontSize: '12.5px' }} href={`/findings?criterion=${encodeURIComponent(criterionId)}${violRepo ? `&repo=${encodeURIComponent(violRepo)}` : ''}`}>Open in Findings →</a>
      </div>
      {filtered.length === 0 ? <EmptyState title="No matching violations" reason="No findings match the current repository, severity, and lifecycle filters." /> : (
        <div class="table-wrap">
          <table class="data-table">
            <thead><tr><th>Severity</th><th>Repo &amp; path</th><th>Detail</th><th>Value / Effort</th><th>Δ / Gain</th><th>Status</th><th>Action</th></tr></thead>
            <tbody>
              {filtered.map((v) => (
                <tr key={v.id}>
                  <td><SeverityBadge severity={v.severity} /></td>
                  <td class="mono" style={{ fontSize: '11.5px' }}><div>{v.repo}</div><div class="muted">{v.path || v.component}</div></td>
                  <td class="sec-ink" style={{ fontSize: '12.5px', maxWidth: '280px' }}>{v.whatWeFound}</td>
                  <td><div style={{ display: 'flex', gap: '4px', flexWrap: 'wrap' }}><span class={`badge tone-${valueTone(v.valueBand)}`}>{v.valueLabel}</span><span class={`badge tone-${effortTone(v.effortTier)}`}>{v.effortLabel}</span></div></td>
                  <td class="num" style={{ fontSize: '12px', whiteSpace: 'nowrap' }}>{v.scoreDelta ? `Δ +${v.scoreDelta.toFixed(2)}` : '—'} <span class="muted">{formatDelta(v.estimatedGain)}</span></td>
                  <td><StatusBadge status={v.status} /></td>
                  <td><a class="btn sm ghost" href={`/findings/${encodeURIComponent(v.id)}`}>Open</a></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
