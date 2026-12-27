import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { apiClient } from '../api/client';
import type { PortfolioResponse, RepoListItem } from '../api/types';
import { PageHeader } from '../components/AppShell';
import { VerdictBadge } from '../components/Badges';
import { DataTable } from '../components/DataTable';
import { ScoreMeter } from '../components/ScoreMeter';
import { EmptyState, ErrorPanel, Skeleton } from '../components/Widgets';
import { pluralize, relativeTime } from '../lib/format';

export function OverviewPage(): JSX.Element {
  const [data, setData] = useState<PortfolioResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    setError(null);
    apiClient.portfolio().then(setData).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => { load(); }, []);

  if (error) {
    return (
      <>
        <PageHeader title="Overview" question="Is anything blocking?" />
        <ErrorPanel message={error} onRetry={load} />
      </>
    );
  }
  if (!data) {
    return (
      <>
        <PageHeader title="Overview" question="Is anything blocking?" />
        <div class="panel"><Skeleton rows={5} /></div>
      </>
    );
  }

  const repos = data.repos as unknown as RepoListItem[];
  const verdict = (data.verdict ?? {}) as { verdict?: string; label?: string; tone?: string };
  const blockedCount = repos.filter((r) => r.verdict?.verdict === 'block' || r.verdict?.verdict === 'hold').length;
  const highCount = repos.reduce((acc, r) => acc + (r.highOrCriticalFindings || 0), 0);

  return (
    <>
      <PageHeader
        title="Overview"
        question="Is anything blocking?"
        actions={<a class="btn primary" href="/scans">Scan repository</a>}
      />
      {repos.length === 0 ? (
        <EmptyState
          title="No repositories tracked yet"
          reason="Add a local repository directory to run rules-only or AI-assisted governance scans."
          actionLabel="Add a repository"
          onAction={() => { window.location.assign('/repos/new'); }}
          cliCommand="python scorecard.py --serve-portal . --port 8765"
        />
      ) : (
        <>
          <div class={`verdict-strip tone-${verdict.verdict === 'block' ? 'block' : verdict.verdict === 'hold' ? 'hold' : 'pass'}`}>
            <span>{blockedCount} of {pluralize(repos.length, 'repository', 'repositories')} need attention</span>
            <span class="muted">·</span>
            <span class="num" style={{ fontSize: '14px' }}>{pluralize(highCount, 'high finding')}</span>
          </div>
          <div class="panel">
            <div class="panel-hdr"><h2 class="panel-title">Repositories</h2></div>
            <DataTable
              rows={repos as unknown as Record<string, unknown>[]}
              rowKey={(r) => String(r.repoName)}
              columns={[
                { key: 'repo', label: 'Repository', sortable: true, sortValue: (r) => String(r.repoName), render: (r) => <a class="u-link" href={`/repos/${encodeURIComponent(String(r.repoName))}`}>{String(r.repoName)}</a> },
                { key: 'verdict', label: 'Verdict', render: (r) => { const v = r.verdict as RepoListItem['verdict']; return <VerdictBadge verdict={v?.verdict ?? 'not_scanned'} label={v?.label} />; } },
                { key: 'score', label: 'Score vs threshold', sortable: true, sortValue: (r) => Number(r.score ?? -1), render: (r) => { const v = r.verdict as RepoListItem['verdict']; return <ScoreMeter score={r.score as number | null} threshold={v?.threshold ?? 6.5} />; } },
                { key: 'findings', label: 'Open findings', sortable: true, sortValue: (r) => Number(r.openFindings ?? 0), render: (r) => <span class="num">{String(r.openFindings ?? 0)}</span> },
                { key: 'scanned', label: 'Last scanned', render: (r) => <span class="muted">{relativeTime(r.lastScannedAt as string | null)}</span> },
              ]}
            />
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
