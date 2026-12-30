import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { apiClient } from '../api/client';
import type { HabitDetailEntry } from '../api/types';
import { PageHeader } from '../components/AppShell';
import { HabitDetailCard } from '../components/HabitDetailCard';
import { ErrorPanel, Skeleton } from '../components/Widgets';
import { habitDisplayState } from '../lib/policy-helpers';

export function HabitsPage({ habitId, repoScope }: { habitId?: string; repoScope?: string }): JSX.Element {
  const [habits, setHabits] = useState<HabitDetailEntry[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [expanded, setExpanded] = useState<Record<string, boolean>>({});

  useEffect(() => {
    setHabits(null);
    setError(null);
    const req = repoScope ? apiClient.repoHabits(repoScope) : apiClient.habits();
    req
      .then((res) => {
        const list = res.habits ?? [];
        setHabits(list);
        const init: Record<string, boolean> = {};
        for (const h of list) {
          if (habitId && h.habitId === habitId) init[h.habitId] = true;
          else if (repoScope && habitDisplayState(h).label === 'Needs work') init[h.habitId] = true;
        }
        setExpanded(init);
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : String(err)));
  }, [repoScope, habitId]);

  if (error) return (<>{!repoScope && <PageHeader title="Agent Habits" question="How well do my repos practise the seven habits?" />}<ErrorPanel message={error} /></>);
  if (!habits) return (<>{!repoScope && <PageHeader title="Agent Habits" question="How well do my repos practise the seven habits?" />}<div class="panel"><Skeleton rows={5} /></div></>);

  const repoNames = Array.from(new Set(habits.flatMap((h) => Object.keys(h.repos ?? {})))).sort();
  const visible = habitId ? habits.filter((h) => h.habitId === habitId) : habits;
  const practicedCnt = visible.filter((h) => habitDisplayState(h).label === 'Practiced').length;
  const needsWorkCnt = visible.filter((h) => habitDisplayState(h).label === 'Needs work').length;
  const totalFindings = visible.reduce((acc, h) => acc + (h.findingsCount ?? 0), 0);
  const allOpen = visible.length > 0 && visible.every((h) => expanded[h.habitId]);

  const toggleAll = () => {
    const next: Record<string, boolean> = {};
    for (const h of visible) next[h.habitId] = !allOpen;
    setExpanded(next);
  };

  const content = (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
      <div class="panel" style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '10px', padding: '10px 14px', marginBottom: 0 }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px', alignItems: 'center', fontSize: '13px' }}>
          <span class="badge tone-pass">{practicedCnt} practiced</span>
          <span class="badge tone-hold">{needsWorkCnt} need{needsWorkCnt === 1 ? 's' : ''} work</span>
          <span class="muted">{totalFindings} open habit finding{totalFindings === 1 ? '' : 's'}</span>
          {!repoScope && repoNames.length > 0 && <span class="muted">· across {repoNames.length} tracked repos</span>}
        </div>
        {visible.length > 1 && (
          <button type="button" class="btn sm ghost" onClick={toggleAll}>
            {allOpen ? 'Collapse all' : 'Expand all details'}
          </button>
        )}
      </div>

      {visible.map((h) => (
        <HabitDetailCard
          key={h.habitId}
          habit={h}
          repoScope={repoScope}
          repoNames={repoNames}
          expanded={Boolean(expanded[h.habitId])}
          onToggleExpand={() => setExpanded((prev) => ({ ...prev, [h.habitId]: !prev[h.habitId] }))}
        />
      ))}
    </div>
  );

  if (repoScope) return content;
  return (
    <>
      <PageHeader
        title={habitId && visible[0] ? visible[0].title : 'Agent Habits'}
        question={habitId ? 'Criteria, evidence, gaps, and findings for this habit' : 'How well do my repos practise the seven habits — and why?'}
        actions={
          <>
            {habitId && <a class="btn ghost" href="/habits">← All 7 habits</a>}
            <a class="btn ghost" href="https://agent-habits.github.io" target="_blank" rel="noreferrer">agent-habits.github.io ↗</a>
          </>
        }
      />
      {content}
    </>
  );
}
