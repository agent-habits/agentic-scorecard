import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { apiClient, type BranchDeltaScanResult, type RepoBranchesResponse, type RepoGitHubOpsResponse } from '../api/client';
import { formatDelta, formatScore } from '../lib/format';
import { mapGateVerdictKey } from '../lib/ops-helpers';
import { VerdictBadge } from './Badges';
import { pushToast } from './Overlays';
import { EmptyState, ErrorPanel, Skeleton } from './Widgets';

function runTone(conclusion: string | null, status: string): string {
  if (conclusion === 'success') return 'pass';
  if (conclusion === 'failure' || conclusion === 'timed_out') return 'fail';
  if (status === 'in_progress' || status === 'queued' || conclusion === 'cancelled') return 'advisory';
  return 'neutral';
}

export function RepoBranchesPanel({ repo, baseBranch, minScore }: { repo: string; baseBranch?: string; minScore?: number }): JSX.Element {
  const [branches, setBranches] = useState<RepoBranchesResponse | null>(null);
  const [gh, setGh] = useState<RepoGitHubOpsResponse | null>(null);
  const [scanResults, setScanResults] = useState<BranchDeltaScanResult[]>([]);
  const [scanningBranch, setScanningBranch] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [ghError, setGhError] = useState<string | null>(null);

  const loadBranches = () => {
    setError(null);
    apiClient.repoBranches(repo, baseBranch)
      .then(setBranches)
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  };

  const loadGithub = () => {
    setGhError(null);
    apiClient.repoGithub(repo)
      .then(setGh)
      .catch((err: unknown) => setGhError(err instanceof Error ? err.message : String(err)));
  };

  useEffect(() => {
    setScanResults([]);
    setBranches(null);
    setGh(null);
    loadBranches();
    loadGithub();
  }, [repo, baseBranch]);

  const scanOne = (branchName: string) => {
    setScanningBranch(branchName);
    setError(null);
    apiClient.scanRepoBranch(repo, { branch: branchName, baseBranch: branches?.baseBranch || baseBranch || 'main', minScore })
      .then((res) => {
        const item = res as unknown as BranchDeltaScanResult;
        setScanResults([item]);
        pushToast(`Branch scan complete (${branchName}): ${item.verdict}`);
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => setScanningBranch(null));
  };

  const scanAll = () => {
    setScanningBranch('__all__');
    setError(null);
    apiClient.scanRepoBranch(repo, { allChanged: true, baseBranch: branches?.baseBranch || baseBranch || 'main', minScore })
      .then((res) => {
        const batch = res as unknown as { scannedCount: number; results: BranchDeltaScanResult[] };
        setScanResults(batch.results ?? []);
        pushToast(`Scanned ${batch.scannedCount ?? 0} changed branch(es).`);
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)))
      .finally(() => setScanningBranch(null));
  };

  const localBranchSet = new Set((branches?.branches ?? []).map((b) => b.name));

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div class="panel">
        <div class="panel-hdr">
          <div>
            <h2 class="panel-title">Local branches &amp; delta vs base</h2>
            {branches && (
              <div class="muted" style={{ fontSize: '12px', marginTop: '2px' }}>
                Current: <code class="mono">{branches.currentBranch}</code> · Base: <code class="mono">{branches.baseBranch}</code> · {branches.changedBranchCount} branch(es) with changes
                {branches.dirtyWorkingTreeCount > 0 ? ` · ${branches.dirtyWorkingTreeCount} uncommitted file(s)` : ''}
              </div>
            )}
          </div>
          <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
            <button type="button" class="btn sm ghost" onClick={loadBranches} disabled={Boolean(scanningBranch)}>Refresh</button>
            <button type="button" class="btn sm primary" onClick={scanAll} disabled={Boolean(scanningBranch) || !branches || branches.changedBranchCount === 0}>
              {scanningBranch === '__all__' ? 'Scanning…' : 'Scan all changed branches'}
            </button>
          </div>
        </div>
        {error && <ErrorPanel message={error} onRetry={loadBranches} />}
        {!branches ? <Skeleton rows={3} /> : branches.branches.length === 0 ? (
          <EmptyState title="No local branches found" reason="Ensure this workspace points to a valid Git repository." />
        ) : (
          <div class="table-wrap">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Branch</th>
                  <th>Commit</th>
                  <th>Delta</th>
                  <th>Files</th>
                  <th>Last commit</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {branches.branches.map((b) => (
                  <tr key={b.name}>
                    <td>
                      <span class="mono" style={{ fontSize: '12px', fontWeight: b.isCurrent ? 600 : 400 }}>{b.name}</span>{' '}
                      {b.isCurrent && <span class="badge tone-pass">CURRENT</span>}{' '}
                      {b.isBase && <span class="badge tone-neutral">BASE</span>}
                    </td>
                    <td class="mono muted" style={{ fontSize: '12px' }}>{b.commitSha}</td>
                    <td class="num" style={{ fontSize: '12px' }}>+{b.aheadCount} / -{b.behindCount}</td>
                    <td class="num" style={{ fontSize: '12px' }}>
                      {b.changedFilesCount}
                      {b.dirtyCount > 0 && <span class="muted"> ({b.dirtyCount} dirty)</span>}
                    </td>
                    <td class="muted" style={{ fontSize: '12px', maxWidth: '280px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{b.subject}</td>
                    <td>
                      <button type="button" class="btn sm" disabled={Boolean(scanningBranch)} onClick={() => scanOne(b.name)}>
                        {scanningBranch === b.name ? 'Scanning…' : 'Scan delta'}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {scanResults.map((r) => (
        <div class="panel" key={r.gateId}>
          <div class="panel-hdr">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
              <VerdictBadge verdict={mapGateVerdictKey(r.verdict)} label={r.verdict} />
              <strong class="mono" style={{ fontSize: '13px' }}>{r.branch}</strong>
              <span class="muted" style={{ fontSize: '12px' }}>vs {r.baseBranch}</span>
              <span class="badge tone-advisory">{r.evaluatedViaWorktree ? 'Evaluated via isolated worktree' : 'Active working tree'}</span>
            </div>
            <div class="num" style={{ fontSize: '14px', fontWeight: 600 }}>
              {formatScore(r.score)}
              {r.baseScore != null && <span class="muted"> vs {formatScore(r.baseScore)}</span>}
              {r.scoreDelta != null && <span> ({formatDelta(r.scoreDelta)})</span>}
            </div>
          </div>
          <div class="sec-ink" style={{ fontSize: '12px', marginBottom: '8px' }}>
            +{r.aheadCount} / -{r.behindCount} commits · {r.changedFilesCount} changed file(s) · {r.changedFileFindingsCount} finding(s) on changed files
          </div>
          {r.changedFiles.length > 0 && (
            <div class="muted mono" style={{ fontSize: '11px', marginBottom: '8px' }}>
              Changed: {r.changedFiles.slice(0, 8).join(', ')}{r.changedFiles.length > 8 ? ` +${r.changedFiles.length - 8} more` : ''}
            </div>
          )}
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
            <strong style={{ fontSize: '12px' }}>PR comment Markdown</strong>
            <button type="button" class="btn sm ghost" onClick={() => { navigator.clipboard?.writeText(r.prCommentMarkdown); pushToast('Copied PR comment Markdown.'); }}>Copy comment</button>
          </div>
          <pre class="diff-view">{r.prCommentMarkdown}</pre>
        </div>
      ))}

      <div class="panel">
        <div class="panel-hdr">
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
            <h2 class="panel-title">Live GitHub PRs &amp; CI status</h2>
            {gh?.githubRepo && <a class="u-link mono" style={{ fontSize: '12px' }} href={`https://github.com/${gh.githubRepo}`} target="_blank" rel="noreferrer">{gh.githubRepo}</a>}
            {gh && <span class={`badge tone-${gh.connected ? 'pass' : 'neutral'}`}>{gh.connected ? `Connected via ${gh.authSource}` : 'Local Git only'}</span>}
            {gh?.ciActions.passRatePct != null && <span class={`badge tone-${gh.ciActions.passRatePct >= 80 ? 'pass' : 'advisory'}`}>{gh.ciActions.passRatePct.toFixed(1)}% CI pass</span>}
          </div>
          <div style={{ display: 'flex', gap: '8px' }}>
            {gh && !gh.connected && <a class="btn sm" href="/settings/integrations">Configure GitHub</a>}
            <button type="button" class="btn sm ghost" onClick={loadGithub}>Refresh GitHub</button>
          </div>
        </div>
        {ghError && <ErrorPanel message={ghError} onRetry={loadGithub} />}
        {!gh ? <Skeleton rows={3} /> : !gh.remoteDetected ? (
          <EmptyState title="No GitHub remote detected" reason="This repository has no github.com origin remote configured." />
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
            {gh.error && <div class="muted" style={{ fontSize: '12px' }}>{gh.error}</div>}
            <div class="sec-ink" style={{ fontSize: '12px' }}>
              CI runs sampled: <strong class="num">{gh.ciActions.runsSampled}</strong> · Latest: <strong>{gh.ciActions.latestConclusion || 'n/a'}</strong> · Avg duration: <strong class="num">{gh.ciActions.avgDurationSec != null ? `${gh.ciActions.avgDurationSec}s` : 'n/a'}</strong> · Open PRs: <strong class="num">{gh.pullRequests.openCount}</strong> · Merged (recent): <strong class="num">{gh.pullRequests.mergedCount}</strong> · Open issues: <strong class="num">{gh.issues.openIssuesCount}</strong>
            </div>

            <div>
              <strong style={{ fontSize: '12px', display: 'block', marginBottom: '6px' }}>Open pull requests ({gh.openPullRequests.length})</strong>
              {gh.openPullRequests.length === 0 ? <div class="muted" style={{ fontSize: '12px' }}>No open pull requests.</div> : (
                <div class="table-wrap">
                  <table class="data-table">
                    <thead><tr><th>PR</th><th>Branch</th><th>Author</th><th>Status</th><th>Action</th></tr></thead>
                    <tbody>
                      {gh.openPullRequests.map((pr) => (
                        <tr key={pr.number}>
                          <td><a class="u-link" href={pr.htmlUrl} target="_blank" rel="noreferrer">#{pr.number} {pr.title}</a></td>
                          <td class="mono muted" style={{ fontSize: '12px' }}>{pr.headBranch} → {pr.baseBranch}</td>
                          <td class="mono" style={{ fontSize: '12px' }}>{pr.author}</td>
                          <td><span class={`badge tone-${pr.draft ? 'neutral' : 'advisory'}`}>{pr.draft ? 'Draft' : 'Open'}</span></td>
                          <td>
                            {localBranchSet.has(pr.headBranch)
                              ? <button type="button" class="btn sm" disabled={Boolean(scanningBranch)} onClick={() => scanOne(pr.headBranch)}>Scan local branch</button>
                              : <span class="muted" style={{ fontSize: '11px' }}>Not fetched</span>}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>

            <div>
              <strong style={{ fontSize: '12px', display: 'block', marginBottom: '6px' }}>Recent GitHub Actions runs ({gh.recentRuns.length})</strong>
              {gh.recentRuns.length === 0 ? <div class="muted" style={{ fontSize: '12px' }}>No recent workflow runs found.</div> : (
                <div class="table-wrap">
                  <table class="data-table">
                    <thead><tr><th>Workflow</th><th>Branch</th><th>Status</th><th>Duration</th><th>Link</th></tr></thead>
                    <tbody>
                      {gh.recentRuns.map((run) => (
                        <tr key={run.id}>
                          <td><strong>{run.name}</strong></td>
                          <td class="mono muted" style={{ fontSize: '12px' }}>{run.branch}</td>
                          <td><span class={`badge tone-${runTone(run.conclusion, run.status)}`}>{run.conclusion || run.status}</span></td>
                          <td class="num muted" style={{ fontSize: '12px' }}>{run.durationSec != null ? `${run.durationSec}s` : '—'}</td>
                          <td>{run.htmlUrl && <a class="u-link" href={run.htmlUrl} target="_blank" rel="noreferrer">View</a>}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
