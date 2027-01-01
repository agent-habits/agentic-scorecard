import type { JSX } from 'preact';
import { useState } from 'preact/hooks';
import { assistantClient, buildSendToCopilotPayload } from '../api/assistant-client';
import { platformClient, type FindingCollector, type FindingCollectorMember } from '../api/platform-client';
import { SeverityBadge, StatusBadge } from './Badges';
import { GuidanceBrief } from './GuidanceBrief';
import { pushToast } from './Overlays';
import { formatDelta } from '../lib/format';
import { effortTone, formatEffortTier, formatValueBand, valueTone } from '../lib/findings-helpers';

export function FindingsCollectorsView({
  collectors,
  repoScope,
  compact = false,
  onInspectMember,
  onMutated,
}: {
  collectors: FindingCollector[];
  repoScope?: string;
  compact?: boolean;
  onInspectMember: (member: FindingCollectorMember) => void;
  onMutated?: () => void;
}): JSX.Element {
  const [expanded, setExpanded] = useState<Record<string, boolean>>({});
  const [labelDrafts, setLabelDrafts] = useState<Record<string, string>>({});
  const [busyId, setBusyId] = useState<string | null>(null);

  const toggle = (cid: string) => setExpanded((prev) => ({ ...prev, [cid]: !prev[cid] }));

  const runColAction = (col: FindingCollector, action: string, applyToMembers: boolean) => {
    setBusyId(col.collectorId);
    platformClient
      .collectorAction(col.collectorId, {
        action,
        reason: `Collector ${action} (${col.memberCount} member finding${col.memberCount === 1 ? '' : 's'})`,
        applyToMembers,
        memberIds: col.findingIds,
      })
      .then((res) => {
        pushToast(`Collector updated (${action})${applyToMembers ? ` · ${res.membersUpdated} findings updated` : ''}.`);
        onMutated?.();
      })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusyId(null));
  };

  const addColLabel = (col: FindingCollector) => {
    const raw = (labelDrafts[col.collectorId] || '').trim();
    if (!raw) return;
    setBusyId(col.collectorId);
    platformClient
      .collectorAction(col.collectorId, { addLabels: [raw], applyToMembers: true, memberIds: col.findingIds })
      .then((res) => {
        setLabelDrafts((prev) => ({ ...prev, [col.collectorId]: '' }));
        pushToast(`Added label "${raw}" to collector & ${res.membersUpdated} finding(s).`);
        onMutated?.();
      })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusyId(null));
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: compact ? '6px' : '10px' }}>
      {collectors.map((col, idx) => {
        const isOpen = Boolean(expanded[col.collectorId]);
        const isBusy = busyId === col.collectorId;
        return (
          <div
            key={col.collectorId}
            class="panel"
            style={{ marginBottom: 0, padding: compact ? '9px 11px' : '11px 14px', borderColor: isOpen ? 'var(--accent)' : undefined }}
          >
            <div style={{ display: 'grid', gridTemplateColumns: compact ? '26px minmax(0, 1fr) auto' : '24px minmax(0, 1fr) auto', gap: '10px', alignItems: 'flex-start' }}>
              <button
                type="button"
                aria-expanded={isOpen}
                aria-label={isOpen ? `Collapse ${col.title}` : `Expand ${col.title}`}
                onClick={() => toggle(col.collectorId)}
                style={{ background: 'var(--bg-2)', border: '1px solid var(--border)', borderRadius: '4px', width: '24px', height: '24px', cursor: 'pointer', color: 'var(--ink-2)', fontSize: '11px', lineHeight: 1, padding: 0, marginTop: '2px' }}
              >
                {compact ? (isOpen ? '▾' : `${idx + 1}`) : (isOpen ? '▾' : '▸')}
              </button>

              <div style={{ minWidth: 0 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                  <SeverityBadge severity={col.maxSeverity} />
                  <button
                    type="button"
                    onClick={() => toggle(col.collectorId)}
                    style={{ background: 'transparent', border: 'none', padding: 0, color: 'var(--ink)', fontWeight: 600, fontSize: compact ? '13px' : '13.5px', cursor: 'pointer', textAlign: 'left' }}
                  >
                    {col.title}
                  </button>
                  <span class="badge tone-advisory" style={{ fontSize: '10.5px', padding: '1px 6px' }} title={`Collector ${col.collectorId}`}>
                    {col.memberCount} finding{col.memberCount === 1 ? '' : 's'}
                  </span>
                  {col.repoCount > 1 && !repoScope && (
                    <span class="badge tone-neutral" style={{ fontSize: '10.5px', padding: '1px 6px' }}>
                      {col.repoCount} repos
                    </span>
                  )}
                  {col.criteriaCount > 1 && (
                    <span class="badge tone-neutral" style={{ fontSize: '10.5px', padding: '1px 6px' }}>
                      {col.criteriaCount} criteria
                    </span>
                  )}
                  {col.resolvedCount > 0 && (
                    <span class="badge tone-pass" style={{ fontSize: '10.5px', padding: '1px 6px' }}>
                      {col.resolvedCount} resolved
                    </span>
                  )}
                  {col.status !== 'open' && <StatusBadge status={col.status} />}
                  {col.labels.slice(0, 4).map((lb) => (
                    <span key={lb} class="mono" style={{ fontSize: '10px', padding: '1px 5px', borderRadius: '3px', background: 'var(--bg-2)', border: '1px solid var(--border)', color: 'var(--ink-2)' }}>
                      #{lb}
                    </span>
                  ))}
                </div>

                <div class="muted" style={{ fontSize: '12px', marginTop: '3px', lineHeight: 1.35 }}>
                  {col.leverageNote}
                  {col.mode === 'by_action' && col.actionGroupTitle ? ` · Area: ${col.actionGroupTitle}` : ''}
                  {col.mode === 'by_rule' && col.actionGroupTitle ? ` · ${col.actionGroupTitle}${col.actionSubTitle ? ` › ${col.actionSubTitle}` : ''}` : ''}
                </div>
                {col.mode === 'by_action_area' && (col.subActions?.length ?? 0) > 0 && (
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px', marginTop: '5px' }}>
                    {col.subActions!.slice(0, 6).map((sa) => (
                      <span key={sa.id} class="badge tone-neutral" style={{ fontSize: '10px', padding: '1px 6px' }} title={sa.id}>
                        {sa.title} ({sa.count})
                      </span>
                    ))}
                    {col.subActions!.length > 6 && (
                      <span class="muted" style={{ fontSize: '10px', alignSelf: 'center' }}>+{col.subActions!.length - 6} more</span>
                    )}
                  </div>
                )}
              </div>

              <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'nowrap', justifyContent: 'flex-end' }}>
                <span class={`badge tone-${valueTone(col.valueBand)}`} style={{ whiteSpace: 'nowrap' }}>
                  {col.valueLabel || formatValueBand(col.valueBand)}
                </span>
                <span class="num muted" style={{ fontSize: '11px', whiteSpace: 'nowrap' }} title="Compound reward-to-effort ROI score">
                  ROI {col.compoundRoiScore.toFixed(1)}×
                </span>
                <span class={`badge tone-${effortTone(col.effortTier)}`} style={{ whiteSpace: 'nowrap' }}>
                  {col.effortLabel || formatEffortTier(col.effortTier)}
                </span>
                <span class="num" style={{ fontSize: '11.5px', whiteSpace: 'nowrap', minWidth: '58px', textAlign: 'right' }} title="Overlap-damped combined score gain">
                  {formatDelta(col.combinedEstimatedGain)}
                </span>
                <button type="button" class="btn sm ghost" style={{ padding: '2px 7px', fontSize: '11px' }} onClick={() => toggle(col.collectorId)}>
                  {isOpen ? 'Hide' : `Details`}
                </button>
              </div>
            </div>

            {isOpen && (
              <div style={{ marginTop: '10px', paddingTop: '10px', borderTop: '1px solid var(--border)' }}>
                {!compact && (
                  <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '8px', marginBottom: '8px' }}>
                    <span class="mono muted" style={{ fontSize: '11px' }}>
                      Collector {col.collectorId} · {col.actionSummary}
                    </span>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                      <input
                        class="input"
                        style={{ height: '26px', width: '130px', fontSize: '11.5px', padding: '2px 6px' }}
                        placeholder="Add label..."
                        value={labelDrafts[col.collectorId] || ''}
                        onInput={(e) => setLabelDrafts((p) => ({ ...p, [col.collectorId]: (e.target as HTMLInputElement).value }))}
                        onKeyDown={(e) => { if (e.key === 'Enter') addColLabel(col); }}
                      />
                      <button type="button" class="btn sm ghost" disabled={isBusy} onClick={() => addColLabel(col)}>Tag all</button>
                      <button type="button" class="btn sm ghost" disabled={isBusy} onClick={() => assistantClient.enqueue(buildSendToCopilotPayload('collector', col as unknown as Record<string, unknown>)).then((r) => pushToast(`Sent to AI Copilot queue (${r.task.queueId}).`)).catch((e: unknown) => pushToast(e instanceof Error ? e.message : String(e)))}>Send to Copilot</button>
                      <button type="button" class="btn sm ghost" disabled={isBusy} onClick={() => runColAction(col, 'hide', true)}>Hide all</button>
                      <button type="button" class="btn sm ghost" disabled={isBusy} onClick={() => runColAction(col, 'dismiss', true)}>Dismiss all</button>
                    </div>
                  </div>
                )}

                <GuidanceBrief guidance={col.guidance} compact />

                <div class="table-wrap" tabIndex={0} role="region" aria-label={`Findings inside ${col.title}`} style={{ overflowX: 'auto' }}>
                  <table class="data-table" style={{ fontSize: '12px' }}>
                    <thead>
                      <tr>
                        {!repoScope && <th>Repo</th>}
                        <th>Component / Path</th>
                        <th>Criterion &amp; Rank</th>
                        <th>Status / Labels</th>
                        <th>Specific detail</th>
                        <th style={{ textAlign: 'right' }}>Gain</th>
                        <th style={{ width: '124px' }}>Action</th>
                      </tr>
                    </thead>
                    <tbody>
                      {col.members.map((m) => (
                        <tr key={m.id}>
                          {!repoScope && <td class="mono muted" style={{ whiteSpace: 'nowrap', fontSize: '11px' }}>{m.repo}</td>}
                          <td style={{ maxWidth: '170px' }}>
                            <div class="mono" style={{ fontSize: '11px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={m.path || m.component}>
                              {m.file || m.path || m.component || '(repo-wide)'}
                            </div>
                            {m.movedFromPath && (
                              <span class="badge tone-advisory" style={{ fontSize: '9.5px', padding: '0 4px', marginTop: '2px' }} title={`Tracked across move from ${m.movedFromPath}`}>
                                Moved
                              </span>
                            )}
                          </td>
                          <td style={{ whiteSpace: 'nowrap' }}>
                            <div class="mono" style={{ fontSize: '11px' }}>{m.criterionId || m.ruleId}</div>
                            <div class="muted num" style={{ fontSize: '10.5px' }}>
                              {m.criterionScore != null ? `${m.criterionScore.toFixed(2)}/10` : '—'}
                              {m.criterionRank != null && m.criterionTotal ? ` · #${m.criterionRank}/${m.criterionTotal}` : ''}
                            </div>
                          </td>
                          <td>
                            <div style={{ display: 'flex', gap: '3px', flexWrap: 'wrap', alignItems: 'center' }}>
                              <StatusBadge status={m.status} />
                              {m.labels.slice(0, 2).map((lb) => (
                                <span key={lb} class="mono" style={{ fontSize: '9.5px', padding: '0 4px', borderRadius: '3px', background: 'var(--bg-2)', border: '1px solid var(--border)' }}>
                                  #{lb}
                                </span>
                              ))}
                            </div>
                          </td>
                          <td class="sec-ink" style={{ maxWidth: '280px' }}>{m.whatWeFound}</td>
                          <td class="num" style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>{formatDelta(m.estimatedGain)}</td>
                          <td style={{ whiteSpace: 'nowrap' }}>
                            <div style={{ display: 'flex', gap: '4px', alignItems: 'center' }}>
                              <button type="button" class="btn sm ghost" style={{ padding: '2px 6px', fontSize: '11px' }} onClick={() => onInspectMember(m)}>
                                Open
                              </button>
                              <button
                                type="button"
                                class="btn sm ghost"
                                style={{ padding: '2px 6px', fontSize: '11px' }}
                                title={`Send only ${m.repo} finding to AI Copilot`}
                                onClick={() => assistantClient.enqueue(buildSendToCopilotPayload('finding', m as unknown as Record<string, unknown>)).then((r) => pushToast(`Queued single finding for Copilot (${r.task.queueId}) — open AI Copilot to track live progress.`)).catch((e: unknown) => pushToast(e instanceof Error ? e.message : String(e)))}
                              >
                                Copilot
                              </button>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
