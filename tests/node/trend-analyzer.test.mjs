/**
 * Unit Tests: Longitudinal Trend Analyzer & Degradation Blocker (src/node/core/trend-analyzer.mjs)
 */

import assert from 'node:assert/strict';
import { compareScoreReports, appendToHistoryLedger } from '../../src/node/core/trend-analyzer.mjs';

export function runTrendAnalyzerTests() {
  const baselineReport = {
    generatedAt: '2026-11-20T00:00:00.000Z',
    profile: 'comprehensive',
    summary: { finalScore: 9.4, normalizedPercentage: 94.0, tier: 'S', gatekeepersPassed: true },
    disciplines: [
      { id: 'engineering-design', title: 'Engineering Design', score: 9.5 },
      { id: 'quality', title: 'Quality', score: 9.3 }
    ]
  };

  const regressedReport = {
    generatedAt: '2026-11-21T00:00:00.000Z',
    profile: 'comprehensive',
    summary: { finalScore: 8.8, normalizedPercentage: 88.0, tier: 'A', gatekeepersPassed: true },
    disciplines: [
      { id: 'engineering-design', title: 'Engineering Design', score: 8.3 },
      { id: 'quality', title: 'Quality', score: 9.3 }
    ]
  };

  const trend = compareScoreReports(baselineReport, regressedReport);
  assert.equal(trend.hasBaseline, true);
  assert.equal(trend.regressionDetected, true, 'Expected regression to be flagged when Engineering drops 1.2 pts.');
  assert.equal(trend.overallDelta, -0.6);
  assert.ok(trend.regressions.some((r) => r.id === 'engineering-design'));

  let ledger = appendToHistoryLedger([], baselineReport, 'v0.9.0');
  assert.equal(ledger.length, 1);
  // Appending identical snapshot updates in place rather than bloating
  ledger = appendToHistoryLedger(ledger, baselineReport, 'v0.9.0');
  assert.equal(ledger.length, 1);
  // Appending changed score adds new entry
  ledger = appendToHistoryLedger(ledger, regressedReport, 'v1.0.0');
  assert.equal(ledger.length, 2);
}
