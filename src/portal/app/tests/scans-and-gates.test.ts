import { describe, expect, it } from 'vitest';
import { buildGateCliCommand, buildScanCliCommand, mapGateVerdictKey } from '../src/lib/ops-helpers';

describe('scans and gates helpers', () => {
  it('builds copyable CLI equivalents for static and live scans', () => {
    expect(buildScanCliCommand({ profile: 'standard', mode: 'static' })).toContain('--profile standard');
    expect(buildScanCliCommand({ profile: 'standard', mode: 'static' })).toContain('--feedback-report');
    const live = buildScanCliCommand({ profile: 'comprehensive', mode: 'live-ollama', maxBatches: '6', scanStrategy: 'file-first' });
    expect(live).toContain('--llm-live');
    expect(live).toContain('--max-batches 6');
    expect(live).toContain('--scan-strategy file-first');
  });

  it('builds PR gate CLI commands and maps verdict keys', () => {
    expect(buildGateCliCommand({ baseBranch: 'main', minScore: 7.2 })).toBe('python scorecard.py --target . --pr-gate --base-branch main --min-score 7.2 --check');
    expect(mapGateVerdictKey('PASS')).toBe('pass');
    expect(mapGateVerdictKey('PASS_WITH_ADVISORY')).toBe('pass_advisory');
    expect(mapGateVerdictKey('HOLD')).toBe('hold');
    expect(mapGateVerdictKey('BLOCK')).toBe('block');
    expect(mapGateVerdictKey('')).toBe('not_scanned');
  });
});
