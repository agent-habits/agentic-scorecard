import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { assistantClient, type CopilotApproval, type CopilotConfig, type CopilotQueueTask, type CopilotSession, type CopilotSessionSummary, type CopilotStatusResponse } from '../api/assistant-client';
import { PageHeader } from '../components/AppShell';
import { CopilotContextBar } from '../components/CopilotContextBar';
import { CopilotSettingsPanel } from '../components/CopilotSettingsPanel';
import { CopilotSideRail } from '../components/CopilotSideRail';
import { pushToast } from '../components/Overlays';
import { ErrorPanel, Skeleton } from '../components/Widgets';

const STARTERS = [
  'Summarize my portfolio posture and top 3 quick wins.',
  'Explain how Observational Posture differs from Decision Policies.',
  'Which Agent Habits need operational evidence vs repo config?',
];

export function CopilotPage({ repoScope }: { repoScope?: string }): JSX.Element {
  const [status, setStatus] = useState<CopilotStatusResponse | null>(null);
  const [sessions, setSessions] = useState<CopilotSessionSummary[]>([]);
  const [activeSession, setActiveSession] = useState<CopilotSession | null>(null);
  const [queue, setQueue] = useState<CopilotQueueTask[]>([]);
  const [approvals, setApprovals] = useState<CopilotApproval[]>([]);
  const [showSettings, setShowSettings] = useState(false);
  const [input, setInput] = useState('');
  const [decisionNotes, setDecisionNotes] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [busyStartMs, setBusyStartMs] = useState<number | null>(null);
  const [nowMs, setNowMs] = useState(() => Date.now());
  const [error, setError] = useState<string | null>(null);

  const loadAll = async (selectId?: string) => {
    try {
      const [st, ss, q, ap] = await Promise.all([assistantClient.status(), assistantClient.listSessions(), assistantClient.listQueue(), assistantClient.listApprovals('pending')]);
      setStatus(st);
      setSessions(ss.sessions ?? []);
      setQueue(q.tasks ?? []);
      setApprovals(ap.approvals ?? []);
      const targetId = selectId || activeSession?.sessionId || ss.sessions?.[0]?.sessionId;
      if (targetId) {
        const det = await assistantClient.getSession(targetId).catch(() => null);
        setActiveSession(det?.session ?? null);
      } else {
        setActiveSession(null);
      }
      setError(null);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { loadAll(); }, [repoScope]);

  const hasActiveQueue = queue.some((t) => t.status === 'queued' || t.status === 'running');

  useEffect(() => {
    if (!hasActiveQueue) return;
    const t = window.setInterval(() => { loadAll(activeSession?.sessionId); }, 1500);
    return () => window.clearInterval(t);
  }, [hasActiveQueue, activeSession?.sessionId]);

  useEffect(() => {
    if (!busy && !hasActiveQueue) return;
    setNowMs(Date.now());
    const t = window.setInterval(() => setNowMs(Date.now()), 1000);
    return () => window.clearInterval(t);
  }, [busy, hasActiveQueue]);

  const ensureSession = async (): Promise<CopilotSession | null> => {
    if (activeSession) return activeSession;
    const res = await assistantClient.createSession({ title: 'New Copilot session', activeRepo: repoScope });
    setActiveSession(res.session);
    setSessions((prev) => [{ sessionId: res.session.sessionId, title: res.session.title, activeRepo: res.session.activeRepo, scopes: res.session.scopes, messageCount: 0, memoryCount: 0, createdAt: res.session.createdAt, updatedAt: res.session.updatedAt }, ...prev]);
    return res.session;
  };

  const newSession = () => {
    assistantClient.createSession({ title: 'New Copilot session', activeRepo: repoScope })
      .then((res) => { setActiveSession(res.session); loadAll(res.session.sessionId); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const selectSession = (id: string) => {
    assistantClient.getSession(id).then((res) => setActiveSession(res.session)).catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const deleteSession = (id: string) => {
    assistantClient.deleteSession(id)
      .then(() => { pushToast('Deleted session.'); loadAll(activeSession?.sessionId === id ? '' : activeSession?.sessionId); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const sendNow = async (override?: string) => {
    const text = (override ?? input).trim();
    if (!text || busy) return;
    setBusy(true);
    setBusyStartMs(Date.now());
    try {
      const sess = await ensureSession();
      if (!sess) return;
      if (!override) setInput('');
      const res = await assistantClient.chat({
        sessionId: sess.sessionId, message: text,
        scopes: sess.scopes, activeRepo: repoScope || sess.activeRepo || undefined,
      });
      if (res.error) pushToast(res.error);
      if (res.session) setActiveSession(res.session);
      await loadAll(sess.sessionId);
    } catch (err: unknown) {
      pushToast(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
      setBusyStartMs(null);
    }
  };

  const enqueue = async () => {
    const text = input.trim();
    if (!text) return;
    try {
      const sess = await ensureSession();
      const res = await assistantClient.enqueue({ title: text.slice(0, 60), prompt: text, itemKind: 'prompt', itemRef: {}, activeRepo: repoScope || sess?.activeRepo || undefined, sessionId: sess?.sessionId, runNow: true });
      setInput('');
      pushToast(`Queued task ${res.task.queueId}.`);
      await loadAll(res.sessionId);
    } catch (err: unknown) {
      pushToast(err instanceof Error ? err.message : String(err));
    }
  };

  const decide = (apr: CopilotApproval, approved: boolean) => {
    const reason = (decisionNotes[apr.approvalId] || '').trim();
    assistantClient.decideApproval(apr.approvalId, approved, reason)
      .then((res) => {
        pushToast(`${approved ? 'Approved' : 'Denied'}: ${apr.label}`);
        if (res.session && activeSession?.sessionId === res.session.sessionId) setActiveSession(res.session);
        loadAll(activeSession?.sessionId);
      })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const addMemory = async (text: string) => {
    try {
      const sess = await ensureSession();
      if (!sess) return;
      const res = await assistantClient.addMemory(sess.sessionId, text);
      setActiveSession(res.session);
      await loadAll(sess.sessionId);
    } catch (err: unknown) {
      pushToast(err instanceof Error ? err.message : String(err));
    }
  };

  const removeMemory = (memId: string) => {
    if (!activeSession) return;
    assistantClient.removeMemory(activeSession.sessionId, memId)
      .then((res) => { setActiveSession(res.session); loadAll(activeSession.sessionId); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const cancelTask = (id: string) => {
    assistantClient.cancelTask(id).then(() => { pushToast('Cancelled queued task.'); loadAll(activeSession?.sessionId); }).catch(() => undefined);
  };

  const retryTask = (id: string) => {
    assistantClient.retryTask(id).then(() => { pushToast(`Re-queued task ${id}.`); loadAll(activeSession?.sessionId); }).catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)));
  };

  const onConfigSaved = (cfg: CopilotConfig) => {
    setShowSettings(false);
    setStatus((prev) => prev ? { ...prev, config: cfg, model: cfg.model || prev.model } : prev);
    loadAll(activeSession?.sessionId);
  };

  const toggleSessionScope = async (key: string, checked: boolean) => {
    const nextScopes = { ...(activeSession?.scopes ?? status?.config?.defaultScopes ?? {}), [key]: checked };
    try {
      const res = activeSession
        ? await assistantClient.updateSession(activeSession.sessionId, { scopes: nextScopes })
        : await assistantClient.createSession({ title: 'New Copilot session', activeRepo: repoScope, scopes: nextScopes });
      setActiveSession(res.session);
    } catch (err: unknown) {
      pushToast(err instanceof Error ? err.message : String(err));
    }
  };

  if (loading) return <div class="panel"><Skeleton rows={6} /></div>;

  const activeSessionId = activeSession?.sessionId || '';
  const activeTask = queue.find((t) => t.sessionId === activeSessionId && (t.status === 'running' || t.status === 'queued'));
  const latestFailedTask = !activeTask ? queue.find((t) => t.sessionId === activeSessionId && t.status === 'failed') : undefined;
  const elapsedSec = (() => {
    const ref = activeTask?.startedAt ? Date.parse(activeTask.startedAt) : busyStartMs;
    return ref ? Math.max(0, Math.floor((nowMs - ref) / 1000)) : 0;
  })();

  const headerActions = (
    <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', alignItems: 'center' }}>
      {(busy || hasActiveQueue) && (
        <span class="badge tone-advisory" style={{ display: 'inline-flex', alignItems: 'center', gap: '6px' }}>
          <span class="pulse-dot" aria-hidden="true" />
          Working{elapsedSec > 0 ? ` · ${elapsedSec}s` : '…'}
        </span>
      )}
      <span class={`badge tone-${status?.available ? 'pass' : 'hold'}`}>
        {status?.available ? `Model: ${status.model}` : 'Offline'}
      </span>
      {approvals.length > 0 && <span class="badge tone-hold">{approvals.length} pending approval{approvals.length === 1 ? '' : 's'}</span>}
      <button type="button" class="btn sm" onClick={() => setShowSettings((v) => !v)}>
        {showSettings ? 'Hide settings' : 'Copilot settings'}
      </button>
    </div>
  );

  const msgs = activeSession?.messages ?? [];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
      {!repoScope ? (
        <PageHeader title="AI Copilot" question="Ask about posture, habits, findings, or queue approved governance tasks." actions={headerActions} />
      ) : (
        <div style={{ display: 'flex', justifyContent: 'flex-end' }}>{headerActions}</div>
      )}

      {error && <ErrorPanel message={error} onRetry={() => loadAll()} />}
      {showSettings && <CopilotSettingsPanel onSaved={onConfigSaved} />}

      {approvals.length > 0 && (
        <section class="panel" aria-label="Pending approval requests" style={{ borderColor: 'var(--hold)', background: 'var(--hold-wash)', marginBottom: 0 }}>
          <h2 class="panel-title" style={{ marginBottom: '8px', fontSize: '14px' }}>Pending approvals ({approvals.length})</h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {approvals.map((apr) => (
              <div key={apr.approvalId} style={{ padding: '10px 12px', background: 'var(--surface)', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', display: 'flex', flexWrap: 'wrap', gap: '10px', alignItems: 'center', justifyContent: 'space-between' }}>
                <div style={{ minWidth: '220px', flex: 1 }}>
                  <div style={{ display: 'flex', gap: '6px', alignItems: 'center', marginBottom: '3px' }}>
                    <span class={`badge tone-${apr.kind === 'access' ? 'advisory' : 'hold'}`}>{apr.kind === 'access' ? 'Access request' : 'Action request'}</span>
                    <strong style={{ fontSize: '13px' }}>{apr.label}</strong>
                  </div>
                  <div class="mono muted" style={{ fontSize: '11.5px' }}>{apr.action} {JSON.stringify(apr.params)}</div>
                </div>
                <div style={{ display: 'flex', gap: '6px', alignItems: 'center', flexWrap: 'wrap' }}>
                  <input class="input" aria-label={`Decision note for ${apr.label}`} placeholder="Optional note…" value={decisionNotes[apr.approvalId] || ''} onInput={(e) => setDecisionNotes((p) => ({ ...p, [apr.approvalId]: (e.target as HTMLInputElement).value }))} style={{ width: '140px', fontSize: '12px', padding: '4px 8px' }} />
                  <button type="button" class="btn sm primary" onClick={() => decide(apr, true)}>{apr.kind === 'access' ? 'Grant access' : 'Approve & run'}</button>
                  <button type="button" class="btn sm ghost" onClick={() => decide(apr, false)}>Deny</button>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '14px', alignItems: 'start' }}>
        <div style={{ flex: '1 1 260px', minWidth: 0, maxWidth: '100%' }}>
          <CopilotSideRail sessions={sessions} activeSessionId={activeSessionId} memory={activeSession?.memory ?? []} queue={queue} nowMs={nowMs} onNewSession={newSession} onSelectSession={selectSession} onDeleteSession={deleteSession} onAddMemory={addMemory} onRemoveMemory={removeMemory} onCancelTask={cancelTask} onRetryTask={retryTask} />
        </div>

        <div class="panel" style={{ flex: '3 1 340px', marginBottom: 0, display: 'flex', flexDirection: 'column', gap: '12px', minHeight: '460px', minWidth: 0, maxWidth: '100%' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '6px', borderBottom: '1px solid var(--rule)', paddingBottom: '8px' }}>
            <div>
              <strong style={{ fontSize: '14px' }}>{activeSession?.title || 'New Copilot session'}</strong>
              <span class="muted mono" style={{ fontSize: '11px', marginLeft: '8px' }}>{(activeSession?.memory ?? []).length} memory note{(activeSession?.memory ?? []).length === 1 ? '' : 's'}</span>
            </div>
            {!status?.available && (
              <a class="u-link" style={{ fontSize: '12px' }} href="/settings/providers">Connect LLM provider →</a>
            )}
          </div>
          <CopilotContextBar scopes={activeSession?.scopes ?? status?.config?.defaultScopes ?? {}} activeRepo={repoScope || activeSession?.activeRepo || undefined} onToggleScope={toggleSessionScope} />

          <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '10px', maxHeight: '48vh' }}>
            {msgs.length === 0 ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', padding: '8px 0' }}>
                <p class="muted" style={{ fontSize: '13px', margin: 0 }}>Start a conversation or send findings/collectors directly to the queue:</p>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                  {STARTERS.map((q) => (
                    <button key={q} type="button" class="btn sm ghost" disabled={busy || !status?.available} onClick={() => sendNow(q)}>{q}</button>
                  ))}
                </div>
              </div>
            ) : msgs.map((m) => (
              <div key={m.id} style={{ padding: '10px 12px', borderRadius: 'var(--r-sm)', border: '1px solid var(--rule)', background: m.role === 'user' ? 'var(--surface-2)' : 'transparent' }}>
                <div class="muted" style={{ fontSize: '10.5px', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '4px' }}>
                  {m.role === 'user' ? 'You' : 'AI Copilot'}{m.meta ? ` · ${m.meta}` : ''}
                </div>
                <div style={{ fontSize: '13.5px', whiteSpace: 'pre-wrap', lineHeight: 1.5 }}>{m.content}</div>
                {(m.attachments ?? []).length > 0 && (
                  <div style={{ marginTop: '6px', display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
                    {m.attachments!.map((att, i) => <span key={i} class="badge tone-advisory mono" style={{ fontSize: '10.5px' }}>Attached: {String(att.kind || 'item')}</span>)}
                  </div>
                )}
              </div>
            ))}
            {(busy || activeTask) && (
              <div role="status" aria-live="polite" style={{ padding: '10px 12px', borderRadius: 'var(--r-sm)', border: '1px solid var(--advisory)', borderLeft: '3px solid var(--advisory)', background: 'var(--surface-2)', display: 'flex', flexDirection: 'column', gap: '4px' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '8px', flexWrap: 'wrap' }}>
                  <div style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', fontSize: '13px', fontWeight: 500 }}>
                    <span class="pulse-dot" aria-hidden="true" />
                    <span>{activeTask ? (activeTask.stageLabel || 'Running queued task…') : `Waiting for ${status?.model || 'LLM'}…`}</span>
                  </div>
                  <span class="mono muted" style={{ fontSize: '11.5px' }}>
                    {activeTask?.model || status?.model || ''}{elapsedSec >= 0 ? ` · ${elapsedSec}s elapsed` : ''}
                  </span>
                </div>
                <div class="muted" style={{ fontSize: '11.5px' }}>
                  Heavy prompts or cold local model loads can take 30–120s. You can keep browsing — results save automatically to this session.
                </div>
              </div>
            )}
            {latestFailedTask && (
              <div style={{ padding: '8px 12px', borderRadius: 'var(--r-sm)', border: '1px solid var(--rule)', borderLeft: '3px solid var(--block)', background: 'var(--surface-2)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '8px', flexWrap: 'wrap' }}>
                <span class="sec-ink" style={{ fontSize: '12px' }}>Task failed: {latestFailedTask.error || 'Unknown error'}</span>
                <button type="button" class="btn sm" onClick={() => retryTask(latestFailedTask.queueId)}>Retry task</button>
              </div>
            )}
          </div>

          <form onSubmit={(e) => { e.preventDefault(); sendNow(); }} style={{ display: 'flex', flexDirection: 'column', gap: '8px', borderTop: '1px solid var(--rule)', paddingTop: '10px' }}>
            <textarea
              class="textarea"
              aria-label="Message AI Copilot"
              rows={2}
              placeholder={status?.available ? 'Ask a question, give instructions, or queue a task…' : 'LLM provider offline — you can still queue tasks or edit settings…'}
              value={input}
              onInput={(e) => setInput((e.target as HTMLTextAreaElement).value)}
              onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendNow(); } }}
            />
            <div style={{ display: 'flex', gap: '8px', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap' }}>
              <span class="muted" style={{ fontSize: '11.5px' }}>Actions &amp; extra context access always wait for your approval.</span>
              <div style={{ display: 'flex', gap: '8px' }}>
                <button type="button" class="btn sm" disabled={!input.trim()} onClick={enqueue}>Add to queue</button>
                <button type="submit" class="btn sm primary" disabled={busy || !status?.available || !input.trim()}>{busy ? 'Sending…' : 'Send now'}</button>
              </div>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}
