import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { apiClient } from '../api/client';
import { PageHeader } from '../components/AppShell';
import { ErrorPanel, Skeleton } from '../components/Widgets';
import { formatScore } from '../lib/format';
import { habitDisplayState } from '../lib/policy-helpers';

interface HabitEntry {
  habitId: string;
  title: string;
  description?: string;
  url?: string;
  needsOperationalData?: boolean;
  criteriaCount?: number;
  repos: Record<string, number | null>;
}

export function HabitsPage({ habitId }: { habitId?: string }): JSX.Element {
  const [habits, setHabits] = useState<HabitEntry[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiClient.habits()
      .then((res) => setHabits(res.habits ?? []))
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  }, []);

  if (error) return (<><PageHeader title="Agent Habits" question="How well do my repos practise the seven habits?" /><ErrorPanel message={error} /></>);
  if (!habits) return (<><PageHeader title="Agent Habits" question="How well do my repos practise the seven habits?" /><div class="panel"><Skeleton rows={5} /></div></>);

  const repoNames = Array.from(new Set(habits.flatMap((h) => Object.keys(h.repos ?? {})))).sort();
  const visible = habitId ? habits.filter((h) => h.habitId === habitId) : habits;

  return (
    <>
      <PageHeader
        title="Agent Habits"
        question="How well do my repos practise the seven habits?"
        actions={
          <a class="btn ghost" href="https://agent-habits.github.io" target="_blank" rel="noreferrer">
            agent-habits.github.io ↗
          </a>
        }
      />
      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
        {visible.map((h) => {
          const st = habitDisplayState(h);
          return (
            <div key={h.habitId} class="panel" style={{ marginBottom: 0 }}>
              <div class="panel-hdr">
                <div>
                  <a class="u-link" style={{ fontSize: '16px', fontWeight: 600 }} href={`/habits/${encodeURIComponent(h.habitId)}`}>{h.title}</a>
                  {h.description && <p class="sec-ink" style={{ margin: '4px 0 0', fontSize: '13px' }}>{h.description}</p>}
                </div>
                <span class={`badge tone-${st.tone}`}>{st.label}</span>
              </div>
              {h.needsOperationalData ? (
                <p class="muted" style={{ margin: 0, fontSize: '13px' }}>
                  Repository-only checks cannot fully verify this habit. Connect operational telemetry under <a class="u-link" href="/settings/integrations">Settings → Integrations</a>.
                </p>
              ) : repoNames.length > 0 ? (
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                  {repoNames.map((rn) => (
                    <span key={rn} class="badge tone-neutral">
                      <span>{rn}:</span>
                      <span class="num">{formatScore(h.repos?.[rn] ?? null)}</span>
                    </span>
                  ))}
                </div>
              ) : (
                <p class="muted" style={{ margin: 0, fontSize: '13px' }}>Add a repository to evaluate this habit.</p>
              )}
            </div>
          );
        })}
      </div>
    </>
  );
}
