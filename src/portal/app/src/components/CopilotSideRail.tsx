import type { JSX } from 'preact';
import { useState } from 'preact/hooks';
import type { CopilotMemoryItem, CopilotQueueTask, CopilotSessionSummary } from '../api/assistant-client';

function taskTone(status: string): string {
  if (status === 'completed') return 'pass';
  if (status === 'awaiting_approval') return 'hold';
  if (status === 'failed') return 'block';
  if (status === 'running' || status === 'queued') return 'advisory';
  return 'neutral';
}

export function CopilotSideRail({
  sessions,
  activeSessionId,
  memory,
  queue,
  nowMs,
  onNewSession,
  onSelectSession,
  onDeleteSession,
  onAddMemory,
  onRemoveMemory,
  onCancelTask,
  onRetryTask,
}: {
  sessions: CopilotSessionSummary[];
  activeSessionId: string;
  memory: CopilotMemoryItem[];
  queue: CopilotQueueTask[];
  nowMs?: number;
  onNewSession: () => void;
  onSelectSession: (id: string) => void;
  onDeleteSession: (id: string) => void;
  onAddMemory: (text: string) => void;
  onRemoveMemory: (id: string) => void;
  onCancelTask: (id: string) => void;
  onRetryTask?: (id: string) => void;
}): JSX.Element {
  const [memDraft, setMemDraft] = useState('');
  const [railTab, setRailTab] = useState<'sessions' | 'memory' | 'queue'>('sessions');
  const hasActive = queue.some((t) => t.status === 'running' || t.status === 'queued');

  const submitMem = (e: Event) => {
    e.preventDefault();
    const clean = memDraft.trim();
    if (!clean) return;
    onAddMemory(clean);
    setMemDraft('');
  };

  return (
    <aside class="panel" style={{ marginBottom: 0, padding: '10px', display: 'flex', flexDirection: 'column', gap: '10px', minWidth: 0 }}>
      <div style={{ display: 'flex', gap: '4px', borderBottom: '1px solid var(--rule)', paddingBottom: '8px' }} role="tablist" aria-label="Copilot workspace panels">
        {([
          ['sessions', `Sessions (${sessions.length})`],
          ['memory', `Memory (${memory.length})`],
          ['queue', `Queue (${queue.length})`],
        ] as const).map(([k, label]) => (
          <button
            key={k}
            type="button"
            role="tab"
            aria-selected={railTab === k}
            class={`btn sm ${railTab === k ? 'primary' : 'ghost'}`}
            style={{ flex: 1, justifyContent: 'center', padding: '4px 6px', fontSize: '11px' }}
            onClick={() => setRailTab(k)}
          >
            {k === 'queue' && hasActive && <span class="pulse-dot" style={{ width: '6px', height: '6px', marginRight: '4px' }} aria-hidden="true" />}
            {label}
          </button>
        ))}
      </div>

      {railTab === 'sessions' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
          <button type="button" class="btn sm primary" style={{ width: '100%', justifyContent: 'center' }} onClick={onNewSession}>+ New session</button>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', maxHeight: '420px', overflowY: 'auto' }}>
            {sessions.length === 0 ? (
              <p class="muted" style={{ fontSize: '12px', margin: '8px 0' }}>No sessions yet.</p>
            ) : sessions.map((s) => {
              const active = s.sessionId === activeSessionId;
              return (
                <div
                  key={s.sessionId}
                  style={{
                    display: 'flex', alignItems: 'center', gap: '4px', padding: '6px 8px',
                    borderRadius: 'var(--r-sm)', border: `1px solid ${active ? 'var(--seal)' : 'var(--rule)'}`,
                    background: active ? 'var(--seal-wash)' : 'var(--surface-2)',
                  }}
                >
                  <button
                    type="button"
                    style={{ flex: 1, textAlign: 'left', background: 'transparent', border: 'none', padding: 0, cursor: 'pointer', color: 'var(--ink)', minWidth: 0 }}
                    onClick={() => onSelectSession(s.sessionId)}
                  >
                    <div style={{ fontSize: '12.5px', fontWeight: active ? 600 : 400, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{s.title}</div>
                    <div class="muted mono" style={{ fontSize: '10.5px' }}>
                      {s.messageCount} msg{s.memoryCount ? ` · ${s.memoryCount} mem` : ''}{s.activeRepo ? ` · ${s.activeRepo}` : ''}
                    </div>
                  </button>
                  <button type="button" class="btn sm ghost" aria-label={`Delete session ${s.title}`} style={{ padding: '1px 5px', border: 'none' }} onClick={() => onDeleteSession(s.sessionId)}>×</button>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {railTab === 'memory' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <p class="muted" style={{ fontSize: '11.5px', margin: 0 }}>Notes saved here are injected into every Copilot turn in this session.</p>
          <form onSubmit={submitMem} style={{ display: 'flex', gap: '6px' }}>
            <input class="input" aria-label="Add session memory note" placeholder="Remember preference or constraint…" value={memDraft} onInput={(e) => setMemDraft((e.target as HTMLInputElement).value)} style={{ flex: 1, minWidth: 0, fontSize: '12px', padding: '4px 8px' }} />
            <button type="submit" class="btn sm primary" disabled={!activeSessionId || !memDraft.trim()}>Save</button>
          </form>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', maxHeight: '360px', overflowY: 'auto' }}>
            {memory.length === 0 ? (
              <p class="muted" style={{ fontSize: '12px', margin: '6px 0' }}>No memory notes in this session.</p>
            ) : memory.map((m) => (
              <div key={m.id} style={{ display: 'flex', gap: '6px', alignItems: 'flex-start', padding: '6px 8px', background: 'var(--surface-2)', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', fontSize: '12px' }}>
                <span style={{ flex: 1, lineHeight: 1.4 }}>{m.text}</span>
                <button type="button" class="btn sm ghost" aria-label="Remove memory note" style={{ padding: '0 4px', border: 'none' }} onClick={() => onRemoveMemory(m.id)}>×</button>
              </div>
            ))}
          </div>
        </div>
      )}

      {railTab === 'queue' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', maxHeight: '440px', overflowY: 'auto' }}>
          {queue.length === 0 ? (
            <p class="muted" style={{ fontSize: '12px', margin: '6px 0' }}>Queue empty. Send findings, collectors, or prompts to run them sequentially.</p>
          ) : queue.map((t) => (
            <div key={t.queueId} style={{ padding: '7px 8px', background: 'var(--surface-2)', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', display: 'flex', flexDirection: 'column', gap: '4px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '4px' }}>
                <span class={`badge tone-${taskTone(t.status)}`} style={{ fontSize: '10px', padding: '1px 5px' }}>{t.status.replace('_', ' ')}</span>
                <span class="mono muted" style={{ fontSize: '10px' }}>{t.itemKind}</span>
              </div>
              <button type="button" style={{ textAlign: 'left', background: 'transparent', border: 'none', padding: 0, cursor: 'pointer', color: 'var(--ink)', fontSize: '12px', fontWeight: 500 }} onClick={() => onSelectSession(t.sessionId)}>
                {t.title}
              </button>
              {(t.status === 'running' || t.status === 'queued') && (
                <div class="muted mono" style={{ fontSize: '10.5px', display: 'flex', alignItems: 'center', gap: '5px' }}>
                  <span class="pulse-dot" style={{ width: '6px', height: '6px' }} aria-hidden="true" />
                  <span>{t.stageLabel || t.status}{t.startedAt && nowMs ? ` · ${Math.max(0, Math.floor((nowMs - Date.parse(t.startedAt)) / 1000))}s` : ''}</span>
                </div>
              )}
              {t.error && <div style={{ fontSize: '11px', color: 'var(--block)' }}>{t.error}</div>}
              <div style={{ display: 'flex', gap: '6px' }}>
                {(t.status === 'queued' || t.status === 'awaiting_approval') && (
                  <button type="button" class="btn sm ghost" style={{ fontSize: '10.5px', padding: '1px 6px' }} onClick={() => onCancelTask(t.queueId)}>Cancel</button>
                )}
                {(t.status === 'failed' || t.status === 'cancelled') && onRetryTask && (
                  <button type="button" class="btn sm" style={{ fontSize: '10.5px', padding: '1px 6px' }} onClick={() => onRetryTask(t.queueId)}>Retry</button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </aside>
  );
}
