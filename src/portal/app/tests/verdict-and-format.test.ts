import { describe, expect, it } from 'vitest';
import { cleanDisplayTitle, formatDelta, formatScore, pluralize, relativeTime } from '../src/lib/format';
import { readUrlParams, writeUrlParams } from '../src/lib/url-state';
import { normalizeVerdict, scoreBand } from '../src/lib/verdict';

describe('verdict normalization', () => {
  it('computes threshold-relative score bands', () => {
    expect(scoreBand(null, 6.5)).toBe('not_scanned');
    expect(scoreBand(6.49, 6.5)).toBe('block');
    expect(scoreBand(6.5, 6.5)).toBe('hold');
    expect(scoreBand(6.99, 6.5)).toBe('hold');
    expect(scoreBand(7.0, 6.5)).toBe('pass');
  });

  it('normalizes all 6 canonical verdict states', () => {
    const now = Date.parse('2026-12-27T12:00:00Z');
    const fresh = '2026-12-26T12:00:00Z';
    const stale = '2026-12-01T12:00:00Z';

    expect(normalizeVerdict(null, { nowMs: now }).verdict).toBe('not_scanned');
    expect(normalizeVerdict({ finalScore: 7.8, gatekeepersPassed: true, gateAction: 'PASS' }, { lastScannedAt: fresh, nowMs: now }).verdict).toBe('pass');
    expect(normalizeVerdict({ finalScore: 7.8, gatekeepersPassed: true, gateAction: 'PASS WITH ADVISORY' }, { lastScannedAt: fresh, nowMs: now }).verdict).toBe('pass_advisory');
    expect(normalizeVerdict({ finalScore: 6.7, gatekeepersPassed: true, gateAction: 'PASS' }, { lastScannedAt: fresh, nowMs: now }).verdict).toBe('hold');
    expect(normalizeVerdict({ finalScore: 6.1, gatekeepersPassed: true, gateAction: 'PASS' }, { lastScannedAt: fresh, nowMs: now }).verdict).toBe('block');
    expect(normalizeVerdict({ finalScore: 8.2, gatekeepersPassed: false, failedGatekeepers: ['gk'] }, { lastScannedAt: fresh, nowMs: now }).verdict).toBe('block');
    expect(normalizeVerdict({ finalScore: 7.8, gatekeepersPassed: true, gateAction: 'PASS' }, { lastScannedAt: stale, nowMs: now }).verdict).toBe('stale');
  });
});

describe('formatters and url-state', () => {
  it('formats scores, deltas, plurals, and relative times', () => {
    expect(formatScore(7.1)).toBe('7.10');
    expect(formatScore(null)).toBe('—');
    expect(formatDelta(0.25)).toBe('+0.25');
    expect(formatDelta(-0.1)).toBe('-0.10');
    expect(pluralize(1, 'file')).toBe('1 file');
    expect(pluralize(3, 'file')).toBe('3 files');
    const now = Date.parse('2026-12-27T12:00:00Z');
    expect(relativeTime('2026-12-27T11:48:00Z', now)).toBe('12m ago');
    expect(cleanDisplayTitle('Agent Habits (`agent-habits.github.io`)')).toBe('Agent Habits (agent-habits.github.io)');
  });

  it('round-trips URL query params', () => {
    expect(readUrlParams('?severity=high&page=2')).toEqual({ severity: 'high', page: '2' });
    expect(writeUrlParams({ severity: 'medium', q: null })).toContain('severity=medium');
  });
});
