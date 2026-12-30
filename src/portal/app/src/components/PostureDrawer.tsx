import type { JSX } from 'preact';
import type { RepoListItem } from '../api/types';
import { PostureBadge } from './Badges';
import { Drawer } from './Overlays';
import { formatScore, relativeTime } from '../lib/format';

export function PostureDrawer({
  repo,
  ollamaOnline,
  busy,
  onClose,
  onRunScan,
}: {
  repo: RepoListItem | null;
  ollamaOnline: boolean;
  busy: boolean;
  onClose: () => void;
  onRunScan: (repoName: string, mode: 'static' | 'live-ollama') => void;
}): JSX.Element {
  const p = repo?.posture;
  const pd = repo?.policyDecision;
  const bd = repo?.scoringBreakdown;
  const lastAi = bd?.lastAiRun;
  const name = repo?.repoName ?? '';

  return (
    <Drawer open={Boolean(repo)} title={repo ? `Posture details · ${name}` : 'Posture details'} onClose={onClose}>
      {repo && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '8px' }}>
            <PostureBadge status={p?.status ?? 'not_scanned'} label={p?.label ?? 'Not scanned'} tone={p?.tone ?? 'neutral'} />
            {pd?.enabled && pd.decision && <span class={`badge tone-${pd.tone}`}>{pd.label}</span>}
            <span class="num muted" style={{ fontSize: '12px', marginLeft: 'auto' }}>
              Ref {formatScore(p?.referenceScore ?? 6.5)} · {relativeTime(repo.lastScannedAt ?? null)}
            </span>
          </div>

          <div class="tel-grid" style={{ gridTemplateColumns: 'repeat(3, minmax(0, 1fr))' }}>
            <div class="tel-stat">
              <div class="tel-stat-label">Merged score</div>
              <div class="tel-stat-val">{formatScore(bd?.mergedScore ?? repo.score ?? null)}</div>
              <div class="tel-stat-sub">{bd?.modeLabel ?? 'Deterministic'}</div>
            </div>
            <div class="tel-stat">
              <div class="tel-stat-label">Rules baseline</div>
              <div class="tel-stat-val">{formatScore(bd?.deterministicScore ?? repo.score ?? null)}</div>
              <div class="tel-stat-sub">Static checks</div>
            </div>
            <div class="tel-stat">
              <div class="tel-stat-label">AI review</div>
              <div class="tel-stat-val">{bd?.hasAiReview ? formatScore(bd.aiReviewScore) : (lastAi ? formatScore(lastAi.liveScore) : '—')}</div>
              <div class="tel-stat-sub">
                {bd?.hasAiReview ? (bd.primaryModel || 'Ollama') : (lastAi ? `Prior ${relativeTime(lastAi.createdAt)}` : 'Not attached')}
              </div>
            </div>
          </div>

          {!bd?.hasAiReview && lastAi && (
            <div class="panel" style={{ margin: 0, padding: '10px 12px', borderLeft: '3px solid var(--advisory)' }}>
              <div style={{ fontSize: '12.5px', fontWeight: 600 }}>Latest scan was rules-only</div>
              <div class="muted" style={{ fontSize: '12px', marginTop: '2px' }}>
                A previous AI review scored <strong>{lastAi.liveScore.toFixed(2)}</strong> (merged <strong>{lastAi.hybridScore.toFixed(2)}</strong>) {relativeTime(lastAi.createdAt)}, but a newer static scan overwrote the latest snapshot.
              </div>
            </div>
          )}

          <div>
            <h3 class="panel-title" style={{ fontSize: '13px', marginBottom: '6px' }}>Observations</h3>
            <ul style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>
              {(p?.observations ?? ['No observations recorded.']).map((o, i) => (
                <li key={i} class="sec-ink" style={{ marginBottom: '4px' }}>{o}</li>
              ))}
            </ul>
          </div>

          {(p?.failedGatekeepers?.length ?? 0) > 0 && (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                <h3 class="panel-title" style={{ fontSize: '13px', margin: 0 }}>Gatekeeper gaps ({p!.failedGatekeepers.length})</h3>
                <a class="u-link" style={{ fontSize: '12px' }} href={`/repos/${encodeURIComponent(name)}/findings?type=required_check`}>View findings →</a>
              </div>
              <ul style={{ margin: 0, paddingLeft: '18px', fontSize: '12px' }}>
                {p!.failedGatekeepers.map((g, i) => <li key={i} class="mono" style={{ marginBottom: '3px' }}>{g}</li>)}
              </ul>
            </div>
          )}

          <div class="panel" style={{ margin: 0, padding: '10px 12px', fontSize: '12px' }}>
            <strong>Companion decision policy:</strong>{' '}
            <span class="muted">{pd?.summary || 'Observe-only (scorecard reports observed posture without blocking).'}</span>{' '}
            <a class="u-link" href="/policy">Configure →</a>
          </div>

          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
            <a class="btn sm primary" href={`/repos/${encodeURIComponent(name)}`}>Open repository →</a>
            <button
              type="button"
              class="btn sm"
              disabled={busy}
              onClick={() => { onRunScan(name, ollamaOnline ? 'live-ollama' : 'static'); onClose(); }}
            >
              {ollamaOnline ? 'Run Rules + AI scan' : 'Run rules scan'}
            </button>
            <a class="btn sm ghost" href={`/repos/${encodeURIComponent(name)}/scans`}>View scan history</a>
            <a class="btn sm ghost" href={`/repos/${encodeURIComponent(name)}/scorecard`}>Scorecard</a>
          </div>
        </div>
      )}
    </Drawer>
  );
}
