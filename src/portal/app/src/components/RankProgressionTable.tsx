import type { JSX } from 'preact';
import { useState } from 'preact/hooks';

export interface RankSlotRow {
  rank: number;
  stage: string;
  tracks: string[];
  summary: string;
  evidence: string;
  howTo: string;
  explicit: boolean;
  isBlank: boolean;
  tierNotes?: Record<string, string>;
}

export interface AssessmentProfile {
  assessmentMode: 'deterministic-no-llm' | 'static-plus-llm' | 'operational-only' | 'hybrid-static-operational';
  modeLabel: string;
  requiresLlm: boolean;
  verificationTracks: string[];
  eligibleTiers: string[];
  depthLenses: Record<string, string>;
}

type TrackFilter = 'all' | 'static' | 'adversarial' | 'operational' | 'populated';

const DEFAULT_STAGES: Record<number, { stage: string; anchorKey?: string }> = {
  1: { stage: 'Starting Point' },
  2: { stage: 'Initial Signal', anchorKey: 'low' },
  3: { stage: 'Early Practice' },
  4: { stage: 'Emerging Structure' },
  5: { stage: 'Functional Baseline', anchorKey: 'msp' },
  6: { stage: 'Consistent Practice' },
  7: { stage: 'Verified Benchmark', anchorKey: 'benchmark' },
  8: { stage: 'Mature Governance', anchorKey: 'high' },
  9: { stage: 'Systemic Excellence' },
  10: { stage: 'Reference Mastery', anchorKey: 'aaa' },
};

const DET_PREFIXES = [
  'eng.solid.srp', 'eng.schemas.', 'eng.perf.', 'qual.drift.', 'qual.static.',
  'qual.testing.rollup-math', 'qual.testing.suite-completeness',
  'fin.bundle.', 'fin.cost.', 'fin.econ.', 'rel.sec.',
];
const HYBRID_PREFIXES = ['rel.obs.', 'rel.persist.'];
const MODE_LABELS: Record<AssessmentProfile['assessmentMode'], string> = {
  'deterministic-no-llm': 'Deterministic static check (No LLM required)',
  'operational-only': 'Operational telemetry only (No LLM required)',
  'hybrid-static-operational': 'Static + Operational (No LLM required for baseline)',
  'static-plus-llm': 'Static baseline + Adversarial LLM audit',
};
const TRACK_LABELS: Record<string, string> = { static: 'Static', adversarial: 'Adversarial', operational: 'Operational' };
const TRACK_TONES: Record<string, string> = { static: 'neutral', adversarial: 'advisory', operational: 'pass' };

export function inferClientAssessmentProfile(definition: Record<string, unknown> | null | undefined): AssessmentProfile {
  const def = definition ?? {};
  const raw = def.assessmentProfile;
  if (raw && typeof raw === 'object') {
    const p = raw as Record<string, unknown>;
    const mode = String(p.assessmentMode || 'static-plus-llm') as AssessmentProfile['assessmentMode'];
    const tracks = Array.isArray(p.verificationTracks) && p.verificationTracks.length > 0
      ? p.verificationTracks.map(String)
      : ['static'];
    const tiers = Array.isArray(p.eligibleTiers) ? p.eligibleTiers.map(String) : [];
    const lenses = (p.depthLenses && typeof p.depthLenses === 'object' ? p.depthLenses : {}) as Record<string, string>;
    return {
      assessmentMode: mode in MODE_LABELS ? mode : 'static-plus-llm',
      modeLabel: String(p.modeLabel || MODE_LABELS[mode] || MODE_LABELS['static-plus-llm']),
      requiresLlm: Boolean(p.requiresLlm),
      verificationTracks: tracks,
      eligibleTiers: tiers,
      depthLenses: lenses,
    };
  }

  const cid = String(def.id || '').toLowerCase();
  const evSrc = String(def.evidenceSource || 'internal-repo').toLowerCase();
  let mode: AssessmentProfile['assessmentMode'] = 'static-plus-llm';
  if (evSrc === 'external-operational') mode = 'operational-only';
  else if (DET_PREFIXES.some((p) => cid.startsWith(p))) mode = 'deterministic-no-llm';
  else if (HYBRID_PREFIXES.some((p) => cid.startsWith(p))) mode = 'hybrid-static-operational';

  const tracks = Array.isArray(def.verificationTracks) && def.verificationTracks.length > 0
    ? def.verificationTracks.map(String)
    : mode === 'operational-only' ? ['operational']
      : mode === 'deterministic-no-llm' ? ['static']
        : mode === 'hybrid-static-operational' ? ['static', 'operational']
          : ['static', 'adversarial'];

  const tierEv = (def.tierEvaluation && typeof def.tierEvaluation === 'object' ? def.tierEvaluation : {}) as Record<string, unknown>;
  const depthLenses: Record<string, string> = {};
  for (const t of ['lite', 'standard', 'comprehensive']) {
    if (tierEv[t] && String(tierEv[t]).trim()) depthLenses[t] = String(tierEv[t]).trim();
  }
  const eligibleTiers = Array.isArray(def.tiers) ? def.tiers.map(String) : [];
  return {
    assessmentMode: mode,
    modeLabel: MODE_LABELS[mode],
    requiresLlm: typeof def.requiresLlm === 'boolean' ? def.requiresLlm : mode === 'static-plus-llm',
    verificationTracks: tracks,
    eligibleTiers,
    depthLenses,
  };
}

export function buildTenRankRows(definition: Record<string, unknown> | null | undefined): RankSlotRow[] {
  const def = definition ?? {};
  const profile = inferClientAssessmentProfile(def);
  const rawSlots = Array.isArray(def.rubricSlots) ? def.rubricSlots : [];
  const slotByRank = new Map<number, Record<string, unknown>>();
  for (const item of rawSlots) {
    if (item && typeof item === 'object') {
      const rec = item as Record<string, unknown>;
      const rk = Number(rec.rank ?? rec.score);
      if (Number.isInteger(rk) && rk >= 1 && rk <= 10) slotByRank.set(rk, rec);
    }
  }
  const anchors = (def.slotAnchors && typeof def.slotAnchors === 'object' ? def.slotAnchors : {}) as Record<string, unknown>;
  const playbook = Array.isArray(def.improvementPlaybook) ? def.improvementPlaybook.map((s) => String(s).trim()).filter(Boolean) : [];
  const methods = Array.isArray(def.evaluationMethods) ? def.evaluationMethods.map((s) => String(s).trim()).filter(Boolean) : [];
  const defaultEv = profile.assessmentMode === 'operational-only' && def.operationalNote
    ? String(def.operationalNote).trim()
    : (methods[0] ?? '');

  const fallbackHowTo = (rank: number): string => {
    if (playbook.length === 0) return '';
    if (rank <= 4) return playbook[0];
    if (rank <= 7) return playbook[Math.min(1, playbook.length - 1)];
    return playbook[playbook.length - 1];
  };

  const rows: RankSlotRow[] = [];
  for (let rank = 1; rank <= 10; rank += 1) {
    const meta = DEFAULT_STAGES[rank];
    const slot = slotByRank.get(rank);
    if (slot) {
      const summary = String(slot.summary ?? slot.expectation ?? '').trim();
      const evidence = String(slot.evidence ?? '').trim();
      const howTo = String(slot.howTo ?? '').trim();
      const tracks = Array.isArray(slot.tracks) && slot.tracks.length > 0
        ? slot.tracks.map((t) => String(t).trim()).filter(Boolean)
        : profile.verificationTracks;
      const explicit = Boolean(slot.explicit);
      const isBlank = typeof slot.isBlank === 'boolean' ? slot.isBlank : !(summary || evidence || howTo);
      const tierNotes = (slot.tierNotes && typeof slot.tierNotes === 'object' ? slot.tierNotes : undefined) as Record<string, string> | undefined;
      rows.push({
        rank,
        stage: String(slot.stage ?? slot.label ?? meta.stage).trim() || meta.stage,
        tracks,
        summary,
        evidence,
        howTo,
        explicit,
        isBlank,
        ...(tierNotes ? { tierNotes } : {}),
      });
      continue;
    }

    const anchorText = meta.anchorKey ? String(anchors[meta.anchorKey] ?? '').trim() : '';
    const isBlank = !anchorText;
    rows.push({
      rank,
      stage: meta.stage,
      tracks: profile.verificationTracks,
      summary: anchorText,
      evidence: anchorText ? defaultEv : '',
      howTo: anchorText ? fallbackHowTo(rank) : '',
      explicit: false,
      isBlank,
    });
  }
  return rows;
}

export function RankProgressionTable({
  score,
  definition,
}: {
  score: number | null;
  definition: Record<string, unknown> | null | undefined;
}): JSX.Element {
  const [filter, setFilter] = useState<TrackFilter>('all');
  const [depthLens, setDepthLens] = useState<string>('');
  const profile = inferClientAssessmentProfile(definition);
  const rows = buildTenRankRows(definition);
  const currentRank = score != null ? Math.min(10, Math.max(1, Math.round(score))) : null;
  const nextRank = currentRank != null && currentRank < 10 ? currentRank + 1 : null;
  const populatedCount = rows.filter((r) => !r.isBlank).length;
  const presentTracks = Array.from(new Set(rows.flatMap((r) => r.tracks)));
  const lensKeys = ['lite', 'standard', 'comprehensive'].filter((t) => profile.depthLenses[t]);

  const visibleRows = rows.filter((r) => {
    if (filter === 'all') return true;
    if (filter === 'populated') return !r.isBlank;
    return r.tracks.includes(filter);
  });

  const filters: Array<{ key: TrackFilter; label: string }> = [
    { key: 'all', label: `All 10 ranks (${rows.length})` },
    ...(['static', 'adversarial', 'operational'] as const)
      .filter((tr) => presentTracks.includes(tr))
      .map((tr) => ({ key: tr as TrackFilter, label: TRACK_LABELS[tr] })),
    { key: 'populated', label: `Populated only (${populatedCount})` },
  ];

  const modeTone = profile.assessmentMode === 'operational-only'
    ? 'pass'
    : profile.assessmentMode === 'deterministic-no-llm'
      ? 'neutral'
      : 'advisory';

  return (
    <div class="panel">
      <div class="panel-hdr" style={{ flexWrap: 'wrap', gap: '8px', alignItems: 'flex-start' }}>
        <div>
          <h2 class="panel-title">Maturity progression (1–10)</h2>
          <p class="muted" style={{ margin: '2px 0 0', fontSize: '12px' }}>
            Every depth tier (<span class="mono">lite</span>, <span class="mono">standard</span>, <span class="mono">comprehensive</span>) evaluates across all 10 ranks — tiers control inspection rigor, speed, and token cost, not your score ceiling.
          </p>
        </div>
        <div role="group" aria-label="Filter rank progression" style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
          {filters.map((f) => (
            <button key={f.key} type="button" class={`btn sm ${filter === f.key ? 'primary' : 'ghost'}`} aria-pressed={filter === f.key} onClick={() => setFilter(f.key)}>
              {f.label}
            </button>
          ))}
        </div>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', padding: '10px 12px', marginBottom: '12px', background: 'var(--surface-2)', border: '1px solid var(--rule)', borderLeft: '3px solid var(--advisory)', borderRadius: 'var(--r-sm)' }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', alignItems: 'center' }}>
          <span class={`badge tone-${modeTone}`}>{profile.modeLabel}</span>
          {profile.verificationTracks.map((tr) => (
            <span key={tr} class={`badge tone-${TRACK_TONES[tr] ?? 'neutral'}`}>Track: {TRACK_LABELS[tr] ?? tr}</span>
          ))}
          {profile.eligibleTiers.length > 0 && (
            <span class="muted mono" style={{ fontSize: '11px', marginLeft: 'auto' }}>
              In tiers: {profile.eligibleTiers.join(' · ')}
            </span>
          )}
        </div>
        {lensKeys.length > 0 && (
          <div style={{ display: 'grid', gridTemplateColumns: `repeat(auto-fit, minmax(200px, 1fr))`, gap: '8px' }}>
            {lensKeys.map((tk) => {
              const active = depthLens === tk;
              return (
                <button
                  key={tk}
                  type="button"
                  aria-pressed={active}
                  onClick={() => setDepthLens(active ? '' : tk)}
                  style={{
                    textAlign: 'left', cursor: 'pointer', padding: '7px 9px', borderRadius: 'var(--r-sm)',
                    background: 'var(--surface)', color: 'var(--ink)',
                    border: `1px solid ${active ? 'var(--seal)' : 'var(--rule)'}`,
                  }}
                >
                  <div class="mono" style={{ fontSize: '10.5px', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '2px', color: 'var(--ink-2)' }}>
                    {tk} depth (1–10)
                  </div>
                  <div class="sec-ink" style={{ fontSize: '11.5px', lineHeight: 1.35 }}>{profile.depthLenses[tk]}</div>
                </button>
              );
            })}
          </div>
        )}
      </div>

      <div class="table-wrap" tabIndex={0} role="region" aria-label="1 to 10 maturity progression ladder">
        <table class="data-table">
          <thead>
            <tr>
              <th style={{ width: '96px' }}>Rank</th>
              <th style={{ width: '190px' }}>Maturity Stage &amp; Tracks</th>
              <th>What Good Looks Like</th>
              <th>Evidence &amp; How-To Guide</th>
            </tr>
          </thead>
          <tbody>
            {visibleRows.length === 0 ? (
              <tr><td colSpan={4} class="muted" style={{ textAlign: 'center', padding: '16px' }}>No ranks match this filter.</td></tr>
            ) : visibleRows.map((row) => {
              const isCurrent = currentRank === row.rank;
              const isNext = nextRank === row.rank;
              const isReached = currentRank != null && row.rank < currentRank;
              const rowStyle = isCurrent
                ? { boxShadow: 'inset 3px 0 0 var(--seal)' }
                : isNext
                  ? { boxShadow: 'inset 3px 0 0 var(--advisory)' }
                  : undefined;
              const note = depthLens && row.tierNotes?.[depthLens];

              return (
                <tr key={row.rank} style={rowStyle}>
                  <td style={{ verticalAlign: 'top', whiteSpace: 'nowrap' }}>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', alignItems: 'flex-start' }}>
                      <span class="num mono" style={{ fontSize: '14px', fontWeight: 600 }}>{row.rank} / 10</span>
                      {isCurrent && <span class="badge tone-advisory">Current</span>}
                      {!isCurrent && isNext && <span class="badge tone-hold">Next step</span>}
                      {!isCurrent && !isNext && isReached && <span class="badge tone-pass">Reached</span>}
                    </div>
                  </td>
                  <td style={{ verticalAlign: 'top' }}>
                    <div style={{ fontWeight: 500, fontSize: '12.5px', marginBottom: '4px' }}>{row.stage}</div>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px' }}>
                      {row.tracks.map((tr) => (
                        <span key={tr} class={`badge tone-${TRACK_TONES[tr] ?? 'neutral'}`}>{TRACK_LABELS[tr] ?? tr}</span>
                      ))}
                    </div>
                  </td>
                  <td style={{ verticalAlign: 'top', fontSize: '12.5px' }}>
                    {row.isBlank ? <span class="muted" style={{ fontStyle: 'italic' }}>— Optional rank slot (blank)</span> : <div class="sec-ink">{row.summary}</div>}
                  </td>
                  <td style={{ verticalAlign: 'top', fontSize: '12px' }}>
                    {row.isBlank ? <span class="muted">—</span> : (
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                        {row.evidence && <div><span class="muted">Evidence: </span><span class="sec-ink">{row.evidence}</span></div>}
                        {note && <div><span class="muted">{depthLens} check: </span><span class="sec-ink">{note}</span></div>}
                        {row.howTo && <div><span class="muted">How to: </span><span class="sec-ink">{row.howTo}</span></div>}
                      </div>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
