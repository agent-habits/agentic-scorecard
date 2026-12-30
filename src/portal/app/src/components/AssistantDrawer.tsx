import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { platformClient, type AssistantContextMetrics, type AssistantProposedAction, type AssistantStatusResponse } from '../api/platform-client';
import { Toggle } from './Controls';
import { Drawer, pushToast } from './Overlays';

interface ChatMsg {
  role: 'user' | 'assistant';
  content: string;
  meta?: string;
  proposedActions?: AssistantProposedAction[];
}

const SCOPE_LABELS: Array<{ key: string; label: string }> = [
  { key: 'agentHabits', label: 'Agent Habits' },
  { key: 'appDocs', label: 'App Docs' },
  { key: 'portfolio', label: 'Portfolio' },
  { key: 'activeRepo', label: 'Active Repo' },
  { key: 'topFindings', label: 'Top Findings' },
  { key: 'governance', label: 'Policies & Ops' },
];

const STARTERS = [
  'What are the 7 Agent Habits and how does my portfolio look?',
  'What are my best low-effort quick wins?',
  'Explain what Gate / Run gate does vs Decision Policies.',
];

export function AssistantDrawer({ open, activeRepo, onClose }: { open: boolean; activeRepo?: string; onClose: () => void }): JSX.Element {
  const [status, setStatus] = useState<AssistantStatusResponse | null>(null);
  const [scopes, setScopes] = useState<Record<string, boolean>>({
    agentHabits: true, appDocs: true, portfolio: true, activeRepo: false, topFindings: false, governance: false,
  });
  const [ctx, setCtx] = useState<AssistantContextMetrics | null>(null);
  const [showCtx, setShowCtx] = useState(true);
  const [allowActions, setAllowActions] = useState(false);
  const [messages, setMessages] = useState<ChatMsg[]>([]);
  const [input, setInput] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!open) return;
    platformClient.assistantStatus().then(setStatus).catch(() => setStatus(null));
  }, [open]);

  useEffect(() => {
    if (!open) return;
    platformClient.assistantContext(scopes, activeRepo).then(setCtx).catch(() => undefined);
  }, [open, scopes, activeRepo]);

  const send = (textOverride?: string) => {
    const msg = (textOverride ?? input).trim();
    if (!msg || busy || !status?.available) return;
    const history = messages.map((m) => ({ role: m.role, content: m.content }));
    setMessages((prev) => [...prev, { role: 'user', content: msg }]);
    if (!textOverride) setInput('');
    setBusy(true);
    platformClient.assistantChat({ message: msg, history, scopes, activeRepo, allowActions })
      .then((res) => {
        if (res.error) {
          setMessages((prev) => [...prev, { role: 'assistant', content: `Error: ${res.error}` }]);
        } else {
          const meta = `${res.model || status.model} · ${res.durationMs || 0}ms · ~${res.contextMetrics?.estimatedTokens || 0} ctx tok`;
          setMessages((prev) => [...prev, { role: 'assistant', content: res.reply || '', meta, proposedActions: res.proposedActions || [] }]);
        }
      })
      .catch((err: unknown) => setMessages((prev) => [...prev, { role: 'assistant', content: `Error: ${err instanceof Error ? err.message : String(err)}` }]))
      .finally(() => setBusy(false));
  };

  const approveAction = (msgIdx: number, actIdx: number, act: AssistantProposedAction) => {
    setBusy(true);
    platformClient.assistantExecute(act.action, act.params, true)
      .then((res) => {
        pushToast(res.summary);
        setMessages((prev) => prev.map((m, mi) => mi !== msgIdx ? m : { ...m, proposedActions: (m.proposedActions || []).filter((_, ai) => ai !== actIdx) }));
        setMessages((prev) => [...prev, { role: 'assistant', content: `Approved & executed: ${res.summary}` }]);
      })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const dismissAction = (msgIdx: number, actIdx: number) => {
    setMessages((prev) => prev.map((m, mi) => mi !== msgIdx ? m : { ...m, proposedActions: (m.proposedActions || []).filter((_, ai) => ai !== actIdx) }));
  };

  const disabled = !status?.available;

  return (
    <Drawer open={open} title="Governance AI Assistant" onClose={onClose}>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', height: '100%' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
          <span class={`badge tone-${status?.available ? 'pass' : 'neutral'}`}>
            {status?.available ? `Connected: ${status.model}` : 'Disabled — no LLM provider'}
          </span>
          <button type="button" class="btn sm ghost" onClick={() => setShowCtx((v) => !v)}>{showCtx ? 'Hide context' : 'Context & perms'}</button>
        </div>

        {!status?.available && (
          <div class="panel" style={{ marginBottom: 0, fontSize: '12px' }}>
            {status?.error || 'Connect Ollama or an OpenAI-compatible provider to enable the assistant.'}{' '}
            <a class="u-link" href="/settings/providers" onClick={onClose}>Configure provider →</a>
          </div>
        )}

        {showCtx && (
          <div class="panel" style={{ marginBottom: 0, display: 'flex', flexDirection: 'column', gap: '8px', padding: '10px 12px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px' }}>
              <strong>Context toggles</strong>
              <span class="mono muted">~{ctx?.estimatedTokens ?? 0} / {ctx?.maxContextTokens ?? 8192} tok ({ctx?.budgetPct ?? 0}%)</span>
            </div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px 12px' }}>
              {SCOPE_LABELS.map((s) => (
                <label key={s.key} style={{ display: 'inline-flex', alignItems: 'center', gap: '5px', fontSize: '12px', cursor: 'pointer' }}>
                  <input type="checkbox" checked={Boolean(scopes[s.key])} onChange={(e) => setScopes((prev) => ({ ...prev, [s.key]: (e.target as HTMLInputElement).checked }))} />
                  <span>{s.label}</span>
                  {ctx?.scopeTokens?.[s.key] ? <span class="muted mono" style={{ fontSize: '10px' }}>({ctx.scopeTokens[s.key]})</span> : null}
                </label>
              ))}
            </div>
            {activeRepo && <div class="muted mono" style={{ fontSize: '11px' }}>Active repo scope: {activeRepo}</div>}
            <Toggle id="ast-allow-actions" label="Allow action proposals (always requires approval)" checked={allowActions} onChange={setAllowActions} />
          </div>
        )}

        {messages.length === 0 && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
            <div class="muted" style={{ fontSize: '12px' }}>Quick questions:</div>
            {STARTERS.map((q) => (
              <button key={q} type="button" class="btn sm ghost" style={{ justifyContent: 'flex-start', textAlign: 'left' }} disabled={disabled || busy} onClick={() => send(q)}>
                {q}
              </button>
            ))}
          </div>
        )}

        <div style={{ flex: 1, minHeight: '160px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '8px', borderTop: '1px solid var(--rule)', paddingTop: '8px' }}>
          {messages.map((m, mi) => (
            <div key={mi} style={{ padding: '8px 10px', borderRadius: 'var(--r-sm)', border: '1px solid var(--rule)', background: m.role === 'user' ? 'var(--bg-elev)' : 'transparent' }}>
              <div class="muted" style={{ fontSize: '10px', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '3px' }}>
                {m.role === 'user' ? 'You' : 'Assistant'}{m.meta ? ` · ${m.meta}` : ''}
              </div>
              <div style={{ fontSize: '13px', whiteSpace: 'pre-wrap', lineHeight: 1.45 }}>{m.content}</div>
              {(m.proposedActions || []).map((act, ai) => (
                <div key={ai} class="panel" style={{ marginTop: '8px', marginBottom: 0, padding: '8px 10px' }}>
                  <div style={{ fontSize: '12px', fontWeight: 600 }}>Proposed action: {act.label}</div>
                  <div class="mono muted" style={{ fontSize: '11px', margin: '3px 0 6px' }}>{act.action} {JSON.stringify(act.params)}</div>
                  <div style={{ display: 'flex', gap: '6px' }}>
                    <button type="button" class="btn sm primary" disabled={busy} onClick={() => approveAction(mi, ai, act)}>Approve &amp; run</button>
                    <button type="button" class="btn sm ghost" onClick={() => dismissAction(mi, ai)}>Dismiss</button>
                  </div>
                </div>
              ))}
            </div>
          ))}
          {busy && <div class="muted" style={{ fontSize: '12px' }}>Thinking…</div>}
        </div>

        <form onSubmit={(e) => { e.preventDefault(); send(); }} style={{ display: 'flex', gap: '8px', borderTop: '1px solid var(--rule)', paddingTop: '8px' }}>
          <input class="input" style={{ flex: 1 }} placeholder={disabled ? 'LLM provider required…' : 'Ask about scores, habits, policies, or findings…'} disabled={disabled || busy} value={input} onInput={(e) => setInput((e.target as HTMLInputElement).value)} />
          <button type="submit" class="btn primary" disabled={disabled || busy || !input.trim()}>Send</button>
        </form>
      </div>
    </Drawer>
  );
}
