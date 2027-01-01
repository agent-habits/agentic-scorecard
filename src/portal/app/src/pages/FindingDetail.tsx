import type { JSX } from 'preact';
import { useState } from 'preact/hooks';
import { apiClient } from '../api/client';
import { assistantClient, buildSendToCopilotPayload } from '../api/assistant-client';
import { platformClient } from '../api/platform-client';
import type { Finding } from '../api/types';
import { SeverityBadge, StatusBadge } from '../components/Badges';
import { GuidanceBrief } from '../components/GuidanceBrief';
import { CopyCommand, pushToast } from '../components/Overlays';
import { DiffView } from '../components/Widgets';
import { formatDelta, formatScore } from '../lib/format';
import { effortTone, formatEffortTier, formatFindingType, formatValueBand, getTypeSpecificActions, valueTone } from '../lib/findings-helpers';

const REASON_OPTIONAL_ACTIONS = new Set(['hide', 'resolve', 'reopen']);

export function FindingDetailBody({
  finding,
  onMutated,
}: {
  finding: Finding;
  onMutated: () => void;
}): JSX.Element {
  const [reason, setReason] = useState('');
  const [pendingAction, setPendingAction] = useState<string | null>(null);
  const [labelInput, setLabelInput] = useState('');
  const [diffText, setDiffText] = useState<string | null>(null);
  const [issuePreview, setIssuePreview] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const actions = getTypeSpecificActions(finding);
  const labels = finding.labels ?? [];

  const runTriage = (action: string, reasonText: string) => {
    const clean = reasonText.trim();
    if (!REASON_OPTIONAL_ACTIONS.has(action) && !clean) {
      pushToast('Please provide a reason for this triage decision.');
      return;
    }
    setBusy(true);
    apiClient
      .findingAction(finding.id, action, clean)
      .then(() => {
        pushToast(`Updated ${finding.id} -> ${action.replace('_', ' ')}.`);
        setPendingAction(null);
        setReason('');
        onMutated();
      })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const addLabel = () => {
    const raw = labelInput.trim();
    if (!raw) return;
    setBusy(true);
    platformClient
      .updateFindingLabels(finding.id, { add: [raw] })
      .then(() => { setLabelInput(''); pushToast(`Added label #${raw}.`); onMutated(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const removeLabel = (lb: string) => {
    setBusy(true);
    platformClient
      .updateFindingLabels(finding.id, { remove: [lb] })
      .then(() => { pushToast(`Removed label #${lb}.`); onMutated(); })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const previewConfigFix = () => {
    setBusy(true);
    const updates = finding.type === 'structural_lint' ? { maxFileLines: 450 } : { excludePaths: finding.path ? [`${finding.path}/**`] : [] };
    apiClient.previewRepoConfig(finding.repo, updates)
      .then((res) => setDiffText(res.diff || 'No config diff produced.'))
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const draftIssue = () => {
    setBusy(true);
    apiClient.exportFindings('issues', [finding.id])
      .then((res) => setIssuePreview(JSON.stringify(res.payload, null, 2)))
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
      <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '6px' }}>
        <SeverityBadge severity={finding.severity} />
        <StatusBadge status={finding.status} />
        <span class="badge tone-neutral">{formatFindingType(finding.type)}</span>
        <span class={`badge tone-${effortTone(finding.effortTier)}`}>{finding.effortLabel || formatEffortTier(finding.effortTier, finding.effort)}</span>
        <span class={`badge tone-${valueTone(finding.valueBand)}`} title={finding.valueRationale || ''}>{finding.valueLabel || formatValueBand(finding.valueBand)}</span>
        {finding.actionGroupTitle && (
          <span class="badge tone-advisory" title={finding.actionSummary || ''}>
            {finding.actionGroupTitle}{finding.actionSubTitle ? ` › ${finding.actionSubTitle}` : ''}
          </span>
        )}
        <span class="num muted" style={{ fontSize: '12px' }}>
          {finding.roiScore != null ? `ROI ${finding.roiScore.toFixed(1)}× · ` : ''}
          {finding.scoreDelta ? `Δ +${finding.scoreDelta.toFixed(2)} · ` : ''}Est. gain {formatDelta(finding.estimatedGain)}
        </span>
      </div>

      <div>
        <h3 style={{ margin: '0 0 4px', fontFamily: 'var(--font-serif)', fontSize: '18px' }}>{finding.plainSummary?.headline || finding.title}</h3>
        <div class="muted mono" style={{ fontSize: '11.5px', lineHeight: 1.5 }}>
          {finding.id}
          {finding.contentHash ? ` · hash:${finding.contentHash}` : ''}
          {` · ${finding.repo} · ${finding.criterionId || finding.ruleId}`}
          {finding.disciplineTitle ? ` · ${finding.disciplineTitle}` : ''}
          {finding.domainTitle ? ` / ${finding.domainTitle}` : ''}
          {finding.component ? ` · comp:${finding.component}` : ''}
          {finding.file || finding.path ? ` · ${finding.file || finding.path}` : ''}
        </div>
        <div class="num sec-ink" style={{ marginTop: '6px', fontSize: '12.5px', display: 'flex', flexWrap: 'wrap', gap: '10px', alignItems: 'center' }}>
          {finding.score !== null && finding.score !== undefined && <span>Current {formatScore(finding.score)} → Target {formatScore(finding.targetScore)}</span>}
          {finding.criterionRank != null && finding.criterionTotal && (
            <span class="badge tone-neutral" style={{ fontSize: '11px' }}>Criterion rank #{finding.criterionRank} of {finding.criterionTotal}</span>
          )}
          <span class="badge tone-neutral" style={{ fontSize: '11px' }}>
            {finding.appliesToScope === 'not_applicable' ? 'Not applicable to scope' : 'Applicable'}
          </span>
          {finding.movedFromPath && <span class="badge tone-advisory" style={{ fontSize: '11px' }}>Moved from {finding.movedFromPath}</span>}
          {finding.resolvedAt && <span class="badge tone-pass" style={{ fontSize: '11px' }}>Resolved {finding.resolvedAt.slice(0, 10)}</span>}
        </div>
        {finding.statusReason && (
          <div class="panel" style={{ marginTop: '8px', marginBottom: 0 }}>
            <strong style={{ fontSize: '12px' }}>Lifecycle note</strong>
            <div class="sec-ink" style={{ fontSize: '13px', marginTop: '2px' }}>{finding.statusReason}</div>
          </div>
        )}
      </div>

      <div class="panel" style={{ marginBottom: 0, padding: '10px 12px' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '8px' }}>
          <strong style={{ fontSize: '12px' }}>Labels</strong>
          <div style={{ display: 'flex', gap: '6px', alignItems: 'center' }}>
            <input
              class="input"
              style={{ height: '26px', width: '150px', fontSize: '12px', padding: '2px 7px' }}
              placeholder="Add label (e.g. q1-focus)"
              value={labelInput}
              onInput={(e) => setLabelInput((e.target as HTMLInputElement).value)}
              onKeyDown={(e) => { if (e.key === 'Enter') addLabel(); }}
            />
            <button type="button" class="btn sm ghost" disabled={busy} onClick={addLabel}>Add</button>
          </div>
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginTop: '8px' }}>
          {labels.length === 0 ? <span class="muted" style={{ fontSize: '12px' }}>No labels yet.</span> : labels.map((lb) => (
            <span key={lb} class="mono" style={{ display: 'inline-flex', alignItems: 'center', gap: '4px', fontSize: '11px', padding: '2px 7px', borderRadius: '4px', background: 'var(--bg-2)', border: '1px solid var(--border)' }}>
              #{lb}
              <button type="button" aria-label={`Remove label ${lb}`} onClick={() => removeLabel(lb)} style={{ background: 'transparent', border: 'none', color: 'var(--ink-3)', cursor: 'pointer', padding: 0, fontSize: '12px', lineHeight: 1 }}>×</button>
            </span>
          ))}
        </div>
      </div>

      {finding.plainSummary && (
        <div class="panel" style={{ marginBottom: 0, display: 'flex', flexDirection: 'column', gap: '6px' }}>
          <h4 style={{ margin: 0, fontSize: '12px', textTransform: 'uppercase', letterSpacing: '0.06em', color: 'var(--ink-3)' }}>At a glance (plain English)</h4>
          <div style={{ fontSize: '13px' }}><strong>What we found: </strong><span class="sec-ink">{finding.plainSummary.whatWeFound}</span></div>
          <div style={{ fontSize: '13px' }}><strong>Why it matters: </strong><span class="sec-ink">{finding.plainSummary.whyItMatters}</span></div>
          <div style={{ fontSize: '13px' }}><strong>What to do: </strong><span class="sec-ink">{finding.plainSummary.whatToDo}</span></div>
        </div>
      )}

      <GuidanceBrief guidance={finding.guidance} />

      <div>
        <h4 style={{ margin: '0 0 6px', fontSize: '13px' }}>Technical evidence</h4>
        {finding.evidence.length === 0 ? <p class="muted" style={{ margin: 0, fontSize: '13px' }}>No inline evidence lines recorded.</p> : (
          <ul style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>{finding.evidence.map((ev, i) => <li key={i} class="sec-ink" style={{ marginBottom: '4px' }}>{ev}</li>)}</ul>
        )}
      </div>

      <div>
        <h4 style={{ margin: '0 0 6px', fontSize: '13px' }}>Re-check command</h4>
        <CopyCommand command="python scorecard.py --target . --profile comprehensive" />
      </div>

      <div>
        <h4 style={{ margin: '0 0 8px', fontSize: '13px' }}>Actions</h4>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
          <button type="button" class="btn sm primary" disabled={busy} onClick={() => assistantClient.enqueue(buildSendToCopilotPayload('finding', finding as unknown as Record<string, unknown>)).then((r) => pushToast(`Sent to AI Copilot queue (${r.task.queueId}).`)).catch((e: unknown) => pushToast(e instanceof Error ? e.message : String(e)))}>Send to Copilot</button>
          {actions.map((act) => {
            if (act.kind === 'link' && act.href) return <a key={act.id} class="btn sm" href={act.href}>{act.label}</a>;
            if (act.kind === 'config_preview') return <button key={act.id} type="button" class="btn sm" disabled={busy} onClick={previewConfigFix}>{act.label}</button>;
            if (act.kind === 'export_issue') return <button key={act.id} type="button" class="btn sm" disabled={busy} onClick={draftIssue}>{act.label}</button>;
            if (act.kind === 'copy_cmd' && act.command) return <button key={act.id} type="button" class="btn sm" onClick={() => { navigator.clipboard?.writeText(act.command!); pushToast('Copied command.'); }}>{act.label}</button>;
            return (
              <button
                key={act.id}
                type="button"
                class="btn sm ghost"
                disabled={busy}
                onClick={() => {
                  if (act.action && !act.requiresReason) runTriage(act.action, '');
                  else setPendingAction(pendingAction === act.action ? null : (act.action ?? null));
                }}
              >
                {act.label}
              </button>
            );
          })}
        </div>
      </div>

      {pendingAction && (
        <div class="panel" style={{ marginBottom: 0 }}>
          <label htmlFor="triage-reason-input" style={{ display: 'block', fontSize: '12px', fontWeight: 500, marginBottom: '6px' }}>
            Reason required for {pendingAction.replace('_', ' ')}
          </label>
          <textarea id="triage-reason-input" class="textarea" value={reason} placeholder="Record why this finding is accepted, dismissed, or not applicable..." onInput={(e) => setReason((e.target as HTMLTextAreaElement).value)} />
          <div style={{ display: 'flex', gap: '8px', marginTop: '8px' }}>
            <button type="button" class="btn sm primary" disabled={busy} onClick={() => runTriage(pendingAction, reason)}>Confirm</button>
            <button type="button" class="btn sm ghost" onClick={() => { setPendingAction(null); setReason(''); }}>Cancel</button>
          </div>
        </div>
      )}

      {diffText && (<div><h4 style={{ margin: '0 0 6px', fontSize: '13px' }}>Proposed config diff</h4><DiffView diff={diffText} /></div>)}
      {issuePreview && (<div><h4 style={{ margin: '0 0 6px', fontSize: '13px' }}>Draft GitHub issue payload</h4><pre class="diff-view">{issuePreview}</pre></div>)}
    </div>
  );
}
