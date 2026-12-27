import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient } from '../api/client';
import type { Finding, PortfolioResponse, RepoListItem } from '../api/types';
import { PageHeader } from '../components/AppShell';
import { SeverityBadge, VerdictBadge } from '../components/Badges';
import { Heatmap, Sparkline, type HeatmapRow } from '../components/Charts';
import { DataTable } from '../components/DataTable';
import { pushToast } from '../components/Overlays';
import { ScoreMeter } from '../components/ScoreMeter';
import { EmptyState, ErrorPanel, Skeleton } from '../components/Widgets';
import { formatDelta, pluralize, relativeTime } from '../lib/format';

function SeverityStack({ counts }: { counts?: { critical: number; high: number; medium: number; low: number } }): JSX.Element {
  if (!counts) return <span class="muted num">—</span>;
  const total = counts.critical + counts.high + counts.medium + counts.low;
  if (total === 0) return <span class="badge tone-pass">0</span>;
  return (
    <span class="sev-stack" title={`Critical: ${counts.critical}, High: ${counts.high}, Medium: ${counts.medium}, Low: ${counts.low}`}>
      {counts.critical > 0 && <span class="sev-pill c">C:{counts.critical}</span>}
      {counts.high > 0 && <span class="sev-pill h">H:{counts.high}</span>}
      {counts.medium > 0 && <span class="sev-pill m">M:{counts.medium}</span>}
      {counts.low > 0 && <span class="sev-pill l">L:{counts.low}</span>}
    </span>
  );
}

export function OverviewPage(): JSX.Element {
  const loc = useLocation();
  const [data, setData] = useState<PortfolioResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busyRepo, setBusyRepo] = useState<string | null>(null);

  const load = () => {
    setError(null);
    apiClient.portfolio().then(setData).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => { load(); }, []);

  const triggerScan = (repo: string) => {
    setBusyRepo(repo);
    apiClient
      .startScan({ repo, profile: 'comprehensive', mode: 'static', asyncRun: true })
      .then(() => { pushToast(`Started scan for ${repo}.`); loc.route('/scans'); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusyRepo(null));
  };

  const triggerGate = (repo: string) => {
    setBusyRepo(repo);
    apiClient
      .runGate(repo)
      .then((g) => pushToast(`Live gate for ${repo}: ${g.verdict} (${g.score.toFixed(2)} / ${g.minScore.toFixed(2)})`))
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusyRepo(null));
  };

  if (error) {
    return (<><PageHeader title="Overview" question="Is anything blocking?" /><ErrorPanel message={error} onRetry={load} /></>);
  }
  if (!data) {
    return (<><PageHeader title="Overview" question="Is anything blocking?" /><div class="panel"><Skeleton rows={5} /></div></>);
  }

  const repos = (data.repos ?? []) as unknown as RepoListItem[];
  const topFindings = (data.topFindings ?? []).slice(0, 5) as Finding[];
  const heatmapRows = (data.heatmap ?? []) as unknown as HeatmapRow[];
  const thresholds: Record<string, number> = {};
  for (const r of repos) thresholds[r.repoName] = r.verdict?.threshold ?? 6.5;

  const blockedCount = repos.filter((r) => r.verdict?.verdict === 'block' || r.verdict?.verdict === 'hold').length;
  const highCount = repos.reduce((acc, r) => acc + (r.highOrCriticalFindings || 0), 0);
  const latestScanIso = repos.map((r) => r.lastScannedAt).filter(Boolean).sort().pop() ?? null;
  const verdict = (data.verdict ?? {}) as { verdict?: string };
  const stripTone = blockedCount > 0 ? (verdict.verdict === 'block' ? 'block' : 'hold') : 'pass';

  return (
    <>
      <PageHeader
        title="Overview"
        question="Is anything blocking?"
        actions={
          <>
            <a class="btn ghost" href="/repos/new">Add repository</a>
            <a class="btn primary" href="/scans">Scan repository</a>
          </>
        }
      />
      {repos.length === 0 ? (
        <EmptyState
          title="No repositories tracked yet"
          reason="Add a local repository directory to run rules-only or AI-assisted governance scans."
          actionLabel="Add a repository"
          onAction={() => loc.route('/repos/new')}
          cliCommand="python scorecard.py --serve-portal . --port 8765"
        />
      ) : (
        <>
          <div class={`verdict-strip tone-${stripTone}`}>
            <span>
              {blockedCount === 0
                ? `All ${pluralize(repos.length, 'repository', 'repositories')} pass current policy`
                : `${blockedCount} of ${pluralize(repos.length, 'repository', 'repositories')} need attention`}
            </span>
            <span class="muted">·</span>
            <span class="num" style={{ fontSize: '14px' }}>{pluralize(highCount, 'high finding')}</span>
            {latestScanIso && (
              <>
                <span class="muted">·</span>
                <span class="muted" style={{ fontSize: '13px', fontFamily: 'var(--font-sans)' }}>last scan {relativeTime(latestScanIso)}</span>
              </>
            )}
          </div>

          <div class="panel">
            <div class="panel-hdr">
              <h2 class="panel-title">Repositories</h2>
              <a class="u-link" style={{ fontSize: '13px' }} href="/repos">Manage repositories</a>
            </div>
            <DataTable
              rows={repos as unknown as Record<string, unknown>[]}
              rowKey={(r) => String(r.repoName)}
              columns={[
                {
                  key: 'repo', label: 'Repository', sortable: true, sortValue: (r) => String(r.repoName),
                  render: (r) => <a class="u-link" style={{ fontWeight: 500 }} href={`/repos/${encodeURIComponent(String(r.repoName))}`}>{String(r.repoName)}</a>,
                },
                {
                  key: 'verdict', label: 'Verdict',
                  render: (r) => { const v = r.verdict as RepoListItem['verdict']; return <VerdictBadge verdict={v?.verdict ?? 'not_scanned'} label={v?.label} />; },
                },
                {
                  key: 'score', label: 'Score vs threshold', sortable: true, sortValue: (r) => Number(r.score ?? -1),
                  render: (r) => {
                    const v = r.verdict as RepoListItem['verdict'];
                    const d = r.delta as number | null | undefined;
                    return <ScoreMeter score={r.score as number | null} threshold={v?.threshold ?? 6.5} delta={d ?? null} />;
                  },
                },
                {
                  key: 'trend', label: 'Trend',
                  render: (r) => {
                    const v = r.verdict as RepoListItem['verdict'];
                    const scores = (r.trendScores as number[] | undefined) ?? [];
                    return <Sparkline scores={scores} threshold={v?.threshold ?? 6.5} />;
                  },
                },
                {
                  key: 'findings', label: 'Open findings', sortable: true, sortValue: (r) => Number(r.openFindings ?? 0),
                  render: (r) => <SeverityStack counts={r.severityCounts as RepoListItem['severityCounts']} />,
                },
                {
                  key: 'scanned', label: 'Last scanned',
                  render: (r) => <span class="muted" title={String(r.lastScannedAt ?? '')}>{relativeTime(r.lastScannedAt as string | null)}</span>,
                },
                {
                  key: 'actions', label: 'Actions',
                  render: (r) => {
                    const name = String(r.repoName);
                    const reportHref = `/repos/${encodeURIComponent(name)}/${encodeURIComponent(name)}-feedback-report.html`;
                    return (
                      <div class="row-actions">
                        <a class="btn sm ghost" href={`/repos/${encodeURIComponent(name)}`}>Open</a>
                        <button type="button" class="btn sm ghost" disabled={busyRepo === name} onClick={() => triggerScan(name)}>Scan</button>
                        <button type="button" class="btn sm ghost" disabled={busyRepo === name} onClick={() => triggerGate(name)}>Gate</button>
                        <a class="btn sm ghost" href={reportHref} target="_blank" rel="noreferrer">Report</a>
                      </div>
                    );
                  },
                },
              ]}
            />
          </div>

          <div class="grid-2">
            <div class="panel">
              <div class="panel-hdr">
                <h2 class="panel-title">Top findings</h2>
                <a class="u-link" style={{ fontSize: '13px' }} href="/findings">View all findings</a>
              </div>
              {topFindings.length === 0 ? (
                <p class="muted" style={{ margin: 0 }}>No open findings across tracked repositories.</p>
              ) : (
                <div class="table-wrap">
                  <table class="data-table">
                    <thead>
                      <tr><th>Severity</th><th>Title</th><th>Repo</th><th>Est. gain</th></tr>
                    </thead>
                    <tbody>
                      {topFindings.map((f) => (
                        <tr key={f.id}>
                          <td><SeverityBadge severity={f.severity} /></td>
                          <td><a class="u-link" href={`/findings/${encodeURIComponent(f.id)}`}>{f.title}</a></td>
                          <td class="muted">{f.repo}</td>
                          <td class="num">{formatDelta(f.estimatedGain)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>

            <div class="panel">
              <div class="panel-hdr">
                <h2 class="panel-title">Weakest areas</h2>
                <span class="muted" style={{ fontSize: '12px' }}>Disciplines × repositories</span>
              </div>
              <Heatmap rows={heatmapRows} thresholds={thresholds} />
            </div>
          </div>
        </>
      )}
    </>
  );
}

export function SectionPlaceholder({ title, question, note }: { title: string; question: string; note: string }): JSX.Element {
  return (
    <>
      <PageHeader title={title} question={question} />
      <div class="panel"><p class="sec-ink" style={{ margin: 0 }}>{note}</p></div>
    </>
  );
}
