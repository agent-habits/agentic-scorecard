import type { JSX } from 'preact';
import type { LiveLlmSummary, ScoringBreakdown, ToolingPosture } from '../api/types';
import { formatScore } from '../lib/format';

export function ToolingAndScorePanel({
  scoringBreakdown,
  toolingPosture,
  liveLlm,
}: {
  scoringBreakdown?: ScoringBreakdown;
  toolingPosture?: ToolingPosture;
  liveLlm?: LiveLlmSummary;
}): JSX.Element {
  const detPct = Math.round(((scoringBreakdown?.weights.deterministic ?? 1) * 100));
  const aiPct = Math.round(((scoringBreakdown?.weights.aiReview ?? 0) * 100));

  return (
    <>
      {scoringBreakdown && (
        <div class="panel" style={{ gridColumn: '1 / -1' }}>
          <div class="panel-hdr">
            <h2 class="panel-title">Scoring composition (Non-AI deterministic + AI review)</h2>
            <span class={`badge tone-${scoringBreakdown.hasAiReview ? 'advisory' : 'neutral'}`}>{scoringBreakdown.modeLabel}</span>
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '20px', fontSize: '13px', marginBottom: liveLlm?.enabled && liveLlm.batchReviews.length > 0 ? '12px' : 0 }}>
            <div>
              <div class="muted" style={{ fontSize: '11px' }}>Deterministic (Non-AI · {detPct}%)</div>
              <div class="num" style={{ fontSize: '18px', fontWeight: 600 }}>{formatScore(scoringBreakdown.deterministicScore)}</div>
            </div>
            <div>
              <div class="muted" style={{ fontSize: '11px' }}>AI / LLM review ({aiPct}%)</div>
              <div class="num" style={{ fontSize: '18px', fontWeight: 600 }}>
                {scoringBreakdown.hasAiReview ? formatScore(scoringBreakdown.aiReviewScore) : 'Not run'}
              </div>
            </div>
            <div>
              <div class="muted" style={{ fontSize: '11px' }}>Merged composite</div>
              <div class="num" style={{ fontSize: '18px', fontWeight: 600 }}>{formatScore(scoringBreakdown.mergedScore)}</div>
            </div>
            {scoringBreakdown.hasAiReview && (
              <div class="muted" style={{ alignSelf: 'center', fontSize: '12px' }}>
                {scoringBreakdown.primaryModel || 'LLM'} vs {scoringBreakdown.adversarialModel || 'challenger'}
                {scoringBreakdown.batchesExecuted > 0 ? ` · ${scoringBreakdown.batchesExecuted} batch(es)` : ''}
                {liveLlm?.enabled ? ` · ${liveLlm.totalPromptTokens}p/${liveLlm.totalOutputTokens}o tok` : ''}
              </div>
            )}
          </div>
          {liveLlm?.enabled && liveLlm.batchReviews.length > 0 && (
            <ul style={{ margin: 0, paddingLeft: '18px', fontSize: '13px', paddingTop: '8px', borderTop: '1px solid var(--rule)' }}>
              {liveLlm.batchReviews.slice(0, 4).map((b, i) => (
                <li key={i} class="sec-ink" style={{ marginBottom: '4px' }}>
                  <span class="mono">{b.batchId}</span> ({b.group}) — <span class="num">{formatScore(b.score)}</span> · {b.proposedChange || 'No change proposed'}
                </li>
              ))}
            </ul>
          )}
        </div>
      )}

      {toolingPosture && (
        <div class="panel" style={{ gridColumn: '1 / -1' }}>
          <div class="panel-hdr">
            <div>
              <h2 class="panel-title">Traditional repo tooling posture (Prescribe &amp; Govern)</h2>
              <div class="muted" style={{ fontSize: '12px', marginTop: '2px' }}>{toolingPosture.executionNote}</div>
            </div>
            <span class="badge tone-neutral">{toolingPosture.detectedCategoriesCount} / {toolingPosture.totalCategories} detected</span>
          </div>
          <div class="table-wrap">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Category</th>
                  <th>Status</th>
                  <th>Detected / operational evidence</th>
                  <th>Free OSS recommendations</th>
                </tr>
              </thead>
              <tbody>
                {toolingPosture.categories.map((cat) => (
                  <tr key={cat.id}>
                    <td>
                      <strong>{cat.title}</strong>
                      <div class="muted" style={{ fontSize: '11px' }}>
                        {cat.role === 'executed-by-scorecard' ? 'Executed by Scorecard' : 'Prescribe & govern'}
                      </div>
                    </td>
                    <td>
                      <span class={`badge tone-${cat.status === 'detected' ? 'pass' : (cat.status === 'partial' ? 'advisory' : 'neutral')}`}>
                        {cat.status === 'detected' ? 'Detected' : (cat.status === 'partial' ? 'Partial' : 'Recommended')}
                      </span>
                    </td>
                    <td style={{ fontSize: '12px' }}>
                      {cat.detectedItems.length > 0 && <div class="mono muted" style={{ marginBottom: '2px' }}>{cat.detectedItems.slice(0, 3).join(', ')}</div>}
                      <div class="sec-ink">{cat.operationalNote}</div>
                    </td>
                    <td class="muted" style={{ fontSize: '12px' }}>{cat.recommendedFreeTools.join(', ')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </>
  );
}
