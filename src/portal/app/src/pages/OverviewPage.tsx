import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient } from '../api/client';
import type { PortfolioResponse, RepoListItem } from '../api/types';
import { PageHeader } from '../components/AppShell';
import { PostureBadge } from '../components/Badges';
import { Heatmap, Sparkline, type HeatmapRow } from '../components/Charts';
import { DataTable } from '../components/DataTable';
import { pushToast } from '../components/Overlays';
import { PostureDrawer } from '../components/PostureDrawer';
import { ScoreMeter } from '../components/ScoreMeter';
import { TopNextActionsPanel } from '../components/TopNextActionsPanel';
import { EmptyState, ErrorPanel, Skeleton } from '../components/Widgets';
import { formatScore, pluralize, relativeTime } from '../lib/format';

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
  const [ollamaOnline, setOllamaOnline] = useState(false);
  const [postureRepo, setPostureRepo] = useState<RepoListItem | null>(null);

  const load = () => {
    setError(null);
    apiClient.portfolio().then(setData).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => {
    load();
    apiClient.testProviders().then((st) => setOllamaOnline(Boolean(st.reachable))).catch(() => undefined);
  }, []);

  const triggerScan = (repo: string, modeOverride?: 'static' | 'live-ollama') => {
    const scanMode = modeOverride ?? (ollamaOnline ? 'live-ollama' : 'static');
    setBusyRepo(repo);
    apiClient
      .startScan({ repo, profile: 'comprehensive', mode: scanMode, scanScope: 'full', maxBatches: 'all', asyncRun: true })
      .then(() => { pushToast(`Started ${scanMode === 'live-ollama' ? 'full-repo Rules + AI' : 'rules'} scan for ${repo}.`); loc.route('/scans'); })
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
    return (<><PageHeader title="Overview" question="What is the observed posture across tracked repositories?" /><ErrorPanel message={error} onRetry={load} /></>);
  }
  if (!data) {
    return (<><PageHeader title="Overview" question="What is the observed posture across tracked repositories?" /><div class="panel"><Skeleton rows={5} /></div></>);
  }

  const repos = (data.repos ?? []) as unknown as RepoListItem[];
  const heatmapRows = (data.heatmap ?? []) as unknown as HeatmapRow[];
  const thresholds: Record<string, number> = {};
  for (const r of repos) thresholds[r.repoName] = r.posture?.referenceScore ?? r.verdict?.threshold ?? 6.5;

  const pf = data.portfolioPosture;
  const pol = pf?.decisionPolicy ?? data.decisionPolicy;
  const highCount = pf?.highFindingsTotal ?? repos.reduce((acc, r) => acc + (r.highOrCriticalFindings || 0), 0);
  const latestScanIso = repos.map((r) => r.lastScannedAt).filter(Boolean).sort().pop() ?? null;
  const onTargetCnt = pf?.onTargetCount ?? repos.filter((r) => r.posture?.status === 'strong' || r.posture?.status === 'on_target').length;
  const belowRefCnt = pf?.belowReferenceCount ?? repos.filter((r) => r.posture && ['near_target', 'below_target', 'gatekeeper_gaps'].includes(r.posture.status)).length;
  const refScore = pf?.referenceScore ?? 6.5;
  const stripTone = pol?.enabled && pol.mode === 'enforced' && (pol.enforcedBlockCount ?? 0) > 0
    ? 'block'
    : (belowRefCnt === 0 ? 'pass' : 'advisory');

  return (
    <>
      <PageHeader
        title="Overview"
        question="What is the observed posture across tracked repositories?"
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
            <span class="num" style={{ fontSize: '14px' }}>
              Avg <strong>{formatScore(pf?.avgMergedScore ?? null)}</strong>
              {pf?.avgAiReviewScore != null && <span class="muted"> (Rules {formatScore(pf.avgDeterministicScore)} · AI {formatScore(pf.avgAiReviewScore)})</span>}
            </span>
            <span class="muted">·</span>
            <span>{onTargetCnt} on target</span>
            {belowRefCnt > 0 && (<><span class="muted">·</span><span>{belowRefCnt} below {refScore.toFixed(2)} reference</span></>)}
            <span class="muted">·</span>
            <span class="num" style={{ fontSize: '14px' }}>{pluralize(highCount, 'high finding')}</span>
            <span class="muted">·</span>
            <a class="u-link" style={{ fontSize: '13px', fontFamily: 'var(--font-sans)' }} href="/policy">
              {pol?.enabled ? `Policy: ${pol.mode} (${pol.triggeredCount ?? 0} flagged)` : 'Policy: Observe-only'}
            </a>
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
                  render: (r) => {
                    const name = String(r.repoName);
                    const isAi = r.scanMode === 'live-ollama';
                    const hy = r.hybridScore as number | null | undefined;
                    const topComps = (r.topComponents as RepoListItem['topComponents']) ?? [];
                    return (
                      <div>
                        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '6px' }}>
                          <a class="u-link repo-name-cell" style={{ fontWeight: 500 }} title={name} href={`/repos/${encodeURIComponent(name)}`}>{name}</a>
                          {isAi && <span class="badge tone-advisory" style={{ padding: '1px 4px', fontSize: '10px' }} title={hy != null ? `Live AI hybrid score: ${hy.toFixed(2)}` : 'Includes live AI review'}>AI</span>}
                        </span>
                        {topComps.length > 0 && (
                          <details style={{ marginTop: '3px', fontSize: '11px' }}>
                            <summary class="muted" style={{ cursor: 'pointer' }}>{topComps.length} top component{topComps.length === 1 ? '' : 's'}</summary>
                            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px', marginTop: '3px' }}>
                              {topComps.map((tc) => (
                                <a key={tc.id} class="badge tone-neutral mono" style={{ textDecoration: 'none', fontSize: '10px', padding: '1px 5px' }} href={`/repos/${encodeURIComponent(name)}/components/${encodeURIComponent(tc.id)}`}>
                                  {tc.id}: {formatScore(tc.effectiveScore ?? tc.score)}
                                </a>
                              ))}
                            </div>
                          </details>
                        )}
                      </div>
                    );
                  },
                },
                {
                  key: 'posture', label: 'Posture',
                  render: (r) => {
                    const item = r as unknown as RepoListItem;
                    const p = item.posture;
                    const pd = item.policyDecision;
                    return (
                      <button
                        type="button"
                        onClick={() => setPostureRepo(item)}
                        title="Click to inspect posture details, gatekeepers & AI review breakdown"
                        style={{ display: 'inline-flex', alignItems: 'center', gap: '4px', whiteSpace: 'nowrap', background: 'transparent', border: 'none', padding: 0, cursor: 'pointer', textAlign: 'left' }}
                      >
                        <PostureBadge status={p?.status ?? 'not_scanned'} label={p?.label ?? 'Not scanned'} tone={p?.tone ?? 'neutral'} />
                        {pd?.enabled && pd.decision && <span class={`badge tone-${pd.tone}`} style={{ fontSize: '10px', padding: '1px 5px' }}>{pd.label}</span>}
                      </button>
                    );
                  },
                },
                {
                  key: 'score', label: 'Merged score', sortable: true, sortValue: (r) => Number(r.mergedScore ?? r.score ?? -1),
                  render: (r) => {
                    const p = r.posture as RepoListItem['posture'];
                    const v = r.verdict as RepoListItem['verdict'];
                    const d = r.delta as number | null | undefined;
                    const bd = r.scoringBreakdown as RepoListItem['scoringBreakdown'];
                    const merged = (r.mergedScore as number | null | undefined) ?? (r.score as number | null);
                    return (
                      <div>
                        <ScoreMeter score={merged} threshold={p?.referenceScore ?? v?.threshold ?? 6.5} delta={d ?? null} />
                        {bd && (
                          <div class="muted num" style={{ fontSize: '11px', marginTop: '2px', whiteSpace: 'nowrap' }} title={bd.modeLabel}>
                            Rules {formatScore(bd.deterministicScore)}{bd.hasAiReview ? ` · AI ${formatScore(bd.aiReviewScore)}` : ''}
                          </div>
                        )}
                      </div>
                    );
                  },
                },
                {
                  key: 'trend', label: 'Trend',
                  render: (r) => {
                    const v = r.verdict as RepoListItem['verdict'];
                    const scores = (r.trendScores as number[] | undefined) ?? [];
                    return <Sparkline scores={scores} threshold={v?.threshold ?? 6.5} width={52} height={20} />;
                  },
                },
                {
                  key: 'findings', label: 'Open findings', sortable: true, sortValue: (r) => Number(r.openFindings ?? 0),
                  render: (r) => <SeverityStack counts={r.severityCounts as RepoListItem['severityCounts']} />,
                },
                {
                  key: 'scanned', label: 'Scanned',
                  render: (r) => <span class="muted" style={{ fontSize: '12px', whiteSpace: 'nowrap' }} title={String(r.lastScannedAt ?? '')}>{relativeTime(r.lastScannedAt as string | null)}</span>,
                },
                {
                  key: 'actions', label: 'Actions',
                  render: (r) => {
                    const name = String(r.repoName);
                    const reportHref = `/repos/${encodeURIComponent(name)}/${encodeURIComponent(name)}-feedback-report.html`;
                    return (
                      <div class="row-actions">
                        <a class="btn sm ghost" href={`/repos/${encodeURIComponent(name)}`} title={`Open ${name} full repository console`}>Open</a>
                        <button type="button" class="btn sm ghost" disabled={busyRepo === name} onClick={() => triggerScan(name)} title={ollamaOnline ? 'Start a Rules + AI review scan via Ollama and update saved posture' : 'Start a fresh deterministic rules scan and update saved posture'}>{ollamaOnline ? 'Scan (AI)' : 'Scan'}</button>
                        <button type="button" class="btn sm ghost" disabled={busyRepo === name} onClick={() => triggerGate(name)} title="Run a live PR non-regression check comparing this repo against its base branch without overwriting saved history">Gate</button>
                        <a class="btn sm ghost" href={reportHref} target="_blank" rel="noreferrer" title="Open standalone HTML report" aria-label={`Open report for ${name}`}>↗</a>
                      </div>
                    );
                  },
                },
              ]}
            />
          </div>

          <TopNextActionsPanel
            data={data.topNextActions}
            fallback={data.topFindings}
            topCollectors={data.topCollectors}
            topActionCollectors={data.topActionCollectors}
            onMutated={load}
          />

          <div class="panel">
            <div class="panel-hdr">
              <h2 class="panel-title">Weakest areas</h2>
              <span class="muted" style={{ fontSize: '12px' }}>Disciplines × repositories</span>
            </div>
            <Heatmap rows={heatmapRows} thresholds={thresholds} />
          </div>
          <PostureDrawer
            repo={postureRepo}
            ollamaOnline={ollamaOnline}
            busy={Boolean(postureRepo && busyRepo === postureRepo.repoName)}
            onClose={() => setPostureRepo(null)}
            onRunScan={triggerScan}
          />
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
