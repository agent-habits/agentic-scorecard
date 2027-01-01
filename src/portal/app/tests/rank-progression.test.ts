import { describe, expect, it } from 'vitest';
import { buildTenRankRows, inferClientAssessmentProfile } from '../src/components/RankProgressionTable';

describe('orthogonal rank, depth tier, and assessment track model', () => {
  it('returns all 10 rows from rubricSlots preserving blanks and zero per-rank tier stamps', () => {
    const rows = buildTenRankRows({
      id: 'eng.solid.srp.file-cohesion',
      evidenceSource: 'internal-repo',
      rubricSlots: [
        { rank: 1, stage: 'Starting Point', tracks: ['static'], summary: 'Ad-hoc files.', evidence: 'Line scan', howTo: 'Add bounds.', explicit: true, isBlank: false },
        { rank: 3, stage: 'Early Practice', tracks: ['static'], summary: '', evidence: '', howTo: '', explicit: false, isBlank: true },
        { rank: 8, stage: 'Mature Governance', tracks: ['static'], summary: 'Sustained cohesion.', evidence: 'AST lint', howTo: 'Keep clean.', explicit: true, isBlank: false },
      ],
    });
    expect(rows).toHaveLength(10);
    expect(rows[0].summary).toBe('Ad-hoc files.');
    expect(rows[2].isBlank).toBe(true);
    expect(rows[7].tracks).toEqual(['static']);
    expect(rows[9].isBlank).toBe(true);
    expect('tier' in rows[0]).toBe(false);
    expect(inferClientAssessmentProfile({ id: 'eng.solid.srp.file-cohesion', evidenceSource: 'internal-repo' }).requiresLlm).toBe(false);
  });

  it('marks operational-only criteria as operational across all 10 ranks with no LLM required', () => {
    const def = {
      id: 'habits.ops.runtime-decision-auditability',
      evidenceSource: 'external-operational',
      operationalNote: 'Requires live operational telemetry.',
      slotAnchors: { msp: 'Periodic human review.', aaa: 'Verified live audit feed.' },
    };
    const profile = inferClientAssessmentProfile(def);
    expect(profile.assessmentMode).toBe('operational-only');
    expect(profile.requiresLlm).toBe(false);
    expect(profile.verificationTracks).toEqual(['operational']);
    const rows = buildTenRankRows(def);
    expect(rows.every((r) => r.tracks.length === 1 && r.tracks[0] === 'operational')).toBe(true);
    expect(rows[4].evidence).toBe('Requires live operational telemetry.');
  });

  it('hydrates 10 rows cleanly from legacy sparse slotAnchors and exposes horizontal depthLenses', () => {
    const def = {
      id: 'qual.testing.rollup-math-invariants',
      evidenceSource: 'internal-repo',
      slotAnchors: {
        low: 'Minimal manual checks.',
        msp: 'Basic automated check in CI.',
        aaa: 'Verified end-to-end across teams.',
      },
      tierEvaluation: { lite: 'Quick math sanity check.', comprehensive: 'Exhaustive property tests.' },
      improvementPlaybook: ['Add a baseline script.', 'Automate in CI.', 'Continuously tune.'],
      evaluationMethods: ['Static probe'],
    };
    const profile = inferClientAssessmentProfile(def);
    expect(profile.assessmentMode).toBe('deterministic-no-llm');
    expect(profile.depthLenses.lite).toBe('Quick math sanity check.');
    expect(profile.depthLenses.comprehensive).toBe('Exhaustive property tests.');
    const rows = buildTenRankRows(def);
    expect(rows).toHaveLength(10);
    expect(rows[0].isBlank).toBe(true);
    expect(rows[1].summary).toBe('Minimal manual checks.');
    expect(rows[4].howTo).toBe('Automate in CI.');
    expect(rows[9].evidence).toBe('Static probe');
  });
});
