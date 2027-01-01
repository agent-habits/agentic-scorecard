import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { assistantClient, type CopilotContextMetrics } from '../api/assistant-client';

const SCOPE_LABELS: Array<{ key: string; label: string }> = [
  { key: 'agentHabits', label: 'Agent Habits' },
  { key: 'appDocs', label: 'App Docs' },
  { key: 'portfolio', label: 'Portfolio' },
  { key: 'activeRepo', label: 'Active Repo' },
  { key: 'topFindings', label: 'Top Findings' },
  { key: 'governance', label: 'Policies & Ops' },
];

export function CopilotContextBar({
  scopes,
  activeRepo,
  onToggleScope,
}: {
  scopes: Record<string, boolean>;
  activeRepo?: string;
  onToggleScope: (key: string, checked: boolean) => void;
}): JSX.Element {
  const [expanded, setExpanded] = useState(false);
  const [ctx, setCtx] = useState<CopilotContextMetrics | null>(null);
  const scopeSig = SCOPE_LABELS.map((s) => `${s.key}:${scopes[s.key] ? 1 : 0}`).join(',');

  useEffect(() => {
    let alive = true;
    assistantClient.contextPreview(scopes, activeRepo)
      .then((res) => { if (alive) setCtx(res); })
      .catch(() => { if (alive) setCtx(null); });
    return () => { alive = false; };
  }, [scopeSig, activeRepo]);

  const activeCount = SCOPE_LABELS.filter((s) => Boolean(scopes[s.key])).length;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', padding: '8px 10px', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', background: 'var(--surface-2)' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap', fontSize: '12px' }}>
          <strong style={{ fontSize: '12px' }}>Session context</strong>
          <span class="badge tone-neutral num">{activeCount}/{SCOPE_LABELS.length} scopes</span>
          <span class="mono muted" style={{ fontSize: '11.5px' }}>
            {ctx ? `~${ctx.estimatedTokens} / ${ctx.maxContextTokens} tok (${ctx.budgetPct}%)` : 'Measuring context…'}
          </span>
          {activeRepo && <span class="mono muted" style={{ fontSize: '11px' }}>repo: {activeRepo}</span>}
        </div>
        <button
          type="button"
          class="btn sm ghost"
          aria-expanded={expanded}
          onClick={() => setExpanded((v) => !v)}
        >
          {expanded ? 'Hide context' : 'Context'}
        </button>
      </div>
      {expanded && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px 14px', paddingTop: '6px', borderTop: '1px solid var(--rule)' }}>
          {SCOPE_LABELS.map((s) => (
            <label key={s.key} style={{ display: 'inline-flex', alignItems: 'center', gap: '5px', fontSize: '12px', cursor: 'pointer' }}>
              <input
                type="checkbox"
                checked={Boolean(scopes[s.key])}
                onChange={(e) => onToggleScope(s.key, (e.target as HTMLInputElement).checked)}
              />
              <span>{s.label}</span>
              {ctx?.scopeTokens?.[s.key] ? <span class="muted mono" style={{ fontSize: '10.5px' }}>({ctx.scopeTokens[s.key]})</span> : null}
            </label>
          ))}
        </div>
      )}
    </div>
  );
}
