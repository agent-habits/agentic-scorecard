import type { JSX } from 'preact';
import type { CriterionParameterSpec } from '../api/policy-types';

export function buildParameterPatch(drafts: Record<string, string>): Record<string, number> {
  const out: Record<string, number> = {};
  for (const [k, raw] of Object.entries(drafts || {})) {
    const clean = String(raw ?? '').trim();
    if (!clean) continue;
    const num = Number(clean);
    if (Number.isFinite(num)) out[k] = num;
  }
  return out;
}

export function CriterionParametersPanel({
  mode,
  parameters = [],
  scoringRationale,
  drafts = {},
  onDraftChange,
  onCustomize,
  effectiveMap,
}: {
  mode: 'overview' | 'edit';
  parameters?: CriterionParameterSpec[];
  scoringRationale?: { minRequiredScore: string; weight: string };
  drafts?: Record<string, string>;
  onDraftChange?: (key: string, val: string) => void;
  onCustomize?: () => void;
  effectiveMap?: Record<string, { value: number; source: string }>;
}): JSX.Element | null {
  if (parameters.length === 0 && !scoringRationale) return null;

  if (mode === 'edit') {
    if (parameters.length === 0) return null;
    return (
      <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', padding: '12px', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', background: 'var(--surface-2)' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '6px' }}>
          <strong style={{ fontSize: '13px' }}>Configurable thresholds &amp; numbers</strong>
          <span class="muted" style={{ fontSize: '11.5px' }}>Leave blank to inherit from parent scope or default.</span>
        </div>
        <div class="form-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))' }}>
          {parameters.map((p) => {
            const val = drafts[p.key] ?? '';
            const eff = effectiveMap?.[p.key];
            const placeholder = eff ? `Inherit (${eff.value} ${p.unit} · ${eff.source})` : `Default (${p.default} ${p.unit})`;
            return (
              <div key={p.key} style={{ display: 'flex', flexDirection: 'column', gap: '4px', padding: '8px 10px', background: 'var(--surface)', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)' }}>
                <label htmlFor={`param-${p.key}`} style={{ fontSize: '12px', fontWeight: 500, display: 'flex', justifyContent: 'space-between', gap: '6px' }}>
                  <span>{p.label}</span>
                  <span class="mono muted" style={{ fontSize: '10.5px' }}>{p.unit}</span>
                </label>
                <div style={{ display: 'flex', gap: '4px', alignItems: 'center' }}>
                  <input
                    id={`param-${p.key}`}
                    class="input num"
                    type="number"
                    min={p.min}
                    max={p.max}
                    step={p.step ?? 1}
                    placeholder={placeholder}
                    value={val}
                    onInput={(e) => onDraftChange?.(p.key, (e.target as HTMLInputElement).value)}
                    style={{ flex: 1, minWidth: 0, fontSize: '12.5px' }}
                  />
                  {val !== '' && (
                    <button type="button" class="btn sm ghost" title="Clear to inherit" onClick={() => onDraftChange?.(p.key, '')} style={{ padding: '4px 7px' }}>×</button>
                  )}
                </div>
                <div class="muted" style={{ fontSize: '11px', lineHeight: 1.35 }}>
                  <strong>Why {p.default}:</strong> {p.rationale}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  return (
    <div class="panel" style={{ marginBottom: 0, borderLeft: '3px solid var(--advisory)' }}>
      <div class="panel-hdr" style={{ flexWrap: 'wrap', gap: '8px', marginBottom: '10px' }}>
        <div>
          <h2 class="panel-title">Thresholds, magic numbers &amp; rationale</h2>
          <p class="muted" style={{ margin: '2px 0 0', fontSize: '12px' }}>
            Every default number is a tunable heuristic, not a rigid law — customize per org, group, or repository.
          </p>
        </div>
        {onCustomize && (
          <button type="button" class="btn sm" onClick={onCustomize}>Customize thresholds →</button>
        )}
      </div>

      {parameters.length > 0 && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '10px', marginBottom: scoringRationale ? '10px' : 0 }}>
          {parameters.map((p) => {
            const effVal = effectiveMap?.[p.key]?.value ?? p.effectiveValue ?? p.default;
            const effSrc = effectiveMap?.[p.key]?.source ?? p.source ?? 'default';
            const isOverridden = effSrc !== 'default';
            return (
              <div key={p.key} style={{ padding: '10px 12px', background: 'var(--surface-2)', border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', display: 'flex', flexDirection: 'column', gap: '4px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                  <strong style={{ fontSize: '12.5px' }}>{p.label}</strong>
                  <span class={`badge tone-${isOverridden ? 'advisory' : 'neutral'} mono`}>
                    {effVal} {p.unit}
                  </span>
                </div>
                <div class="muted mono" style={{ fontSize: '10.5px' }}>
                  default {p.default} {p.unit}
                  {p.min != null && p.max != null ? ` · range ${p.min}–${p.max}` : ''}
                  {` · source: ${effSrc}`}
                </div>
                <div class="sec-ink" style={{ fontSize: '12px', lineHeight: 1.4 }}>
                  <strong>Why this number?</strong> {p.rationale}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {scoringRationale && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', paddingTop: parameters.length > 0 ? '8px' : 0, borderTop: parameters.length > 0 ? '1px solid var(--rule)' : 'none', fontSize: '12px' }}>
          <div><strong>Min required score: </strong><span class="sec-ink">{scoringRationale.minRequiredScore}</span></div>
          <div><strong>Weighting: </strong><span class="sec-ink">{scoringRationale.weight}</span></div>
        </div>
      )}
    </div>
  );
}
