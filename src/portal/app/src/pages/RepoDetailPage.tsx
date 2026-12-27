import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient } from '../api/client';
import type { GateRunResponse, RepoListItem, RepoSummaryResponse } from '../api/types';
import { PageHeader } from '../components/AppShell';
import { VerdictBadge } from '../components/Badges';
import { CopyCommand, Drawer, pushToast } from '../components/Overlays';
import { ScoreMeter } from '../components/ScoreMeter';
import { ErrorPanel, Skeleton } from '../components/Widgets';
import { relativeTime } from '../lib/format';
import { readUrlParams } from '../lib/url-state';
import { FindingsPage } from './FindingsPage';
import { RepoComponentsTab, RepoConfigTab, RepoHistoryTab, RepoScorecardTab, RepoSummaryTab } from './RepoTabs';

export type RepoTabKey = 'summary' | 'scorecard' | 'findings' | 'components' | 'history' | 'config';

const TABS: Array<{ key: RepoTabKey; label: string; suffix: string }> = [
  { key: 'summary', label: 'Summary', suffix: '' },
  { key: 'scorecard', label: 'Scorecard', suffix: '/scorecard' },
  { key: 'findings', label: 'Findings', suffix: '/findings' },
  { key: 'components', label: 'Components', suffix: '/components' },
  { key: 'history', label: 'History', suffix: '/history' },
  { key: 'config', label: 'Config', suffix: '/config' },
];

export function RepoDetailPage({ repo, tab = 'summary' }: { repo: string; tab?: RepoTabKey }): JSX.Element {
  const loc = useLocation();
  const [summary, setSummary] = useState<RepoSummaryResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [gateRes, setGateRes] = useState<GateRunResponse | null>(null);
  const [busy, setBusy] = useState(false);

  const load = () => {
    setError(null);
    apiClient.repoSummary(repo).then(setSummary).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => { load(); }, [repo]);

  const runScan = () => {
    setBusy(true);
    apiClient.startScan({ repo, profile: 'comprehensive', mode: 'static', asyncRun: true })
      .then(() => { pushToast(`Started scan for ${repo}.`); loc.route('/scans'); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const runLiveGate = () => {
    setBusy(true);
    apiClient.runGate(repo)
      .then(setGateRes)
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  if (error) return (<><PageHeader title={repo} question="How healthy is this repository?" /><ErrorPanel message={error} onRetry={load} /></>);
  if (!summary) return (<><PageHeader title={repo} question="How healthy is this repository?" /><div class="panel"><Skeleton rows={5} /></div></>);

  const v = summary.verdict as unknown as RepoListItem['verdict'];
  const threshold = v?.threshold ?? 6.5;
  const qs = typeof window !== 'undefined' ? readUrlParams(window.location.search) : {};
  const reportHref = `/repos/${encodeURIComponent(repo)}/${encodeURIComponent(repo)}-feedback-report.html`;

  return (
    <>
      <PageHeader
        title={repo}
        question={summary.repoPath || 'Repository governance overview'}
        actions={
          <>
            <button type="button" class="btn" disabled={busy} onClick={runLiveGate}>Run gate</button>
            <button type="button" class="btn primary" disabled={busy} onClick={runScan}>Scan</button>
            <a class="btn ghost" href={reportHref} target="_blank" rel="noreferrer">Full report</a>
          </>
        }
      />

      <div class="panel" style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '16px', padding: '12px 16px' }}>
        <VerdictBadge verdict={v?.verdict ?? 'not_scanned'} label={v?.label} />
        <ScoreMeter score={v?.score ?? null} threshold={threshold} size="lg" />
        <span class="muted" style={{ fontSize: '13px' }}>
          Last scanned {relativeTime((summary as { lastScannedAt?: string | null }).lastScannedAt ?? null)} · Rules only
        </span>
      </div>

      <nav class="tabs" role="tablist" aria-label="Repository detail tabs">
        {TABS.map((t) => {
          const href = `/repos/${encodeURIComponent(repo)}${t.suffix}`;
          return (
            <a key={t.key} href={href} role="tab" aria-selected={tab === t.key} class={`tab-link${tab === t.key ? ' active' : ''}`}>
              {t.label}
            </a>
          );
        })}
      </nav>

      {tab === 'summary' && <RepoSummaryTab repo={repo} summary={summary} />}
      {tab === 'scorecard' && <RepoScorecardTab repo={repo} initialDiscipline={qs.discipline ?? ''} threshold={threshold} />}
      {tab === 'findings' && <FindingsPage repoScope={repo} />}
      {tab === 'components' && <RepoComponentsTab repo={repo} />}
      {tab === 'history' && <RepoHistoryTab repo={repo} />}
      {tab === 'config' && <RepoConfigTab repo={repo} />}

      <Drawer open={Boolean(gateRes)} title={`Live PR gate — ${repo} (not saved)`} onClose={() => setGateRes(null)}>
        {gateRes && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <div class="badge tone-advisory">Live result — does not overwrite saved run</div>
            <div class="num" style={{ fontSize: '16px', fontWeight: 600 }}>
              {gateRes.verdict} · {gateRes.score.toFixed(2)} / {gateRes.minScore.toFixed(2)}
            </div>
            {gateRes.blockingReasons.length > 0 && (
              <ul style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>
                {gateRes.blockingReasons.map((r, i) => <li key={i}>{r}</li>)}
              </ul>
            )}
            <pre class="diff-view">{gateRes.prCommentMarkdown}</pre>
            <CopyCommand command={`python scorecard.py --target . --pr-gate --check --min-score ${gateRes.minScore}`} />
          </div>
        )}
      </Drawer>
    </>
  );
}
