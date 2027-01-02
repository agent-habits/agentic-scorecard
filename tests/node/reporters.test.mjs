/**
 * Unit Tests: Markdown, HTML Dashboard, Breakdown Helper & Static Site Reporters.
 */

import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { evaluateAndRollup } from '../../src/node/core/rollup-engine.mjs';
import { generatePresetPacks } from '../../src/node/presets/generate-presets.mjs';
import { generateHtmlDashboard } from '../../src/node/reporters/html-dashboard-reporter.mjs';
import { generateScoringRegisterMarkdown } from '../../src/node/reporters/markdown-reporter.mjs';
import { renderSiteBreakdownSection } from '../../src/node/reporters/site-breakdown-helper.mjs';
import { generateStaticDocumentationSite } from '../../src/node/reporters/static-site-generator.mjs';
import { SCORES_CSV_HEADERS, SCORECARD_CSV_HEADERS, toYaml, renderPureScoresCsv, renderScorecardCsv } from '../../src/node/reporters/machine-readable-exporter.mjs';
import { executeCli } from '../../src/node/bin/agentic-scorecard.mjs';

export function runReportersTests() {
  const { litePack } = generatePresetPacks();
  const sampleReport = evaluateAndRollup(litePack, {}, { targetRepo: { name: 'reporter-demo', path: '/tmp/reporter-demo' } });

  const md = generateScoringRegisterMarkdown(sampleReport);
  assert.ok(md.includes('Master Repository Scoring Register'), 'Expected Markdown register heading');
  assert.ok(md.includes('engineering-design'), 'Expected discipline row in Markdown');

  const dash = generateHtmlDashboard(sampleReport, []);
  assert.ok(dash.includes('<!DOCTYPE html>') && dash.includes('reporter-demo'), 'Expected standalone HTML dashboard');

  const bd = renderSiteBreakdownSection(sampleReport);
  assert.ok(bd.includes('Score') && bd.includes('Target'), 'Expected Score | Target columns in breakdown helper');

  const tmpSite = fs.mkdtempSync(path.join(os.tmpdir(), 'repo-scoring-site-test-'));
  const htmlReturned = generateStaticDocumentationSite(sampleReport, tmpSite);
  const indexPath = path.join(tmpSite, 'index.html');
  assert.ok(fs.existsSync(indexPath) && typeof htmlReturned === 'string', 'Expected static docs/site index.html to be generated');
  const html = fs.readFileSync(indexPath, 'utf8');
  assert.ok(html.includes('practices-agent-habits.svg'), 'Expected Agent Habits badge in generated docs/site HTML');
  assert.ok(!html.includes('fonts.googleapis.com'), 'Expected zero Google Fonts CDN links');
  for (const rel of ['philosophy.html', 'habits.html', 'ways-to-use.html', 'agent-quickstart.html', 'rubrics.html', 'guides/governance-console.html', 'guides/cli.html', 'guides/machine-readable-reports.html', 'guides/ci-and-docker.html', 'rubrics/search-index.json']) {
    assert.ok(fs.existsSync(path.join(tmpSite, rel)), `Expected generated docs/site/${rel}`);
  }
  const idx = JSON.parse(fs.readFileSync(path.join(tmpSite, 'rubrics', 'search-index.json'), 'utf8'));
  assert.ok(Array.isArray(idx) && idx.length > 0, 'Expected populated rubrics/search-index.json');
  assert.ok(fs.existsSync(path.join(tmpSite, 'rubrics', 'engineering-design.html')), 'Expected sharded Reading Room page');
  fs.rmSync(tmpSite, { recursive: true, force: true });

  // Machine-readable YAML, pure-scores CSV (15 cols), and scorecard CSV (18 cols)
  const yml = toYaml({ repo: 'reporter-demo', score: 7.25, note: 'tab\there: ok' }, 'Header');
  assert.ok(yml.startsWith('# Header\n') && !yml.includes('\r\n') && yml.includes('"tab\\there: ok"'), 'Expected clean quoted LF YAML');

  const scsv = renderPureScoresCsv(sampleReport);
  const sLines = scsv.trim().split('\n');
  assert.equal(sLines[0], SCORES_CSV_HEADERS.join(','), 'Expected exact 15 pure-scores CSV headers');
  assert.ok(sLines[1].includes(',summary,'), 'Expected summary row first in pure-scores CSV');
  assert.ok(scsv.includes(',criterion,'), 'Expected criterion rows in pure-scores CSV');

  const fcsv = renderScorecardCsv(sampleReport);
  assert.equal(fcsv.trim().split('\n')[0], SCORECARD_CSV_HEADERS.join(','), 'Expected exact 18 scorecard CSV headers');

  const tmpOut = fs.mkdtempSync(path.join(os.tmpdir(), 'repo-scoring-fmt-'));
  const yamlOut = path.join(tmpOut, 'report.yaml');
  const csvOut = path.join(tmpOut, 'scores.csv');
  const rY = executeCli(['--target', path.resolve('examples/lightweight-starter'), '--profile', 'lite', '--no-llm', '--no-write', '--format', 'yaml', '-o', yamlOut]);
  const rC = executeCli(['--target', path.resolve('examples/lightweight-starter'), '--profile', 'lite', '--no-llm', '--no-write', '--format', 'scores-csv', '-o', csvOut]);
  assert.equal(rY.exitCode, 0);
  assert.equal(rC.exitCode, 0);
  assert.ok(fs.readFileSync(yamlOut, 'utf8').includes('summary:'), 'Expected YAML report written via Node CLI');
  assert.ok(fs.readFileSync(csvOut, 'utf8').startsWith(SCORES_CSV_HEADERS.join(',')), 'Expected pure-scores CSV written via Node CLI');
  fs.rmSync(tmpOut, { recursive: true, force: true });
}
