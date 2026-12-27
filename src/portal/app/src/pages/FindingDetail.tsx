import type { JSX } from 'preact';
import { useState } from 'preact/hooks';
import { apiClient } from '../api/client';
import type { Finding } from '../api/types';
import { SeverityBadge, StatusBadge } from '../components/Badges';
import { CopyCommand, pushToast } from '../components/Overlays';
import { DiffView } from '../components/Widgets';
import { formatDelta, formatScore } from '../lib/format';
import { formatFindingType, getTypeSpecificActions } from '../lib/findings-helpers';

export function FindingDetailBody({
  finding,
  onMutated,
}: {
  finding: Finding;
  onMutated: () => void;
}): JSX.Element {
  const [reason, setReason] = useState('');
  const [pendingAction, setPendingAction] = useState<string | null>(null);
  const [diffText, setDiffText] = useState<string | null>(null);
  const [issuePreview, setIssuePreview] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const actions = getTypeSpecificActions(finding);

  const runTriage = (action: string) => {
    const clean = reason.trim();
    if (!clean) {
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

  const previewConfigFix = () => {
    setBusy(true);
    const updates =
      finding.type === 'structural_lint'
        ? { maxFileLines: 450 }
        : { excludePaths: finding.path ? [`${finding.path}/**`] : [] };
    apiClient
      .previewRepoConfig(finding.repo, updates)
      .then((res) => setDiffText(res.diff || 'No config diff produced.'))
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  const draftIssue = () => {
    setBusy(true);
    apiClient
      .exportFindings('issues', [finding.id])
      .then((res) => setIssuePreview(JSON.stringify(res.payload, null, 2)))
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '8px' }}>
        <SeverityBadge severity={finding.severity} />
        <StatusBadge status={finding.status} />
        <span class="badge tone-neutral">{formatFindingType(finding.type)}</span>
        <span class="badge tone-neutral">Effort {finding.effort}</span>
        <span class="num muted" style={{ fontSize: '12px' }}>Est. gain {formatDelta(finding.estimatedGain)}</span>
      </div>

      <div>
        <h3 style={{ margin: '0 0 4px', fontFamily: 'var(--font-serif)', fontSize: '18px' }}>{finding.title}</h3>
        <div class="muted mono" style={{ fontSize: '12px' }}>
          {finding.id} · {finding.repo} · {finding.ruleId}
          {finding.path ? ` · ${finding.path}` : ''}
        </div>
        {finding.score !== null && finding.score !== undefined && (
          <div class="num sec-ink" style={{ marginTop: '6px', fontSize: '13px' }}>
            Current {formatScore(finding.score)} → Target {formatScore(finding.targetScore)}
          </div>
        )}
        {finding.statusReason && (
          <div class="panel" style={{ marginTop: '10px', marginBottom: 0 }}>
            <strong style={{ fontSize: '12px' }}>Triage reason</strong>
            <div class="sec-ink" style={{ fontSize: '13px', marginTop: '2px' }}>{finding.statusReason}</div>
          </div>
        )}
      </div>

      <div>
        <h4 style={{ margin: '0 0 6px', fontSize: '13px' }}>Evidence</h4>
        {finding.evidence.length === 0 ? (
          <p class="muted" style={{ margin: 0, fontSize: '13px' }}>No inline evidence lines recorded.</p>
        ) : (
          <ul style={{ margin: 0, paddingLeft: '18px', fontSize: '13px' }}>
            {finding.evidence.map((ev, i) => <li key={i} class="sec-ink" style={{ marginBottom: '4px' }}>{ev}</li>)}
          </ul>
        )}
      </div>

      <div>
        <h4 style={{ margin: '0 0 6px', fontSize: '13px' }}>How to fix</h4>
        <p class="sec-ink" style={{ margin: '0 0 8px', fontSize: '13px' }}>{finding.remediation || 'Review rule definition and apply remediation steps.'}</p>
        <CopyCommand command={`python scorecard.py --target . --profile comprehensive`} />
      </div>

      <div>
        <h4 style={{ margin: '0 0 8px', fontSize: '13px' }}>Actions</h4>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
          {actions.map((act) => {
            if (act.kind === 'link' && act.href) {
              return <a key={act.id} class="btn sm" href={act.href}>{act.label}</a>;
            }
            if (act.kind === 'config_preview') {
              return <button key={act.id} type="button" class="btn sm" disabled={busy} onClick={previewConfigFix}>{act.label}</button>;
            }
            if (act.kind === 'export_issue') {
              return <button key={act.id} type="button" class="btn sm" disabled={busy} onClick={draftIssue}>{act.label}</button>;
            }
            if (act.kind === 'copy_cmd' && act.command) {
              return (
                <button
                  key={act.id}
                  type="button"
                  class="btn sm"
                  onClick={() => { navigator.clipboard?.writeText(act.command!); pushToast('Copied verification command.'); }}
                >
                  {act.label}
                </button>
              );
            }
            return (
              <button
                key={act.id}
                type="button"
                class="btn sm ghost"
                disabled={busy}
                onClick={() => setPendingAction(pendingAction === act.action ? null : (act.action ?? null))}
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
          <textarea
            id="triage-reason-input"
            class="textarea"
            value={reason}
            placeholder="Record why this finding is accepted or dismissed..."
            onInput={(e) => setReason((e.target as HTMLTextAreaElement).value)}
          />
          <div style={{ display: 'flex', gap: '8px', marginTop: '8px' }}>
            <button type="button" class="btn sm primary" disabled={busy} onClick={() => runTriage(pendingAction)}>Confirm</button>
            <button type="button" class="btn sm ghost" onClick={() => { setPendingAction(null); setReason(''); }}>Cancel</button>
          </div>
        </div>
      )}

      {diffText && (
        <div>
          <h4 style={{ margin: '0 0 6px', fontSize: '13px' }}>Proposed config diff (preview)</h4>
          <DiffView diff={diffText} />
        </div>
      )}

      {issuePreview && (
        <div>
          <h4 style={{ margin: '0 0 6px', fontSize: '13px' }}>Draft GitHub issue payload (dry run)</h4>
          <pre class="diff-view">{issuePreview}</pre>
        </div>
      )}
    </div>
  );
}
