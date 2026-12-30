import type { JSX } from 'preact';
import { useState } from 'preact/hooks';
import { apiClient } from '../api/client';
import type { DecisionPolicyConfig } from '../api/types';
import { Field, Select, Toggle } from './Controls';
import { pushToast } from './Overlays';

export function DecisionPolicyCard({
  initial,
  onSaved,
}: {
  initial?: Partial<DecisionPolicyConfig>;
  onSaved: () => void;
}): JSX.Element {
  const initMode = initial?.mode === 'advisory' || initial?.mode === 'enforced' ? initial.mode : 'observe-only';
  const [enabled, setEnabled] = useState(Boolean(initial?.enabled) && initMode !== 'observe-only');
  const [mode, setMode] = useState<'observe-only' | 'advisory' | 'enforced'>(initMode);
  const [blockBelow, setBlockBelow] = useState(Number(initial?.blockBelowScore ?? 6.5));
  const [holdBelow, setHoldBelow] = useState(Number(initial?.holdBelowScore ?? 7.0));
  const [flagGk, setFlagGk] = useState(initial?.blockOnGatekeeperGap ?? true);
  const [busy, setBusy] = useState(false);

  const save = () => {
    setBusy(true);
    const effMode = enabled ? (mode === 'observe-only' ? 'advisory' : mode) : 'observe-only';
    apiClient.updateOrgPolicy({
      decisionPolicy: {
        enabled: enabled && effMode !== 'observe-only',
        mode: effMode,
        blockBelowScore: Number(blockBelow),
        holdBelowScore: Number(holdBelow),
        blockOnGatekeeperGap: flagGk,
      },
    })
      .then(() => {
        pushToast(`Saved companion decision policy (${effMode}).`);
        onSaved();
      })
      .catch((err: unknown) => pushToast(err instanceof Error ? err.message : String(err)))
      .finally(() => setBusy(false));
  };

  return (
    <div class="panel" style={{ marginBottom: '16px' }}>
      <div class="panel-hdr">
        <div>
          <h2 class="panel-title">Companion decision policy (optional)</h2>
          <div class="muted" style={{ fontSize: '12px', marginTop: '2px' }}>
            Scorecard evaluations report observed posture by default. Enable this layer only if your org wants automated Advisory, Hold, or Block verdicts applied to scores.
          </div>
        </div>
        <span class={`badge tone-${enabled ? (mode === 'enforced' ? 'advisory' : 'pass') : 'neutral'}`}>
          {enabled ? `Enabled · ${mode}` : 'Observe-only'}
        </span>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
        <Toggle
          id="dp-enabled"
          label="Enable companion decision verdicts"
          checked={enabled}
          onChange={(on) => {
            setEnabled(on);
            if (on && mode === 'observe-only') setMode('advisory');
            if (!on) setMode('observe-only');
          }}
        />
        {enabled && (
          <div class="form-grid">
            <Field id="dp-mode" label="Decision mode">
              <Select
                id="dp-mode"
                value={mode}
                onChange={(v) => setMode(v as 'observe-only' | 'advisory' | 'enforced')}
                options={[
                  { value: 'advisory', label: 'Advisory (non-blocking warnings)' },
                  { value: 'enforced', label: 'Enforced (Block / Hold / Pass verdicts)' },
                ]}
              />
            </Field>
            <Field id="dp-blk" label="Block below score">
              <input id="dp-blk" class="input num" type="number" step="0.1" min="1" max="10" value={blockBelow} onInput={(e) => setBlockBelow(Number((e.target as HTMLInputElement).value))} />
            </Field>
            <Field id="dp-hld" label="Hold below score">
              <input id="dp-hld" class="input num" type="number" step="0.1" min="1" max="10" value={holdBelow} onInput={(e) => setHoldBelow(Number((e.target as HTMLInputElement).value))} />
            </Field>
          </div>
        )}
        {enabled && (
          <Toggle id="dp-gk" label="Flag gatekeeper criteria gaps under this policy" checked={flagGk} onChange={setFlagGk} />
        )}
        <div>
          <button type="button" class="btn primary" disabled={busy} onClick={save}>
            {busy ? 'Saving…' : 'Save decision policy'}
          </button>
        </div>
      </div>
    </div>
  );
}
