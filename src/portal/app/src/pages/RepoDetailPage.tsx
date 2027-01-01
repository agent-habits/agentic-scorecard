import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { useLocation } from 'preact-iso';
import { apiClient } from '../api/client';
import type { GateRunResponse, RepoListItem, RepoSummaryResponse } from '../api/types';
import { PageHeader } from '../components/AppShell';
import { PostureBadge } from '../components/Badges';
import { CopyCommand, Drawer, pushToast } from '../components/Overlays';
import { RepoExportDialog } from '../components/RepoExportDialog';
import { ScoreMeter } from '../components/ScoreMeter';
import { ErrorPanel, Skeleton } from '../components/Widgets';
import { relativeTime } from '../lib/format';
import { readUrlParams } from '../lib/url-state';
import { CopilotPage } from './CopilotPage';
import { FindingsPage } from './FindingsPage';
import { GatesPage } from './GatesPage';
import { HabitsPage } from './HabitsPage';
import { PolicyPage } from './PolicyPage';
import { RepoComponentsTab, RepoConfigTab, RepoHistoryTab, RepoScorecardTab, RepoSummaryTab } from './RepoTabs';
import { RepoTelemetryTab } from './RepoTelemetryTab';
import { ScansPage } from './ScansPage';

export type RepoTabKey = 'summary' | 'scorecard' | 'findings' | 'components' | 'history' | 'telemetry' | 'policy' | 'habits' | 'scans' | 'gates' | 'copilot' | 'config';

const TABS: Array<{ key: RepoTabKey; label: string; suffix: string }> = [
  { key: 'summary', label: 'Summary', suffix: '' },
  { key: 'scorecard', label: 'Scorecard', suffix: '/scorecard' },
  { key: 'findings', label: 'Findings', suffix: '/findings' },
  { key: 'components', label: 'Components', suffix: '/components' },
  { key: 'telemetry', label: 'Telemetry', suffix: '/telemetry' },
  { key: 'policy', label: 'Policy', suffix: '/policy' },
  { key: 'habits', label: 'Agent Habits', suffix: '/habits' },
  { key: 'gates', label: 'Branches & Gates', suffix: '/gates' },
  { key: 'scans', label: 'Scans', suffix: '/scans' },
  { key: 'history', label: 'History', suffix: '/history' },
  { key: 'copilot', label: 'AI Copilot', suffix: '/copilot' },
  { key: 'config', label: 'Config', suffix: '/config' },
];

export function RepoDetailPage({ repo, tab = 'summary' }: { repo: string; tab?: RepoTabKey }): JSX.Element {
  const loc = useLocation();
  const [summary, setSummary] = useState<RepoSummaryResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [gateRes, setGateRes] = useState<GateRunResponse | null>(null);
  const [busy, setBusy] = useState(false);
  const [exportOpen, setExportOpen] = useState(false);
  const [ollamaOnline, setOllamaOnline] = useState(false);

  const load = () => {
    setError(null);
    apiClient.repoSummary(repo).then(setSummary).catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => {
    load();
    apiClient.testProviders().then((st) => setOllamaOnline(Boolean(st.reachable))).catch(() => undefined);
  }, [repo]);

  const runScan = (scanMode: 'static' | 'live-ollama') => {
    setBusy(true);
    apiClient.startScan({ repo, profile: 'comprehensive', mode: scanMode, scanScope: 'full', maxBatches: 'all', asyncRun: true })
      .then(() => { pushToast(`Started ${scanMode === 'live-ollama' ? 'full-repo Rules + AI' : 'rules'} scan for ${repo}.`); loc.route('/scans'); })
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
            <button type="button" class="btn" disabled={busy} onClick={runLiveGate} title="Run a live PR non-regression check against the base branch (e.g. main) — shows preview verdict & PR comment without overwriting saved history">Run gate</button>
            <button type="button" class={ollamaOnline ? 'btn primary' : 'btn'} disabled={busy} onClick={() => runScan('live-ollama')} title="Start a Rules + AI review scan via local Ollama and save merged posture">Scan (AI)</button>
            <button type="button" class={ollamaOnline ? 'btn ghost' : 'btn primary'} disabled={busy} onClick={() => runScan('static')} title="Start a fast deterministic rules-only scan (will not run AI review)">Rules scan</button>
            <a class="btn" href={`/repos/${encodeURIComponent(repo)}/copilot`} title="Open AI Copilot scoped to this repository">AI Copilot</a>
            <button type="button" class="btn" onClick={() => setExportOpen(true)} title="Export a coding-agent action brief, feedback report, backlog, or CSV">Export report</button>
            <a class="btn ghost" href={reportHref} target="_blank" rel="noreferrer" title="Open standalone offline HTML feedback report">Full report</a>
            <RepoExportDialog open={exportOpen} repo={repo} onClose={() => setExportOpen(false)} />
    </>
        }
      />

      <div class="panel" style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '16px', padding: '12px 16px' }}>
        <a
          href={(summary.posture?.failedGatekeepersCount ?? 0) > 0 ? `/repos/${encodeURIComponent(repo)}/findings?type=required_check` : `/repos/${encodeURIComponent(repo)}/scorecard`}
          title={(summary.posture?.failedGatekeepersCount ?? 0) > 0 ? 'View gatekeeper gap findings for this repository' : 'View full scorecard breakdown'}
          style={{ textDecoration: 'none' }}
        >
          <PostureBadge
            status={summary.posture?.status ?? v?.verdict ?? 'not_scanned'}
            label={summary.posture?.label ?? v?.label ?? 'Not scanned'}
            tone={summary.posture?.tone ?? 'neutral'}
          />
        </a>
        {summary.policyDecision?.enabled && summary.policyDecision.decision && (
          <span class={`badge tone-${summary.policyDecision.tone}`}>{summary.policyDecision.label}</span>
        )}
        <ScoreMeter score={summary.scoringBreakdown?.mergedScore ?? v?.score ?? null} threshold={summary.posture?.referenceScore ?? threshold} size="lg" />
        <span class="muted" style={{ fontSize: '13px' }}>
          Last scanned {relativeTime(summary.lastScannedAt ?? null)} ·{' '}
          {summary.scoringBreakdown?.hasAiReview
            ? `Merged (Rules ${summary.scoringBreakdown.deterministicScore?.toFixed(2) ?? '—'} · AI ${summary.scoringBreakdown.aiReviewScore?.toFixed(2) ?? '—'} via ${summary.liveLlm?.primaryModel ?? 'Ollama'})`
            : summary.scoringBreakdown?.lastAiRun
              ? (
                <>
                  Rules only (prior AI {summary.scoringBreakdown.lastAiRun.liveScore.toFixed(2)} / merged {summary.scoringBreakdown.lastAiRun.hybridScore.toFixed(2)} {relativeTime(summary.scoringBreakdown.lastAiRun.createdAt)}){' '}
                  <button type="button" class="btn sm ghost" style={{ padding: '1px 6px', fontSize: '12px', marginLeft: '4px' }} disabled={busy} onClick={() => runScan('live-ollama')}>
                    Re-run AI review
                  </button>
                  <RepoExportDialog open={exportOpen} repo={repo} onClose={() => setExportOpen(false)} />
    </>
              )
              : 'Deterministic rules only'}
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
      {tab === 'telemetry' && <RepoTelemetryTab repo={repo} summary={summary} />}
      {tab === 'policy' && <PolicyPage repoScope={repo} />}
      {tab === 'habits' && <HabitsPage repoScope={repo} />}
      {tab === 'scans' && <ScansPage repoScope={repo} />}
      {tab === 'gates' && <GatesPage repoScope={repo} />}
      {tab === 'copilot' && <CopilotPage repoScope={repo} />}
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
      <RepoExportDialog open={exportOpen} repo={repo} onClose={() => setExportOpen(false)} />
    </>
  );
}
